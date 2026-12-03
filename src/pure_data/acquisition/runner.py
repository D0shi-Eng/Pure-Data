"""Acquisition orchestrator: dispatches each registry source to the right strategy
and records only observed facts in its manifest."""
from __future__ import annotations

import json
import os
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import date
from pathlib import Path

from pure_data.acquisition import git as gitops
from pure_data.acquisition import huggingface as hf
from pure_data.acquisition.http_client import _is_policy_block, DownloadError, HttpClient
from pure_data.config import Settings
from pure_data.provenance.manifest import Manifest, now
from pure_data.provenance.registry import load_manifest, manifest_path
from pure_data.registry_data import API, ARCHIVE, GIT, HF, HTTP, WEB, Source
from pure_data.storage.paths import dir_size, free_bytes
from pure_data.validation.checksums import sha256_bytes, sha256_file

# Sources where a subdirectory is the whole scope.
SPARSE = {"ifeval": ["/instruction_following_eval/"]}
# Permissive licences (SPDX ids) for which redistribution of the source tree is allowed with notice.
REDISTRIBUTABLE = {"mit", "apache-2.0", "bsd-2-clause", "bsd-3-clause", "isc", "cc0-1.0", "cc-by-4.0",
                   "cc-by-sa-4.0", "cc-by-sa-3.0", "cc-by-3.0", "mpl-2.0", "unlicense", "zlib", "psf-2.0", "odc-by",
                   "lgpl-2.1", "lgpl-3.0", "gpl-2.0", "gpl-3.0", "agpl-3.0", "epl-2.0", "bsl-1.0", "0bsd"}


class Acquirer:
    def __init__(self, settings: Settings, log=print):
        self.s = settings
        self.log = log
        self.http = HttpClient(settings.retries, settings.backoff_base_sec, settings.timeout_sec,
                               settings.rate_limit_bytes_per_sec)
        gh_tok = os.environ.get(settings.github_token_env)
        self.gh = HttpClient(settings.retries, settings.backoff_base_sec, settings.timeout_sec,
                             headers={"Authorization": f"Bearer {gh_tok}"} if gh_tok else None)

    # ------------------------------------------------------------------ helpers
    def raw_dir(self, src: Source) -> Path:
        return self.s.store_root / src.destination / src.source_id / "raw"

    def _space_ok(self, m: Manifest, need: int) -> bool:
        free = free_bytes(self.s.store_root)
        if free - need < self.s.min_free_bytes:
            m.download_status = "STORAGE_BLOCKED"
            m.limit(f"needs {need} bytes; {free} free with {self.s.min_free_bytes} reserved (checked {now()})")
            return False
        return True

    # ---------------------------------------------------------------- dispatch
    def acquire(self, src: Source) -> Manifest:
        m = load_manifest(src)
        m.download_started_at = m.download_started_at or now()
        m.local_path = str(self.raw_dir(src))
        try:
            handler = {GIT: self._git, HF: self._hf, HTTP: self._http, ARCHIVE: self._archive,
                       API: self._api, WEB: self._web}[src.kind]
            handler(src, m)
        except (DownloadError, gitops.GitError, OSError, KeyError, ValueError) as e:
            # GitHub answers an out-of-scope repo with an auth prompt: an access restriction, not a fault.
            m.download_status = "ACCESS_RESTRICTED" if "could not read Username" in str(e) else "FAILED"
            m.limit(f"{now()}: {type(e).__name__}: {str(e)[:400]}")
        m.save(manifest_path(src.source_id))
        self.log(f"[{m.download_status:>17}] {src.source_id}")
        return m

    def acquire_many(self, sources: list[Source]) -> list[Manifest]:
        out = []
        with ThreadPoolExecutor(max_workers=self.s.max_concurrent_downloads) as ex:
            futs = {ex.submit(self.acquire, s): s for s in sources}
            for f in as_completed(futs):
                out.append(f.result())
        return out

    # ------------------------------------------------------------------- git
    def _github_meta(self, locator: str, m: Manifest) -> None:
        try:
            d = self.gh.get_json(f"https://api.github.com/repos/{locator}")
        except DownloadError as e:
            m.limit(f"GitHub metadata unavailable: {e}")
            return
        m.resolved_url = d.get("html_url") or m.resolved_url
        m.publisher = (d.get("owner") or {}).get("login")
        lic = d.get("license") or {}
        spdx = (lic.get("spdx_id") or "").lower()
        m.license = lic.get("spdx_id") or "NOASSERTION"
        m.license_url = f"{m.resolved_url}/blob/HEAD/LICENSE" if lic else None
        m.redistribution_allowed = True if spdx in REDISTRIBUTABLE else None
        m.training_use_allowed = True if spdx in REDISTRIBUTABLE else None
        if not spdx or spdx == "noassertion":
            m.limit("GitHub could not identify an SPDX licence; manual licence review required.")
        if d.get("archived"):
            m.limit("Repository is archived (read-only) upstream.")
        if d.get("size") is not None:
            m.limit(f"GitHub-reported repository size (full history, KB): {d['size']}")

    def _git(self, src: Source, m: Manifest) -> None:
        locator = src.locator or ""
        url = locator if locator.startswith("http") else f"https://github.com/{locator}.git"
        if not locator.startswith("http"):
            self._github_meta(locator, m)
        sha = gitops.resolve_head(url)
        if not self._space_ok(m, 0):
            return
        m.download_status = "DOWNLOADING"
        m.known_limitations = [x for x in m.known_limitations if "tracked paths" not in x and "GitHub metadata" not in x]
        dest = self.raw_dir(src) / "source"
        gitops.shallow_clone(url, dest, sha, SPARSE.get(src.source_id))
        files = gitops.tracked_files(dest)
        n, size = dir_size(dest)
        lfs = gitops.lfs_pointer_count(dest)
        m.revision = sha
        m.snapshot_date = date.today().isoformat()
        m.resolved_url = m.resolved_url or url
        m.expected_file_count = len(files)
        m.downloaded_file_count = n
        m.downloaded_bytes = size
        m.sha256_manifest = sha256_bytes("\n".join(sorted(files)).encode())
        m.download_completed_at = now()
        m.add_evidence(f"git checkout HEAD == {sha}; {len(files)} tracked files; {n} files on disk ({size} bytes)")
        if lfs:
            m.download_status = "PARTIAL"
            m.limit(f"{lfs} files are Git-LFS pointers, not content (LFS smudge skipped).")
        elif (missing := [f for f in files if not ((dest / f).exists() or (dest / f).is_symlink())]):
            m.download_status = "PARTIAL"
            m.limit(f"{len(missing)}/{len(files)} tracked paths missing from the work tree, e.g. {missing[:3]}")
        else:
            m.download_status = "DOWNLOADED"
        if (dest / ".gitmodules").exists():
            m.limit("Contains git submodules; submodule contents are NOT fetched (separate upstreams).")

    # -------------------------------------------------------------------- HF
    def _hf(self, src: Source, m: Manifest) -> None:
        info = hf.fetch_info(self.http, src.locator)
        m.revision = info.revision
        m.snapshot_date = (info.last_modified or "")[:10] or None
        m.license = info.license or "unspecified-on-card"
        m.license_url = f"https://huggingface.co/datasets/{src.locator}"
        m.resolved_url = m.license_url
        m.publisher = src.locator.split("/")[0]
        m.expected_file_count = len(info.files)
        m.expected_bytes = info.total_bytes
        hdrs = hf.auth_headers(self.s.hf_token_env)
        if info.gated and not hdrs:
            m.download_status = "ACCESS_RESTRICTED"
            m.limit(f"Gated dataset (gated={info.gated!r}); set {self.s.hf_token_env} after accepting terms on Hugging Face.")
            return
        budget = min(self.s.per_source_quota_bytes, max(0, free_bytes(self.s.store_root) - self.s.min_free_bytes))
        m.download_status = "DOWNLOADING"
        client = HttpClient(self.s.retries, self.s.backoff_base_sec, self.s.timeout_sec,
                            self.s.rate_limit_bytes_per_sec, headers=hdrs or None)
        done, skipped, errors, emeta = hf.download_files(client, info, self.raw_dir(src), budget, self.log)
        m.downloaded_file_count = len(done)
        m.downloaded_bytes = sum(f.size for f in done)
        m.download_completed_at = now()
        lfs_verified = sum(1 for f in done if f.sha256)
        m.add_evidence(f"HF revision {info.revision}: {len(done)}/{len(info.files)} files, "
                       f"{lfs_verified} verified against LFS sha256, sizes checked for all")
        listing = "\n".join(f"{f.sha256 or '-'} {f.size} {f.path}" for f in sorted(info.files, key=lambda f: f.path))
        m.sha256_manifest = sha256_bytes(listing.encode())
        (self.raw_dir(src)).mkdir(parents=True, exist_ok=True)
        (self.raw_dir(src).parent / "metadata").mkdir(parents=True, exist_ok=True)
        (self.raw_dir(src).parent / "metadata" / "remote_files.txt").write_text(listing + "\n")
        if any(e.network_policy for e in emeta):
            m.download_status = "PARTIAL" if done else "FAILED"
            m.limit(f"Blocked by this environment's network policy: {next(str(e) for e in emeta if e.network_policy)}")
        elif any(e.status in (401, 403) for e in emeta):
            m.download_status = "ACCESS_RESTRICTED"
        elif errors:
            m.download_status = "PARTIAL" if done else "FAILED"
            m.limit(f"{len(errors)} file errors, first: {errors[0][:200]}")
        elif skipped:
            m.download_status = "PARTIAL" if done else "STORAGE_BLOCKED"
            m.limit(f"{len(skipped)} files ({sum(f.size for f in skipped)} bytes) not downloaded: "
                    f"per-source quota {self.s.per_source_quota_bytes} bytes; resume with a larger quota.")
        else:
            m.download_status = "DOWNLOADED"

    # ------------------------------------------------------------------ HTTP
    def _http(self, src: Source, m: Manifest) -> None:
        url = src.locator or src.source_url
        name = url.rstrip("/").rsplit("/", 1)[-1] or "index.html"
        size = self.http.head_size(url)
        m.expected_bytes = size
        m.expected_file_count = 1
        if size and not self._space_ok(m, size):
            return
        m.download_status = "DOWNLOADING"
        target = self.raw_dir(src) / name
        self.http.download(url, target, expected_size=size)
        digest = sha256_file(target)
        m.resolved_url = url
        m.revision = f"sha256:{digest}"
        m.snapshot_date = date.today().isoformat()
        m.downloaded_file_count = 1
        m.downloaded_bytes = target.stat().st_size
        m.sha256_manifest = digest
        m.download_completed_at = now()
        m.download_status = "DOWNLOADED"
        m.add_evidence(f"downloaded {url} ({m.downloaded_bytes} bytes, Content-Length {size}); sha256 {digest}")

    # --------------------------------------------- bulk archives and live APIs
    def _archive(self, src: Source, m: Manifest) -> None:
        from pure_data.acquisition import bulk
        bulk.acquire(self, src, m)

    def _api(self, src: Source, m: Manifest) -> None:
        from pure_data.acquisition import bulk
        bulk.acquire(self, src, m)

    def _web(self, src: Source, m: Manifest) -> None:
        """Websites are not crawled. If the official site is built from a git repo, that repo is the
        canonical copy (registered as its own source); otherwise licence review is required first."""
        m.snapshot_date = date.today().isoformat()
        size = None
        blocked = False
        try:
            r = self.http.session.get(src.source_url, timeout=self.s.timeout_sec)
            m.add_evidence(f"{src.source_url} reachable: HTTP {r.status_code} ({len(r.content)} bytes landing page) on {now()}")
            size = r.status_code
        except Exception as e:  # noqa: BLE001 - record any network failure as evidence
            blocked = _is_policy_block(e)
            m.limit(("site blocked by this environment's egress network policy (not a publisher outage): "
                     if blocked else "site unreachable: ") + str(e)[:200])
        if src.locator and not _registered_git(src.locator):
            # The official site is generated from this repository: clone it as the canonical copy.
            m.limit(f"Website not crawled; mirrored from its official source repository {src.locator}.")
            self._git(Source(src.source_id, src.source_name, src.source_url, GIT, src.category,
                             src.destination, src.role, src.locator), m)
            return
        if src.locator:
            canon = _canonical(src.locator)
            m.download_status = "DOWNLOADED" if canon and canon["download_status"] in {"DOWNLOADED", "VERIFIED"} \
                else "PENDING"
            if canon:
                m.revision, m.license, m.local_path = canon["revision"], canon["license"], canon["local_path"]
                m.add_evidence(f"Content held by git source {canon['source_id']} at revision {canon['revision']}.")
            m.resolved_url = f"https://github.com/{src.locator}"
            m.limit(f"Not crawled: content is acquired from its official source repository "
                    f"{src.locator} (see the git source with that locator) to avoid duplicates.")
            m.redistribution_allowed = None
        else:
            m.download_status = ("FAILED" if blocked else
                                 "LICENSE_RESTRICTED" if size == 200 else "SOURCE_UNAVAILABLE")
            m.limit("No machine-readable redistribution licence for bulk mirroring was established; "
                    "site was not crawled. Manual licence review required before acquisition.")


def _canonical(locator: str) -> dict | None:
    from pure_data.registry_data import all_sources
    for s in all_sources():
        if s.kind == GIT and s.locator and s.locator.lower() == locator.lower():
            p = manifest_path(s.source_id)
            return json.loads(p.read_text()) if p.exists() else None
    return None


def _registered_git(locator: str) -> bool:
    from pure_data.registry_data import all_sources
    return any(s.kind == GIT and (s.locator or "").lower() == locator.lower() for s in all_sources())

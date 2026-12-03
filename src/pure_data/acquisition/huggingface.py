"""Hugging Face dataset acquisition at a pinned revision, verifying every LFS file by sha256."""
from __future__ import annotations

import os
from urllib.parse import quote
from dataclasses import dataclass
from pathlib import Path

from pure_data.acquisition.http_client import DownloadError, HttpClient

API = "https://huggingface.co/api/datasets"


@dataclass
class HfFile:
    path: str
    size: int
    sha256: str | None  # LFS files carry a sha256; small git-stored files do not


@dataclass
class HfInfo:
    repo_id: str
    revision: str
    gated: object
    license: str | None
    files: list[HfFile]
    last_modified: str | None

    @property
    def total_bytes(self) -> int:
        return sum(f.size for f in self.files)


def fetch_info(client: HttpClient, repo_id: str) -> HfInfo:
    d = client.get_json(f"{API}/{repo_id}", blobs="true")
    card = d.get("cardData") or {}
    lic = card.get("license")
    if isinstance(lic, list):
        lic = ",".join(lic)
    files = [HfFile(s["rfilename"], int(s.get("size") or 0), (s.get("lfs") or {}).get("sha256"))
             for s in d.get("siblings", [])]
    return HfInfo(repo_id, d["sha"], d.get("gated", False), lic, files, d.get("lastModified"))


def auth_headers(token_env: str) -> dict:
    tok = os.environ.get(token_env)
    return {"Authorization": f"Bearer {tok}"} if tok else {}


def download_files(client: HttpClient, info: HfInfo, dest: Path, budget_bytes: int,
                   log=print) -> tuple[list[HfFile], list[HfFile], list[str], list[DownloadError]]:
    """Download files in path order until the byte budget is reached.

    Returns (downloaded, skipped_for_budget, errors). Already-complete files are verified and reused.
    """
    done, skipped, errors = [], [], []
    errors_meta: list[DownloadError] = []
    used = 0
    for f in sorted(info.files, key=lambda f: f.path):
        if used + f.size > budget_bytes:
            skipped.append(f)
            continue
        url = f"https://huggingface.co/datasets/{info.repo_id}/resolve/{info.revision}/{quote(f.path)}"
        target = dest / f.path
        try:
            client.download(url, target, expected_size=f.size or None, expected_sha256=f.sha256)
            done.append(f)
            used += f.size
        except DownloadError as e:
            errors.append(str(e))
            errors_meta.append(e)
            log(f"  ! {e}")
            if e.status in (401, 403) or e.network_policy:
                break  # gated or blocked: every further file will fail the same way
    return done, skipped, errors, errors_meta

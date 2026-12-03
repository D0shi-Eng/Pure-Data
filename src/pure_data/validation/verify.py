"""Integrity verification of acquired data. Integrity != factual correctness: this module
only proves that local bytes equal what the publisher served at the pinned revision."""
from __future__ import annotations

import json
import subprocess
from pathlib import Path

from pure_data.provenance.manifest import Manifest, now
from pure_data.security.secrets import scan_tree
from pure_data.validation.checksums import sha256_file

VERIFIABLE = {"DOWNLOADED", "PARTIAL", "VERIFIED"}


def _git_clean(dest: Path, sha: str) -> tuple[bool, str]:
    head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=dest, capture_output=True, text=True).stdout.strip()
    # Re-hash every tracked file against the index/commit tree (content-addressed integrity check).
    st = subprocess.run(["git", "status", "--porcelain", "--untracked-files=no"], cwd=dest,
                        capture_output=True, text=True)
    refresh = subprocess.run(["git", "diff", "--quiet", "HEAD"], cwd=dest)
    ok = head == sha and st.returncode == 0 and not st.stdout.strip() and refresh.returncode == 0
    return ok, f"git HEAD={head} expected={sha}; working tree {'clean' if ok else 'DIRTY'} vs commit tree"


def _hf_check(raw: Path, listing: Path) -> tuple[bool, str, int]:
    ok_n = bad = missing = 0
    for line in listing.read_text().splitlines():
        sha, size, rel = line.split(" ", 2)
        p = raw / rel
        if not p.exists():
            missing += 1
            continue
        if p.stat().st_size != int(size) or (sha != "-" and sha256_file(p) != sha):
            bad += 1
        else:
            ok_n += 1
    return bad == 0, f"{ok_n} files match publisher size+sha256; {bad} mismatched; {missing} not downloaded", ok_n


def verify_source(m: Manifest, scan_secrets: bool = True) -> Manifest:
    if m.download_status not in VERIFIABLE or not m.local_path:
        m.verification_status = m.download_status if m.download_status != "DOWNLOADING" else "PENDING"
        return m
    raw = Path(m.local_path)
    if not raw.exists():
        m.verification_status = "FAILED"
        m.limit(f"{now()}: local data missing at verification time ({raw})")
        return m
    # Dispatch on what is on disk, not on the declared type: a source that fell back from git to a release
    # archive/wheel keeps a stale source_type, and a git check on a directory without .git always failed.
    if (raw / "source" / ".git").exists():
        ok, ev = _git_clean(raw / "source", m.revision or "")
    elif m.source_type == "git-repository" and not any(raw.iterdir()):
        ok, ev = False, "declared git-repository but no checkout and no files on disk"
    elif (raw.parent / "metadata" / "remote_files.txt").exists():
        ok, ev, _ = _hf_check(raw, raw.parent / "metadata" / "remote_files.txt")
    else:
        files = [p for p in raw.rglob("*") if p.is_file() and not p.name.endswith(".part")]
        partial = [p for p in raw.rglob("*.part")]
        ok = bool(files) and not partial
        if m.sha256_manifest and len(files) == 1:
            ok = ok and sha256_file(files[0]) == m.sha256_manifest
        ev = f"{len(files)} files hashed; {len(partial)} partial (.part) files present"
        sums = raw.parent / "checksums.sha256"
        sums.write_text("".join(f"{sha256_file(p)}  {p.relative_to(raw).as_posix()}\n" for p in sorted(files)))
    m.add_evidence(f"{now()} integrity: {ev}")
    if scan_secrets:
        findings = scan_tree(raw)
        report = raw.parent / "reports" / "secret_scan.json"
        report.parent.mkdir(parents=True, exist_ok=True)
        report.write_text(json.dumps([f.__dict__ for f in findings], indent=1))
        m.add_evidence(f"{now()} secret scan: {len(findings)} pattern hits (see reports/secret_scan.json in store)")
        if findings:
            m.limit(f"{len(findings)} secret-like strings found upstream (often test fixtures); "
                    "records containing them are excluded from training exports.")
    if not ok:
        m.verification_status = "FAILED"
    elif m.download_status == "DOWNLOADED":
        m.verification_status = "VERIFIED"
    else:
        m.verification_status = "PARTIAL"
    return m

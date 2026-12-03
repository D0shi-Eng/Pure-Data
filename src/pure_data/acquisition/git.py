"""Git acquisition: shallow clone pinned to the resolved commit; records SHA and licence."""
from __future__ import annotations

import os
import subprocess
from pathlib import Path


class GitError(RuntimeError):
    pass


def _run(args: list[str], cwd: Path | None = None, timeout: int = 3600) -> str:
    p = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, timeout=timeout,
                       env={**os.environ, "GIT_TERMINAL_PROMPT": "0", "GIT_LFS_SKIP_SMUDGE": "1"})
    if p.returncode:
        raise GitError(p.stderr.strip()[-2000:])
    return p.stdout.strip()


def resolve_head(url: str, ref: str = "HEAD") -> str:
    out = _run(["ls-remote", url, ref], timeout=300)
    if not out:
        raise GitError(f"no ref {ref} at {url}")
    return out.split()[0]


def shallow_clone(url: str, dest: Path, sha: str, sparse: list[str] | None = None) -> str:
    """Fetch exactly one commit (depth 1). Idempotent: reuses an existing checkout of the same SHA."""
    if (dest / ".git").exists():
        try:
            if _run(["rev-parse", "HEAD"], cwd=dest) == sha:
                return sha
        except GitError:
            pass
    dest.mkdir(parents=True, exist_ok=True)
    if not (dest / ".git").exists():
        _run(["init", "-q"], cwd=dest)
        _run(["remote", "add", "origin", url], cwd=dest)
    _run(["config", "core.longpaths", "true"], cwd=dest)
    if sparse:
        _run(["sparse-checkout", "set", "--no-cone", *sparse], cwd=dest)
    _run(["fetch", "-q", "--depth", "1", "--filter=blob:none" if sparse else "--no-tags", "origin", sha], cwd=dest)
    _run(["-c", "advice.detachedHead=false", "checkout", "-q", "--force", "FETCH_HEAD"], cwd=dest)
    got = _run(["rev-parse", "HEAD"], cwd=dest)
    if got != sha:
        raise GitError(f"checked out {got}, expected {sha}")
    return got


def lfs_pointer_count(dest: Path) -> int:
    """Files that are still Git-LFS pointers (i.e. NOT real content)."""
    n = 0
    for p in dest.rglob("*"):
        if p.is_file() and not p.is_symlink() and p.stat().st_size < 200 and ".git" not in p.parts:
            try:
                if p.read_bytes().startswith(b"version https://git-lfs.github.com/spec"):
                    n += 1
            except OSError:
                pass
    return n


def tracked_files(dest: Path) -> list[str]:
    """Tracked paths materialised in the work tree (skip-worktree entries of a sparse checkout excluded)."""
    # -z: without it git C-quotes non-ASCII paths ("accented\343...") and such quoted paths never exist on disk,
    # which made checkouts with Unicode file names look incomplete.
    return [e[2:] for e in _run(["ls-files", "-z", "-t"], cwd=dest).split("\0") if e and not e.startswith("S ")]

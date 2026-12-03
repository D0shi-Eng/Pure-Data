"""Path safety helpers shared by all layers."""
from __future__ import annotations

import shutil
from pathlib import Path


class UnsafePathError(ValueError):
    pass


def safe_join(root: Path, *parts: str) -> Path:
    """Join untrusted relative parts under root, refusing traversal or absolute paths."""
    root = root.resolve()
    candidate = root.joinpath(*parts).resolve()
    if candidate != root and root not in candidate.parents:
        raise UnsafePathError(f"path escapes {root}: {'/'.join(parts)}")
    return candidate


def free_bytes(path: Path) -> int:
    path.mkdir(parents=True, exist_ok=True)
    return shutil.disk_usage(path).free


def dir_size(path: Path) -> tuple[int, int]:
    """Return (file_count, total_bytes) of regular files, excluding .git internals."""
    count = total = 0
    if not path.exists():
        return 0, 0
    for p in path.rglob("*"):
        if p.is_file() and not p.is_symlink() and ".git" not in p.relative_to(path).parts[:1]:
            count += 1
            total += p.stat().st_size
    return count, total

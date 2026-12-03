"""SHA-256 hashing and checksum-file verification."""
from __future__ import annotations

import hashlib
from pathlib import Path

CHUNK = 1 << 20


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for block in iter(lambda: fh.read(CHUNK), b""):
            h.update(block)
    return h.hexdigest()


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def write_checksums(root: Path, files: list[Path], out: Path) -> int:
    lines = [f"{sha256_file(f)}  {f.relative_to(root).as_posix()}" for f in sorted(files)]
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(lines) + ("\n" if lines else ""))
    return len(lines)


def verify_checksums(root: Path, checksum_file: Path) -> dict:
    """Verify a `sha256  relpath` file. Returns counts and lists of problems."""
    ok, missing, mismatched = 0, [], []
    for line in checksum_file.read_text().splitlines():
        if not line.strip():
            continue
        digest, rel = line.split("  ", 1)
        p = root / rel
        if not p.exists():
            missing.append(rel)
        elif sha256_file(p) != digest:
            mismatched.append(rel)
        else:
            ok += 1
    return {"ok": ok, "missing": missing, "mismatched": mismatched}

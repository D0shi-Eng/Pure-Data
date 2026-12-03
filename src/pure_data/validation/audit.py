"""Evidence that data is real: bytes on disk, no LFS pointers, gzip integrity, provenance and licence
present on every exported record. Reads everything; trusts no manifest field without checking."""
from __future__ import annotations

import gzip
import json
import os
from pathlib import Path

LFS_MAGIC = b"version https://git-lfs.github.com/spec"


def audit_source_dir(path: Path) -> dict:
    files = size = empty = pointers = 0
    for dp, dns, fns in os.walk(path):
        if ".git" in dns:
            dns.remove(".git")
        for fn in fns:
            p = Path(dp) / fn
            if p.is_symlink():
                continue
            st = p.stat()
            files += 1
            size += st.st_size
            if st.st_size == 0:
                empty += 1
            elif st.st_size < 200:
                with p.open("rb") as fh:
                    if fh.read(len(LFS_MAGIC)) == LFS_MAGIC:
                        pointers += 1
    return {"files": files, "bytes_on_disk": size, "empty_files": empty, "lfs_pointer_files": pointers}


def audit_export(path: Path, known_sources: set[str]) -> dict:
    """Full decompression + per-record provenance/licence check."""
    n = no_prov = unknown_src = no_rev = no_lic = 0
    ok = True
    err = None
    try:
        with gzip.open(path, "rt", encoding="utf-8") as fh:
            for line in fh:
                r = json.loads(line)
                n += 1
                prov = r.get("provenance") or {"source_id": r.get("source_id"), "revision": r.get("source_revision"),
                                               "license": r.get("source_license")}
                if not prov.get("source_id"):
                    no_prov += 1
                    continue
                if prov["source_id"] not in known_sources:
                    unknown_src += 1
                if not prov.get("revision"):
                    no_rev += 1
                if not (prov.get("license") or prov.get("row_license")):
                    no_lic += 1
    except (OSError, EOFError, json.JSONDecodeError) as e:
        ok, err = False, str(e)
    return {"records": n, "gzip_ok": ok, "error": err, "missing_provenance": no_prov,
            "unknown_source": unknown_src, "missing_revision": no_rev, "missing_license": no_lic}

import gzip
import json

from pure_data.validation.audit import LFS_MAGIC, audit_export, audit_source_dir


def test_detects_lfs_pointer_and_empty(tmp_path):
    (tmp_path / "real.bin").write_bytes(b"x" * 500)
    (tmp_path / "ptr").write_bytes(LFS_MAGIC + b"/v1\noid sha256:ab\nsize 9\n")
    (tmp_path / "empty").write_bytes(b"")
    r = audit_source_dir(tmp_path)
    assert r["lfs_pointer_files"] == 1 and r["empty_files"] == 1 and r["files"] == 3


def test_export_provenance_and_corruption(tmp_path):
    p = tmp_path / "e.jsonl.gz"
    with gzip.open(p, "wt") as fh:
        fh.write(json.dumps({"provenance": {"source_id": "a", "revision": "1", "license": "MIT"}}) + "\n")
        fh.write(json.dumps({"x": 1}) + "\n")
    r = audit_export(p, {"a"})
    assert r["records"] == 2 and r["missing_provenance"] == 1 and r["gzip_ok"]
    p.write_bytes(p.read_bytes()[:-8])
    assert not audit_export(p, {"a"})["gzip_ok"]

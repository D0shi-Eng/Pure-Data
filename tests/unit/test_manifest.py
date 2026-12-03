import json

import pytest

from pure_data.config import REPO_ROOT
from pure_data.provenance.manifest import STATUSES, Manifest
from pure_data.registry_data import all_sources

REQUIRED = ["source_id", "source_name", "source_url", "license", "revision", "download_status",
            "verification_status", "publication_status", "verification_evidence", "known_limitations",
            "expected_bytes", "downloaded_bytes", "local_path", "repository_path"]


def test_status_vocabulary():
    assert {"PENDING", "DOWNLOADING", "DOWNLOADED", "VERIFIED", "PARTIAL", "ACCESS_RESTRICTED",
            "LICENSE_RESTRICTED", "STORAGE_BLOCKED", "SOURCE_UNAVAILABLE", "FAILED"} <= set(STATUSES)


def test_invalid_status_rejected():
    with pytest.raises(ValueError):
        Manifest("x", "x", "https://x", download_status="DONE")


def test_roundtrip(tmp_path):
    m = Manifest("x", "X", "https://x", license="MIT")
    m.add_evidence("e1")
    p = tmp_path / "m.json"
    m.save(p)
    assert Manifest.load(p) == m


def test_every_committed_manifest_is_valid():
    ids = {s.source_id for s in all_sources()}
    files = list((REPO_ROOT / "manifests").glob("*.json"))
    seen = set()
    for f in files:
        if f.name.startswith("_"):
            continue
        d = json.loads(f.read_text())
        for k in REQUIRED:
            assert k in d, (f.name, k)
        assert d["download_status"] in STATUSES
        if d["download_status"] in ("DOWNLOADED", "VERIFIED"):
            assert d["revision"], f"{f.name}: complete download without revision"
            assert d["verification_evidence"], f"{f.name}: complete download without evidence"
        seen.add(d["source_id"])
    assert seen == ids

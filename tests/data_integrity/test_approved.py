"""Approved training sets: only approved data under training/, nothing quarantined inside, state matches files."""
import gzip
import json

from pure_data.config import REPO_ROOT
from pure_data.training.approve import APPROVED, QUARANTINE, eval_instance_ids, licence_verdicts, suspects
from pure_data.validation.checksums import sha256_file

LFS = b"version https://git-lfs.github.com/spec/v1"


def _content(p):
    return not p.read_bytes()[:len(LFS)] == LFS


def _ids(p):
    with gzip.open(p, "rt", encoding="utf-8") as fh:
        for line in fh:
            r = json.loads(line)
            yield r.get("id") or r.get("atom_id"), r


def test_training_holds_only_approved_or_ledgers():
    for p in (REPO_ROOT / "training").rglob("*"):
        if p.is_file() and (p.name.endswith(".jsonl.gz") or p.suffix == ".parquet"):
            rel = p.relative_to(REPO_ROOT / "training").parts[0]
            assert rel in ("approved", "quarantine"), f"unapproved data file under training/: {p}"


def test_no_quarantined_or_eval_record_in_approved():
    sus, ev = set(suspects()), eval_instance_ids()
    # 1,049 flag entries over 1,047 unique ids: commitpackft chat/instruction share ids; an id flagged in either
    # view is withheld from both
    flags = sum(1 for _ in (REPO_ROOT / "reports/decontamination/suspected.jsonl").open())
    assert flags == 1049 and len(sus) == 1047 and len(ev) == 500
    checked = 0
    for p in (REPO_ROOT / APPROVED).rglob("*.jsonl.gz"):
        if ".parts" in p.parts or not _content(p):
            continue
        for rid, r in _ids(p):
            assert rid not in sus, (p, rid)
            assert not (r.get("instance_id") and r["instance_id"] in ev), (p, rid)
            checked += 1
    assert checked > 0


def test_ledgers_disjoint_from_approved_outputs():
    for st in (REPO_ROOT / APPROVED / "_state").glob("*.json"):
        res = json.loads(st.read_text())["result"]
        out = REPO_ROOT / res["out"]
        led = REPO_ROOT / QUARANTINE / f"{res['name']}.ids.jsonl.gz"
        if not out.exists() or not _content(out) or not led.exists():
            continue
        withheld = {rid for rid, _ in _ids(led)}
        approved = {rid for rid, _ in _ids(out)}
        assert not withheld & approved, res["name"]
        assert len(approved) == res["records_out"]
        assert sum(res["excluded"].values()) == len(withheld) == res["records_in"] - res["records_out"]


def test_state_sha_matches_present_files():
    n = 0
    for st in (REPO_ROOT / APPROVED / "_state").glob("*.json"):
        s = json.loads(st.read_text())
        out = REPO_ROOT / s["result"]["out"]
        if out.exists() and _content(out):
            assert sha256_file(out) == s["sha256"], out
            n += 1
    assert n > 0


def test_every_approved_source_has_proven_licence():
    lic = licence_verdicts()
    for st in (REPO_ROOT / APPROVED / "_state").glob("*.json"):
        out = REPO_ROOT / json.loads(st.read_text())["result"]["out"]
        if out.exists() and _content(out):
            _, first = next(_ids(out))
            sid = (first.get("provenance") or {}).get("source_id") or first.get("source_id")
            assert lic[sid]["verdict"] == "PROVEN", (out, sid)

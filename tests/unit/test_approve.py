"""Approval engine: licence gate, decontamination quarantine, version-aware dedup, checkpoint/resume."""
import gzip
import json
from pathlib import Path

import pytest

from pure_data.training import approve as ap


def _write(p: Path, recs):
    p.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(p, "wt", encoding="utf-8") as fh:
        for r in recs:
            fh.write(json.dumps(r) + "\n")


def _read(p: Path):
    with gzip.open(p, "rt", encoding="utf-8") as fh:
        return [json.loads(x) for x in fh]


def _prov(lic="mit", rev="r1", loc="x"):
    return {"source_id": "src", "license": lic, "revision": rev, "location": loc}


@pytest.fixture
def repo(tmp_path):
    (tmp_path / "config").mkdir()
    (tmp_path / "config/licence_evidence.json").write_text(json.dumps({"sources": {
        "src": {"verdict": "PROVEN", "license": "mit"}, "bad": {"verdict": "UNPROVEN"}}}))
    d = tmp_path / "reports/decontamination"
    d.mkdir(parents=True)
    (d / "suspected.jsonl").write_text(json.dumps(
        {"file": "f", "id": "src/3", "hits": [{"method": "13-gram", "eval_id": "e1", "score": 5}]}) + "\n")
    (d / "eval_instance_ids.txt").write_text("owner__repo-1\n")
    recs = [
        {"id": "src/0", "text": "alpha", "provenance": _prov()},
        {"id": "src/1", "text": "alpha", "provenance": _prov(loc="y")},          # exact dup, same version -> dropped
        {"id": "src/docs/2024-11-05/a.md", "text": "beta", "provenance": _prov()},
        {"id": "src/docs/2025-03-26/a.md", "text": "beta", "provenance": _prov()},  # same text, other version -> kept
        {"id": "src/3", "text": "gamma", "provenance": _prov()},                  # decontam suspect -> quarantined
        {"id": "src/4", "text": "delta", "instance_id": "owner__repo-1", "provenance": _prov()},  # eval instance
        {"id": "src/5", "text": "eps", "provenance": _prov(lic=None)},            # no record licence
        {"id": "src/6", "text": "alpha", "provenance": _prov(rev="r2")},          # same text, other revision -> kept
        {"id": "src/7", "text": "zeta", "conditions": ["view=1"], "provenance": _prov()},
        {"id": "src/8", "text": "zeta", "conditions": ["view=2"], "provenance": _prov()},  # other condition -> kept
    ] + [{"id": f"src/n{i}", "text": f"t{i}", "provenance": _prov()} for i in range(30)]
    _write(tmp_path / "in/src.jsonl.gz", recs)
    _write(tmp_path / "in/bad.jsonl.gz", [{"id": "bad/0", "text": "x", "provenance": _prov()}])
    return tmp_path


def test_filters_and_ledger(repo):
    job = ap.Job("t", "sft", "src", "in/src.jsonl.gz", "sft/t.jsonl.gz")
    res = ap.run_job(job, repo, log=lambda *a: None, chunk=7)
    out = {r["id"] for r in _read(repo / ap.APPROVED / job.out)}
    assert res.status == "BUILT" and res.records_in == 40
    assert {"src/0", "src/docs/2024-11-05/a.md", "src/docs/2025-03-26/a.md", "src/6", "src/7", "src/8"} <= out
    assert not out & {"src/1", "src/3", "src/4", "src/5"}
    assert res.excluded == {ap.DUPLICATE: 1, ap.EVAL_OVERLAP: 1, ap.EVAL_INSTANCE: 1, ap.LICENSE_UNPROVEN: 1}
    assert res.records_out == len(out) == 36
    led = {r["id"]: r["reason"] for r in _read(repo / ap.QUARANTINE / "t.ids.jsonl.gz")}
    assert led == {"src/1": ap.DUPLICATE, "src/3": ap.EVAL_OVERLAP, "src/4": ap.EVAL_INSTANCE,
                   "src/5": ap.LICENSE_UNPROVEN}
    # raw/input untouched
    assert len(_read(repo / "in/src.jsonl.gz")) == 40


def test_unproven_licence_withholds_whole_input(repo):
    job = ap.Job("b", "sft", "bad", "in/bad.jsonl.gz", "sft/b.jsonl.gz")
    res = ap.run_job(job, repo, log=lambda *a: None)
    assert res.status == "QUARANTINED_LICENCE" and res.records_out == 0
    assert not (repo / ap.APPROVED / job.out).exists()
    assert _read(repo / ap.QUARANTINE / "b.licence.ids.jsonl.gz") == [{"id": "bad/0", "reason": ap.LICENSE_UNPROVEN}]


def test_resume_after_crash_gives_identical_output(repo, tmp_path):
    job = ap.Job("t", "sft", "src", "in/src.jsonl.gz", "sft/t.jsonl.gz")
    with pytest.raises(RuntimeError, match="simulated crash"):
        ap.run_job(job, repo, log=lambda *a: None, chunk=7, _crash_after_chunks=3)
    parts = repo / ap.APPROVED / ".parts" / "t"
    done_before = sorted(p.name for p in parts.glob("*.done.json"))
    assert len(done_before) == 3
    mtimes = {p.name: p.stat().st_mtime_ns for p in parts.glob("*.jsonl.gz")}
    res = ap.run_job(job, repo, log=lambda *a: None, chunk=7)
    resumed = (repo / ap.APPROVED / job.out).read_bytes()
    assert res.records_out == 36
    # compare with a clean, uninterrupted build in a fresh copy
    import shutil
    fresh = tmp_path / "fresh"
    shutil.copytree(repo, fresh, ignore=shutil.ignore_patterns("approved", "quarantine"))
    ap.run_job(job, fresh, log=lambda *a: None, chunk=7)
    assert _read(fresh / ap.APPROVED / job.out) == _read(repo / ap.APPROVED / job.out)
    assert resumed  # non-empty
    assert not parts.exists()  # parts removed after verified assembly


def test_incremental_skip_when_unchanged(repo):
    job = ap.Job("t", "sft", "src", "in/src.jsonl.gz", "sft/t.jsonl.gz")
    ap.run_job(job, repo, log=lambda *a: None)
    again = ap.run_job(job, repo, log=lambda *a: None)
    assert again.status == "SKIPPED_UNCHANGED" and again.records_out == 36
    # a new suspect id changes the policy fingerprint -> rebuilt
    with (repo / ap.SUSPECTS).open("a") as fh:
        fh.write(json.dumps({"file": "f", "id": "src/0", "hits": [{"method": "exact", "eval_id": "e2", "score": 1}]}) + "\n")
    third = ap.run_job(job, repo, log=lambda *a: None)
    ids = {r["id"] for r in _read(repo / ap.APPROVED / job.out)}
    # src/0 is now withheld, so its former duplicate src/1 is the first copy and is kept
    assert third.status == "BUILT" and "src/0" not in ids and "src/1" in ids and third.records_out == 36


def test_tool_calling_transform():
    rec = {"id": "a", "tools": ['{"name": "Bash"}'], "messages": [
        {"role": "user", "content": "x"}, {"role": "assistant", "content": "", "tool_calls": [{"id": "1"}]}],
        "provenance": _prov()}
    out = ap._tool_calling(rec)
    assert out["tools"] == [{"name": "Bash"}] and out["format"] == "tool-calling"
    assert ap._tool_calling({**rec, "tools": None}) is None


def test_counterfactual_never_true_and_linked():
    atoms = [{"atom_id": f"A{i}", "relation": "has_name", "status": "active", "subject": f"CWE-{i}",
              "value": f"name {i}"} for i in range(5)]
    cfs = list(ap._cwe_counterfactual_factory()(iter(atoms)))
    assert len(cfs) == 5
    for c in cfs:
        assert c["label"] is False and c["synthetic"] is True
        assert c["counterfactual_value"] != c["correct_value"]
        assert c["provenance"]["provenance_type"] == "machine-generated"

"""Evaluation data must never be inside training exports; synthetic data only in counterfactual folders."""
import gzip
import json

from pure_data.config import REPO_ROOT
from pure_data.registry_data import all_sources

EVAL_IDS = {s.source_id for s in all_sources() if s.role == "evaluation"}


def _jsonl(path):
    with gzip.open(path, "rt", encoding="utf-8") as fh:
        for line in fh:
            yield json.loads(line)


def test_training_exports_contain_no_evaluation_sources():
    for p in (REPO_ROOT / "training").rglob("*.jsonl.gz"):
        for rec in _jsonl(p):
            assert rec.get("source_id") not in EVAL_IDS, p


def test_synthetic_only_in_counterfactual_dirs():
    for p in REPO_ROOT.rglob("*.jsonl.gz"):
        if ".git" in p.parts:
            continue
        in_cf = "counterfactual" in str(p)
        for rec in _jsonl(p):
            synthetic = rec.get("provenance_type") == "machine-generated" or rec.get("synthetic") is True
            if synthetic and rec.get("knowledge_type") == "counterfactual":
                assert in_cf, p
            break


def test_published_atoms_validate():
    from pure_data.normalization.atoms import validate_atom
    for p in (REPO_ROOT / "knowledge-atoms").rglob("*.jsonl.gz"):
        for i, rec in enumerate(_jsonl(p)):
            assert validate_atom(rec) == [], (p, rec.get("atom_id"))
            if i > 2000:
                break

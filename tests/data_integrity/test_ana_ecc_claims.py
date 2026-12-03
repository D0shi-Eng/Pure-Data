"""No document may claim ANA-ECC v0.3/v0.4 conformance while the specification is unavailable."""
import json
import re

from pure_data.config import REPO_ROOT

REQ = REPO_ROOT / "ana-ecc/spec/requirements.json"
CLAIM = re.compile(r"(conform|compliant|implements?)\w*\s+(with\s+|to\s+)?ANA-ECC\s+v0\.[34]", re.I)


def test_all_21_components_tracked():
    req = json.loads(REQ.read_text())
    assert len(req["components"]) == 21
    assert {c["conformance"] for c in req["components"]} <= {"BLOCKED_NO_SPEC", "IMPLEMENTED_AND_TESTED"}


def test_no_conformance_claim_without_spec():
    req = json.loads(REQ.read_text())
    blocked = any(c["conformance"] == "BLOCKED_NO_SPEC" for c in req["components"])
    if not blocked:
        return
    for p in list(REPO_ROOT.glob("*.md")) + list((REPO_ROOT / "ana-ecc").rglob("*.md")) + \
            list((REPO_ROOT / "reports").glob("*.md")):
        for line in p.read_text(encoding="utf-8").splitlines():
            if CLAIM.search(line) and not re.search(r"\bnot\b|لا|غير", line, re.I):
                raise AssertionError(f"{p.name}: unsupported ANA-ECC conformance claim: {line[:120]}")


def test_readiness_does_not_pass_ana_ecc_without_spec():
    r = json.loads((REPO_ROOT / "reports/readiness.json").read_text())
    for k in ("ANA-ECC_v0.3", "ANA-ECC_v0.4"):
        assert not str(r["gates"].get(k, "")).startswith("PASS")

import pytest

from pure_data.normalization.atoms import Atom, AtomAllocator, Verification, validate_atom


def _atom(**kw):
    base = dict(atom_id="B09.C01.S01.A000001", block="cybersecurity", cell="cwe", stem_cell="weakness",
                knowledge_type="fact", subject="CWE-79", relation="name", value="XSS", source_id="mitre-cwe",
                source_url="https://cwe.mitre.org", source_revision="4.15", source_license="custom",
                source_location="cwec.xml", provenance_type="official-specification")
    base.update(kw)
    return Atom(**base).seal()


def test_allocator_sequence():
    a = AtomAllocator("B09", 1)
    assert a.next(1) == "B09.C01.S01.A000001"
    assert a.next(1) == "B09.C01.S01.A000002"
    assert a.next(2) == "B09.C01.S02.A000001"
    with pytest.raises(ValueError):
        AtomAllocator("B99", 1)


def test_valid_atom():
    assert validate_atom(_atom().to_dict()) == []


def test_active_requires_evidence():
    errs = validate_atom(_atom(status="active").to_dict())
    assert any("evidence" in e for e in errs)
    ok = _atom(status="active", verification=Verification(True, False, None, ["sha256 ok"]))
    assert validate_atom(ok.to_dict()) == []


def test_counterfactual_must_be_machine_generated():
    d = _atom(knowledge_type="counterfactual").to_dict()
    assert validate_atom(d)
    d2 = _atom(knowledge_type="counterfactual", provenance_type="machine-generated").to_dict()
    assert validate_atom(d2) == []


def test_seal_is_deterministic():
    assert _atom().sha256 == _atom().sha256
    assert _atom().sha256 != _atom(value="other").sha256

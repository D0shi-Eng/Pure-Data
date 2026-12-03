from pure_data.validation.checksums import sha256_bytes, sha256_file, verify_checksums, write_checksums
from pure_data.validation.decontam import ContaminationIndex, EvalItem
from pure_data.validation.dedup import exact_duplicates, near_duplicates


def test_sha256_known_vector(tmp_path):
    p = tmp_path / "f"; p.write_bytes(b"abc")
    assert sha256_file(p) == sha256_bytes(b"abc") == \
        "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"


def test_checksum_file_detects_tamper(tmp_path):
    files = []
    for i in range(3):
        p = tmp_path / f"f{i}"; p.write_text(str(i)); files.append(p)
    out = tmp_path / "SUMS"
    assert write_checksums(tmp_path, files, out) == 3
    assert not verify_checksums(tmp_path, out)["mismatched"]
    files[1].write_text("tampered")
    assert verify_checksums(tmp_path, out)["mismatched"]


def test_exact_duplicates():
    groups = exact_duplicates([("a", "same text"), ("b", "same text"), ("c", "other")])
    assert any(sorted(v) == ["a", "b"] for v in groups.values())


def test_near_duplicates():
    base = "The quick brown fox jumps over the lazy dog. " * 20
    docs = {"a": base, "b": base + " extra words here", "c": "completely unrelated content " * 30}
    pairs = {(x, y) for x, y, _ in near_duplicates(docs, 0.7)}
    assert ("a", "b") in pairs or ("b", "a") in pairs
    assert not any("c" in p for p in pairs)


def test_decontamination_detects_leak():
    q = "Write a function that returns the sum of two integers a and b without using plus operator ever"
    idx = ContaminationIndex([EvalItem("he/1", q)])
    assert any(h["method"] == "exact" for h in idx.check(q))
    assert any("gram" in h["method"] for h in idx.check("prefix text " + q + " suffix"))
    assert idx.check("totally unrelated training sample about databases and indexes") == []


def test_vectorised_minhash_equals_reference():
    from pure_data.validation.dedup import minhash, minhash_reference, shingles
    sh = shingles("the quick brown fox jumps over the lazy dog " * 30 + "unique tail words here")
    assert minhash(sh) == minhash_reference(sh)

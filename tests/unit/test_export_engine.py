import gzip
import json
from pathlib import Path

from pure_data.normalization import export as ex


def _fake(sid, f: Path):
    for line in f.read_text().splitlines():
        yield {"id": line, "outcome": {"class": "unverified"}}


def _setup(tmp_path, monkeypatch, n=4):
    monkeypatch.setitem(ex.CHUNK_FUNCS, "fake", _fake)
    ins = []
    for i in range(n):
        p = tmp_path / f"in{i}.txt"; p.write_text("\n".join(f"{i}-{k}" for k in range(5))); ins.append(p)
    return ins


def _read(p):
    with gzip.open(p, "rt") as fh:
        return [json.loads(x)["id"] for x in fh]


def test_chunked_export_assembles_all_records_in_order(tmp_path, monkeypatch):
    ins = _setup(tmp_path, monkeypatch)
    out = tmp_path / "o.jsonl.gz"
    r = ex.chunked_export("t", "fake", "s", out, ins, "", workers=1, log=lambda *_: None)
    assert r.records == 20 and _read(out) == [f"{i}-{k}" for i in range(4) for k in range(5)]
    assert json.loads(r.note[:r.note.index("}") + 1]) == {"unverified": 20}


def test_resume_processes_only_missing_chunks(tmp_path, monkeypatch):
    ins = _setup(tmp_path, monkeypatch)
    out = tmp_path / "o.jsonl.gz"
    ex.chunked_export("t", "fake", "s", out, ins, "", workers=1, log=lambda *_: None)
    (out.parent / ".o.jsonl.gz.parts" / "part-00002.jsonl.gz").unlink()  # simulate interruption
    calls = []
    orig = ex.CHUNK_FUNCS["fake"]
    monkeypatch.setitem(ex.CHUNK_FUNCS, "fake", lambda sid, f: (calls.append(f.name), (yield from orig(sid, f))))
    msgs = []
    ex.chunked_export("t", "fake", "s", out, ins, "", workers=1, log=msgs.append)
    assert "3 already done, 1 to process" in msgs[0]
    assert len(_read(out)) == 20


def test_writer_is_atomic(tmp_path):
    w = ex.Writer(tmp_path / "a.jsonl.gz")
    w.write({"x": 1})
    assert not (tmp_path / "a.jsonl.gz").exists()
    w.close()
    assert (tmp_path / "a.jsonl.gz").exists() and not (tmp_path / "a.jsonl.gz.tmp").exists()


def test_streaming_parquet_roundtrip(tmp_path):
    import pyarrow.parquet as pq
    src = tmp_path / "x.jsonl.gz"
    with gzip.open(src, "wt") as fh:
        for i in range(5000):
            fh.write(json.dumps({"id": i, "nested": {"a": i}, **({"late": 1} if i == 4500 else {})}) + "\n")
    out = tmp_path / "x.parquet"
    assert ex.to_parquet(src, out, batch=1000) == 5000
    t = pq.read_table(out)
    assert t.num_rows == 5000 and '"late"' in [v for v in t.column("_extra").to_pylist() if v][0]

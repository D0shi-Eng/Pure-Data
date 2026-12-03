import gzip
import json

from pure_data.validation import readiness as rd


def _w(p, recs):
    with gzip.open(p, "wt") as fh:
        for r in recs:
            fh.write(json.dumps(r) + "\n")


def test_chat_validation(tmp_path):
    p = tmp_path / "c.jsonl.gz"
    _w(p, [{"messages": [{"role": "user", "content": "hi"}, {"role": "assistant", "content": "yo"}]}] * 200
       + [{"messages": [{"role": "user", "content": "x"}]}])
    r = rd.check_chat_file(p)
    assert r["checked"] == 201 and r["invalid"] == 1 and r["ready"] and r["fits_2048"] == 1.0


def test_instruction_rejects_empty(tmp_path):
    p = tmp_path / "i.jsonl.gz"
    _w(p, [{"instruction": "", "response": "x"}])
    assert not rd.check_instruction_file(p)["ready"]

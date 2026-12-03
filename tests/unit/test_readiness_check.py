"""The readiness checker must fail on bad data (guards against vacuous PASS)."""
import gzip
import json
import shutil

import pytest

from pure_data.config import REPO_ROOT

tokenizers = pytest.importorskip("tokenizers")
pytest.importorskip("datasets")
pytest.importorskip("jsonschema")
from pure_data.training import readiness_check as rc  # noqa: E402


@pytest.fixture
def tok():
    from tokenizers import Tokenizer, models, pre_tokenizers
    vocab = {"[UNK]": 0, "<|endoftext|>": 1, "<|im_start|>": 2, "<|im_end|>": 3}
    t = Tokenizer(models.WordLevel(vocab, unk_token="[UNK]"))
    t.pre_tokenizer = pre_tokenizers.Whitespace()
    t.add_special_tokens(["<|endoftext|>", "<|im_start|>", "<|im_end|>"])
    return t


@pytest.fixture
def root(tmp_path):
    shutil.copytree(REPO_ROOT / "schemas", tmp_path / "schemas")
    d = tmp_path / "reports/decontamination"
    d.mkdir(parents=True)
    (d / "suspected.jsonl").write_text(json.dumps({"file": "x", "id": "bad-suspect", "hits": [
        {"method": "exact", "eval_id": "ev-1", "score": 1}]}) + "\n")
    (d / "eval_instance_ids.txt").write_text("owner__repo-1\n")
    return tmp_path


PROV = {"source_id": "s", "license": "mit"}


def _chat(i, **kw):
    return {"id": f"c{i}", "messages": [{"role": "user", "content": "q"}, {"role": "assistant", "content": "a"}],
            "provenance": PROV, **kw}


def _write(root, task, name, recs):
    p = root / "training/approved" / task / name
    p.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(p, "wt") as fh:
        for r in recs:
            fh.write(json.dumps(r) + "\n")
    return p


def test_good_chat_file_passes(root, tok):
    r = rc.check_file(_write(root, "sft", "ok.chat.jsonl.gz", [_chat(i) for i in range(20)]), tok, root)
    assert r["ready"] and r["batches_collated"] >= 1 and r["schema_errors"] == 0


@pytest.mark.parametrize("bad", [
    {"messages": [{"role": "user", "content": "q"}]},              # no assistant turn: schema error
    {"provenance": {"source_id": "s"}},                             # no licence
    {"id": "bad-suspect"},                                          # decontamination suspect
])
def test_bad_chat_record_fails(root, tok, bad):
    recs = [_chat(i) for i in range(10)] + [{**_chat(99), **bad}]
    assert not rc.check_file(_write(root, "sft", "bad.chat.jsonl.gz", recs), tok, root)["ready"]


def test_undeclared_tool_fails(root, tok):
    rec = {"id": "t1", "format": "tool-calling", "tools": [{"name": "Bash", "input_schema": {"type": "object"}}],
           "messages": [{"role": "user", "content": "q"},
                        {"role": "assistant", "content": "", "tool_calls": [
                            {"function": {"name": "Delete", "arguments": "{}"}}]}], "provenance": PROV}
    r = rc.check_file(_write(root, "tool-calling", "t.jsonl.gz", [rec] * 9), tok, root)
    assert not r["ready"] and r["tool_call_errors"] == 9


def test_eval_instance_fails(root, tok):
    rec = {"id": "a1", "format": "agent-trajectory", "instance_id": "owner__repo-1", "outcome": {"class": "x"},
           "messages": [{"role": "user", "content": "q"}, {"role": "assistant", "content": "a"}], "provenance": PROV}
    assert not rc.check_file(_write(root, "agent", "a.jsonl.gz", [rec] * 9), tok, root)["ready"]


def test_collate_masks_prompt():
    b = rc.collate([([5, 6, 7], [-100, -100, 7]), ([5], [-100])], pad_id=0)
    assert b["input_ids"].tolist() == [[5, 6, 7], [5, 0, 0]]
    assert b["attention_mask"].tolist() == [[1, 1, 1], [1, 0, 0]]
    assert b["labels"].tolist() == [[-100, -100, 7], [-100, -100, -100]]

# training/

- `approved/` — the only data approved for training (SFT/LoRA/QLoRA: `sft/`; `agent/`; `tool-calling/`;
  `counterfactual/`; `knowledge-atoms/`; `pretraining/`). Every record: licence PROVEN in
  `config/licence_evidence.json`, not a decontamination suspect, not an evaluation instance, no secret-like
  string, not an exact same-version duplicate. Counts, sizes and SHA-256: `reports/approval.json`;
  loader/tokenizer checks: `reports/readiness.json`.
- `quarantine/` — ids and reasons of withheld records only (no content).
- `approved/agent/nvidia-swe-hero.jsonl.gz` is not in the GitHub repository (LFS storage cap); rebuild it
  with `pure-data approve --only nvidia-swe-hero` and compare against the SHA-256 in `reports/approval.json`.

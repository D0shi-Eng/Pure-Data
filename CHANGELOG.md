# Changelog

## 0.1.0 — 2026-12-03
- Source registry (189 official sources, 13 categories) with per-source manifests.
- Resumable acquisition: git (pinned SHA), Hugging Face (revision-pinned, LFS sha256), HTTP (Range resume), bulk/API strategies.
- Verification (sha256, git revision, HF listing), secret scan, safe extraction, dedup, decontamination.
- Exports: JSONL, Parquet, chat, instruction, trajectories, knowledge atoms, synthetic counterfactuals (separated).
- CLI, PowerShell launcher, offline test-suite and CI.

# Contributing

1. `pip install -e . pytest` then `pytest -q` (offline; CI never downloads data).
2. New source: add a `Source(...)` entry in `src/pure_data/registry_data.py` with the official URL, then `pure-data sources build`. Every source must have a manifest; never mark a source `DOWNLOADED` without a revision and evidence (enforced by `tests/unit/test_manifest.py`).
3. Never commit data you have not verified the licence for, files over 95 MB, or anything flagged by the secret scanner.
4. Keep evaluation data under `evaluation/` and machine-generated data under a `counterfactual/` folder.

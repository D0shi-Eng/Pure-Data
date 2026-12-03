# CommitPackFT

- **Source ID:** `commitpackft`
- **Original URL:** https://huggingface.co/datasets/bigcode/commitpackft
- **Kind:** huggingface-dataset · **Role:** training · **Provenance:** human-authored
- **Revision:** `fc56fe33c030c6daa414c2b112c932b8eed085e6` · **Snapshot date:** 2023-08-20
- **Licence (publisher-reported):** mit
- **Download status:** **DOWNLOADED** · **Verification:** **VERIFIED**
- **Files / bytes downloaded:** 282 / 1580515642
- **Scope:** all files of the dataset repository at pinned revision

## What is in this folder
This folder is the Tier-1 (GitHub) record for the source: this card and `manifest.json`.
The raw data lives in the Tier-2 local store at `<store_root>/datasets/02-software-engineering/commits/commitpackft/raw/`
(`raw/`, `normalized/`, `metadata/`, `reports/`, `checksums.sha256`), produced by
`pure-data download --source commitpackft` and checked by `pure-data verify --source commitpackft`.

## Verification evidence
- HF revision fc56fe33c030c6daa414c2b112c932b8eed085e6: 280/282 files, 275 verified against LFS sha256, sizes checked for all
- HF revision fc56fe33c030c6daa414c2b112c932b8eed085e6: 282/282 files, 277 verified against LFS sha256, sizes checked for all
- 2026-12-03T09:43:22+00:00 integrity: 282 files match publisher size+sha256; 0 mismatched; 0 not downloaded
- 2026-12-03T09:43:30+00:00 secret scan: 4 pattern hits (see reports/secret_scan.json in store)

## Known limitations
- 2 file errors, first: https://huggingface.co/datasets/bigcode/commitpackft/resolve/fc56fe33c030c6daa414c2b112c932b8eed085e6/data/c#/data.jsonl: HTTP 404
- 4 secret-like strings found upstream (often test fixtures); records containing them are excluded from training exports.

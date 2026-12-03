# HF Transformers

- **Source ID:** `transformers`
- **Original URL:** https://github.com/huggingface/transformers
- **Kind:** git-repository · **Role:** training · **Provenance:** human-authored
- **Revision:** `361580dc5400f3777177a02c0f825a7de7f65b67` · **Snapshot date:** 2026-12-03
- **Licence (publisher-reported):** Apache-2.0
- **Download status:** **DOWNLOADED** · **Verification:** **VERIFIED**
- **Files / bytes downloaded:** 6322 / 94523002
- **Scope:** source tree at pinned commit (shallow clone, depth=1)

## What is in this folder
This folder is the Tier-1 (GitHub) record for the source: this card and `manifest.json`.
The raw data lives in the Tier-2 local store at `<store_root>/datasets/13-ai-engineering/transformers/raw/`
(`raw/`, `normalized/`, `metadata/`, `reports/`, `checksums.sha256`), produced by
`pure-data download --source transformers` and checked by `pure-data verify --source transformers`.

## Verification evidence
- git checkout HEAD == 361580dc5400f3777177a02c0f825a7de7f65b67; 6324 tracked files; 6322 files on disk (94523002 bytes)
- 2026-12-03T09:40:11+00:00 integrity: git HEAD=361580dc5400f3777177a02c0f825a7de7f65b67 expected=361580dc5400f3777177a02c0f825a7de7f65b67; working tree clean vs commit tree
- 2026-12-03T09:40:16+00:00 secret scan: 1 pattern hits (see reports/secret_scan.json in store)
- 2026-12-03T10:08:58+00:00 normalized file index: 6322 files, 0 non-UTF-8 text files
- 2026-12-03T15:22:44+00:00 licence Apache-2.0 identified from local file LICENSE at revision 361580dc5400f3777177a02c0f825a7de7f65b67 (publisher API unavailable)

## Known limitations
- GitHub metadata unavailable: https://api.github.com/repos/huggingface/transformers: HTTP 403
- 1 secret-like strings found upstream (often test fixtures); records containing them are excluded from training exports.

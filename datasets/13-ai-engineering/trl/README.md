# TRL

- **Source ID:** `trl`
- **Original URL:** https://github.com/huggingface/trl
- **Kind:** git-repository · **Role:** training · **Provenance:** human-authored
- **Revision:** `45869426737a6c8a53d00a3d2f25cb8775fc365b` · **Snapshot date:** 2026-12-03
- **Licence (publisher-reported):** Apache-2.0
- **Download status:** **DOWNLOADED** · **Verification:** **VERIFIED**
- **Files / bytes downloaded:** 725 / 11536518
- **Scope:** source tree at pinned commit (shallow clone, depth=1)

## What is in this folder
This folder is the Tier-1 (GitHub) record for the source: this card and `manifest.json`.
The raw data lives in the Tier-2 local store at `<store_root>/datasets/13-ai-engineering/trl/raw/`
(`raw/`, `normalized/`, `metadata/`, `reports/`, `checksums.sha256`), produced by
`pure-data download --source trl` and checked by `pure-data verify --source trl`.

## Verification evidence
- git checkout HEAD == 45869426737a6c8a53d00a3d2f25cb8775fc365b; 728 tracked files; 725 files on disk (11536518 bytes)
- 2026-12-03T09:40:19+00:00 integrity: git HEAD=45869426737a6c8a53d00a3d2f25cb8775fc365b expected=45869426737a6c8a53d00a3d2f25cb8775fc365b; working tree clean vs commit tree
- 2026-12-03T09:40:19+00:00 secret scan: 1 pattern hits (see reports/secret_scan.json in store)
- 2026-12-03T10:08:59+00:00 normalized file index: 725 files, 0 non-UTF-8 text files
- 2026-12-03T15:22:44+00:00 licence Apache-2.0 identified from local file LICENSE at revision 45869426737a6c8a53d00a3d2f25cb8775fc365b (publisher API unavailable)

## Known limitations
- GitHub metadata unavailable: https://api.github.com/repos/huggingface/trl: HTTP 403
- 1 secret-like strings found upstream (often test fixtures); records containing them are excluded from training exports.

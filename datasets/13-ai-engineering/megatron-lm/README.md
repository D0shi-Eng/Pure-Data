# NVIDIA Megatron-LM

- **Source ID:** `megatron-lm`
- **Original URL:** https://github.com/NVIDIA/Megatron-LM
- **Kind:** git-repository · **Role:** training · **Provenance:** human-authored
- **Revision:** `62bc88bff1dce16621233baaae2eeb519e76d31a` · **Snapshot date:** 2026-12-03
- **Licence (publisher-reported):** Apache-2.0
- **Download status:** **DOWNLOADED** · **Verification:** **VERIFIED**
- **Files / bytes downloaded:** 3641 / 74692596
- **Scope:** source tree at pinned commit (shallow clone, depth=1)

## What is in this folder
This folder is the Tier-1 (GitHub) record for the source: this card and `manifest.json`.
The raw data lives in the Tier-2 local store at `<store_root>/datasets/13-ai-engineering/megatron-lm/raw/`
(`raw/`, `normalized/`, `metadata/`, `reports/`, `checksums.sha256`), produced by
`pure-data download --source megatron-lm` and checked by `pure-data verify --source megatron-lm`.

## Verification evidence
- git checkout HEAD == 62bc88bff1dce16621233baaae2eeb519e76d31a; 3647 tracked files; 3641 files on disk (74692596 bytes)
- 2026-12-03T09:41:45+00:00 integrity: git HEAD=62bc88bff1dce16621233baaae2eeb519e76d31a expected=62bc88bff1dce16621233baaae2eeb519e76d31a; working tree clean vs commit tree
- 2026-12-03T09:41:49+00:00 secret scan: 2 pattern hits (see reports/secret_scan.json in store)
- 2026-12-03T10:09:19+00:00 normalized file index: 3641 files, 0 non-UTF-8 text files
- 2026-12-03T15:22:44+00:00 licence Apache-2.0 identified from local file LICENSE at revision 62bc88bff1dce16621233baaae2eeb519e76d31a (publisher API unavailable)

## Known limitations
- GitHub metadata unavailable: https://api.github.com/repos/NVIDIA/Megatron-LM: HTTP 403
- 2 secret-like strings found upstream (often test fixtures); records containing them are excluded from training exports.

# Unsloth

- **Source ID:** `unsloth`
- **Original URL:** https://github.com/unslothai/unsloth
- **Kind:** git-repository · **Role:** training · **Provenance:** human-authored
- **Revision:** `40762f75086a64a6f254d698a7e4fcc03fc57ebb` · **Snapshot date:** 2026-12-03
- **Licence (publisher-reported):** AGPL-3.0
- **Download status:** **DOWNLOADED** · **Verification:** **VERIFIED**
- **Files / bytes downloaded:** 13178 / 226593223
- **Scope:** source tree at pinned commit (shallow clone, depth=1)

## What is in this folder
This folder is the Tier-1 (GitHub) record for the source: this card and `manifest.json`.
The raw data lives in the Tier-2 local store at `<store_root>/datasets/13-ai-engineering/unsloth/raw/`
(`raw/`, `normalized/`, `metadata/`, `reports/`, `checksums.sha256`), produced by
`pure-data download --source unsloth` and checked by `pure-data verify --source unsloth`.

## Verification evidence
- git checkout HEAD == 40762f75086a64a6f254d698a7e4fcc03fc57ebb; 13178 tracked files; 13178 files on disk (226593223 bytes)
- 2026-12-03T09:40:24+00:00 integrity: git HEAD=40762f75086a64a6f254d698a7e4fcc03fc57ebb expected=40762f75086a64a6f254d698a7e4fcc03fc57ebb; working tree clean vs commit tree
- 2026-12-03T09:40:40+00:00 secret scan: 50 pattern hits (see reports/secret_scan.json in store)
- 2026-12-03T10:09:09+00:00 normalized file index: 13178 files, 0 non-UTF-8 text files
- 2026-12-03T15:22:44+00:00 licence AGPL-3.0 identified from local file COPYING at revision 40762f75086a64a6f254d698a7e4fcc03fc57ebb (publisher API unavailable)

## Known limitations
- GitHub metadata unavailable: https://api.github.com/repos/unslothai/unsloth: HTTP 403
- 50 secret-like strings found upstream (often test fixtures); records containing them are excluded from training exports.

# Docker Moby

- **Source ID:** `moby`
- **Original URL:** https://github.com/moby/moby
- **Kind:** git-repository · **Role:** training · **Provenance:** human-authored
- **Revision:** `da8c0e4b5d83ea1c801b9aa8dfcd419cb0142fbe` · **Snapshot date:** 2026-12-03
- **Licence (publisher-reported):** Apache-2.0
- **Download status:** **DOWNLOADED** · **Verification:** **VERIFIED**
- **Files / bytes downloaded:** 13522 / 112793112
- **Scope:** source tree at pinned commit (shallow clone, depth=1)

## What is in this folder
This folder is the Tier-1 (GitHub) record for the source: this card and `manifest.json`.
The raw data lives in the Tier-2 local store at `<store_root>/datasets/14-infrastructure/moby/raw/`
(`raw/`, `normalized/`, `metadata/`, `reports/`, `checksums.sha256`), produced by
`pure-data download --source moby` and checked by `pure-data verify --source moby`.

## Verification evidence
- git checkout HEAD == da8c0e4b5d83ea1c801b9aa8dfcd419cb0142fbe; 13528 tracked files; 13522 files on disk (112793112 bytes)
- 2026-12-03T09:34:09+00:00 integrity: git HEAD=da8c0e4b5d83ea1c801b9aa8dfcd419cb0142fbe expected=da8c0e4b5d83ea1c801b9aa8dfcd419cb0142fbe; working tree clean vs commit tree
- 2026-12-03T09:34:20+00:00 secret scan: 2 pattern hits (see reports/secret_scan.json in store)
- 2026-12-03T10:08:15+00:00 normalized file index: 13522 files, 0 non-UTF-8 text files
- 2026-12-03T15:22:44+00:00 licence Apache-2.0 identified from local file LICENSE at revision da8c0e4b5d83ea1c801b9aa8dfcd419cb0142fbe (publisher API unavailable)

## Known limitations
- GitHub metadata unavailable: https://api.github.com/repos/moby/moby: HTTP 403
- 2 secret-like strings found upstream (often test fixtures); records containing them are excluded from training exports.

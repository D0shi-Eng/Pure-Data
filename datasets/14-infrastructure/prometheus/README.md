# Prometheus

- **Source ID:** `prometheus`
- **Original URL:** https://github.com/prometheus/prometheus
- **Kind:** git-repository · **Role:** training · **Provenance:** human-authored
- **Revision:** `a84ec3bab53c3c9206720d0f3a1fa83b3c7f7675` · **Snapshot date:** 2026-12-03
- **Licence (publisher-reported):** Apache-2.0
- **Download status:** **DOWNLOADED** · **Verification:** **VERIFIED**
- **Files / bytes downloaded:** 1777 / 31747038
- **Scope:** source tree at pinned commit (shallow clone, depth=1)

## What is in this folder
This folder is the Tier-1 (GitHub) record for the source: this card and `manifest.json`.
The raw data lives in the Tier-2 local store at `<store_root>/datasets/14-infrastructure/prometheus/raw/`
(`raw/`, `normalized/`, `metadata/`, `reports/`, `checksums.sha256`), produced by
`pure-data download --source prometheus` and checked by `pure-data verify --source prometheus`.

## Verification evidence
- git checkout HEAD == a84ec3bab53c3c9206720d0f3a1fa83b3c7f7675; 1777 tracked files; 1777 files on disk (31747038 bytes)
- 2026-12-03T09:34:50+00:00 integrity: git HEAD=a84ec3bab53c3c9206720d0f3a1fa83b3c7f7675 expected=a84ec3bab53c3c9206720d0f3a1fa83b3c7f7675; working tree clean vs commit tree
- 2026-12-03T09:34:51+00:00 secret scan: 1 pattern hits (see reports/secret_scan.json in store)
- 2026-12-03T10:08:18+00:00 normalized file index: 1777 files, 0 non-UTF-8 text files
- 2026-12-03T15:22:44+00:00 licence Apache-2.0 identified from local file LICENSE at revision a84ec3bab53c3c9206720d0f3a1fa83b3c7f7675 (publisher API unavailable)

## Known limitations
- GitHub metadata unavailable: https://api.github.com/repos/prometheus/prometheus: HTTP 403
- 1 secret-like strings found upstream (often test fixtures); records containing them are excluded from training exports.

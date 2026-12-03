# Kubernetes

- **Source ID:** `kubernetes`
- **Original URL:** https://github.com/kubernetes/kubernetes
- **Kind:** git-repository · **Role:** training · **Provenance:** human-authored
- **Revision:** `95543ece9b16e17d866212c9079d7757fee5220e` · **Snapshot date:** 2026-12-03
- **Licence (publisher-reported):** Apache-2.0
- **Download status:** **DOWNLOADED** · **Verification:** **VERIFIED**
- **Files / bytes downloaded:** 32096 / 289139547
- **Scope:** source tree at pinned commit (shallow clone, depth=1)

## What is in this folder
This folder is the Tier-1 (GitHub) record for the source: this card and `manifest.json`.
The raw data lives in the Tier-2 local store at `<store_root>/datasets/14-infrastructure/kubernetes/raw/`
(`raw/`, `normalized/`, `metadata/`, `reports/`, `checksums.sha256`), produced by
`pure-data download --source kubernetes` and checked by `pure-data verify --source kubernetes`.

## Verification evidence
- git checkout HEAD == 95543ece9b16e17d866212c9079d7757fee5220e; 32101 tracked files; 32096 files on disk (289139547 bytes)
- 2026-12-03T09:33:36+00:00 integrity: git HEAD=95543ece9b16e17d866212c9079d7757fee5220e expected=95543ece9b16e17d866212c9079d7757fee5220e; working tree clean vs commit tree
- 2026-12-03T09:34:07+00:00 secret scan: 70 pattern hits (see reports/secret_scan.json in store)
- 2026-12-03T10:08:06+00:00 normalized file index: 32096 files, 0 non-UTF-8 text files
- 2026-12-03T15:22:44+00:00 licence Apache-2.0 identified from local file LICENSE at revision 95543ece9b16e17d866212c9079d7757fee5220e (publisher API unavailable)

## Known limitations
- GitHub metadata unavailable: https://api.github.com/repos/kubernetes/kubernetes: HTTP 403
- 70 secret-like strings found upstream (often test fixtures); records containing them are excluded from training exports.

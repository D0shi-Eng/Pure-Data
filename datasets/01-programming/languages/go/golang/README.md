# Go

- **Source ID:** `golang`
- **Original URL:** https://github.com/golang/go
- **Kind:** git-repository · **Role:** training · **Provenance:** human-authored
- **Revision:** `74f57fa2fc09dd419c7ec6e907f212c09de5edbf` · **Snapshot date:** 2026-12-03
- **Licence (publisher-reported):** BSD-3-Clause
- **Download status:** **DOWNLOADED** · **Verification:** **VERIFIED**
- **Files / bytes downloaded:** 16596 / 160259894
- **Scope:** source tree at pinned commit (shallow clone, depth=1)

## What is in this folder
This folder is the Tier-1 (GitHub) record for the source: this card and `manifest.json`.
The raw data lives in the Tier-2 local store at `<store_root>/datasets/01-programming/languages/go/golang/raw/`
(`raw/`, `normalized/`, `metadata/`, `reports/`, `checksums.sha256`), produced by
`pure-data download --source golang` and checked by `pure-data verify --source golang`.

## Verification evidence
- git checkout HEAD == 74f57fa2fc09dd419c7ec6e907f212c09de5edbf; 16596 tracked files; 16596 files on disk (160259894 bytes)
- 2026-12-03T09:25:53+00:00 integrity: git HEAD=74f57fa2fc09dd419c7ec6e907f212c09de5edbf expected=74f57fa2fc09dd419c7ec6e907f212c09de5edbf; working tree clean vs commit tree
- 2026-12-03T09:26:04+00:00 secret scan: 2 pattern hits (see reports/secret_scan.json in store)
- 2026-12-03T10:05:51+00:00 normalized file index: 16596 files, 10 non-UTF-8 text files
- 2026-12-03T15:22:44+00:00 licence BSD-3-Clause identified from local file LICENSE at revision 74f57fa2fc09dd419c7ec6e907f212c09de5edbf (publisher API unavailable)

## Known limitations
- GitHub metadata unavailable: https://api.github.com/repos/golang/go: HTTP 403
- 2 secret-like strings found upstream (often test fixtures); records containing them are excluded from training exports.

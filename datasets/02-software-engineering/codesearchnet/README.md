# CodeSearchNet

- **Source ID:** `codesearchnet`
- **Original URL:** https://github.com/github/CodeSearchNet
- **Kind:** git-repository · **Role:** training · **Provenance:** human-authored
- **Revision:** `106e827405c968597da938f6b373d30183918869` · **Snapshot date:** 2026-12-03
- **Licence (publisher-reported):** MIT
- **Download status:** **DOWNLOADED** · **Verification:** **VERIFIED**
- **Files / bytes downloaded:** 162 / 111637748
- **Scope:** source tree at pinned commit (shallow clone, depth=1)

## What is in this folder
This folder is the Tier-1 (GitHub) record for the source: this card and `manifest.json`.
The raw data lives in the Tier-2 local store at `<store_root>/datasets/02-software-engineering/codesearchnet/raw/`
(`raw/`, `normalized/`, `metadata/`, `reports/`, `checksums.sha256`), produced by
`pure-data download --source codesearchnet` and checked by `pure-data verify --source codesearchnet`.

## Verification evidence
- git checkout HEAD == 106e827405c968597da938f6b373d30183918869; 162 tracked files; 162 files on disk (111637748 bytes)
- 2026-12-03T09:24:43+00:00 integrity: git HEAD=106e827405c968597da938f6b373d30183918869 expected=106e827405c968597da938f6b373d30183918869; working tree clean vs commit tree
- 2026-12-03T09:24:43+00:00 secret scan: 0 pattern hits (see reports/secret_scan.json in store)
- 2026-12-03T10:05:24+00:00 normalized file index: 162 files, 0 non-UTF-8 text files
- 2026-12-03T15:22:44+00:00 licence MIT identified from local file LICENSE at revision 106e827405c968597da938f6b373d30183918869 (publisher API unavailable)

## Known limitations
- The GitHub repo holds tooling; the corpus zips were hosted on S3 (s3.amazonaws.com/code-search-net) which GitHub archived.
- GitHub metadata unavailable: https://api.github.com/repos/github/CodeSearchNet: HTTP 403

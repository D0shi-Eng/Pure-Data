# Architecture Decision Records

- **Source ID:** `adr-github`
- **Original URL:** https://github.com/adr/adr.github.io
- **Kind:** git-repository · **Role:** training · **Provenance:** human-authored
- **Revision:** `4f9bd9eada62fd06ee3ce3c3a8e988623a219a78` · **Snapshot date:** 2026-12-03
- **Licence (publisher-reported):** MIT
- **Download status:** **DOWNLOADED** · **Verification:** **VERIFIED**
- **Files / bytes downloaded:** 37 / 1466486
- **Scope:** source tree at pinned commit (shallow clone, depth=1)

## What is in this folder
This folder is the Tier-1 (GitHub) record for the source: this card and `manifest.json`.
The raw data lives in the Tier-2 local store at `<store_root>/datasets/04-clean-architecture/adr-github/raw/`
(`raw/`, `normalized/`, `metadata/`, `reports/`, `checksums.sha256`), produced by
`pure-data download --source adr-github` and checked by `pure-data verify --source adr-github`.

## Verification evidence
- git checkout HEAD == 4f9bd9eada62fd06ee3ce3c3a8e988623a219a78; 38 tracked files; 37 files on disk (1466486 bytes)
- 2026-12-03T09:29:15+00:00 integrity: git HEAD=4f9bd9eada62fd06ee3ce3c3a8e988623a219a78 expected=4f9bd9eada62fd06ee3ce3c3a8e988623a219a78; working tree clean vs commit tree
- 2026-12-03T09:29:15+00:00 secret scan: 0 pattern hits (see reports/secret_scan.json in store)
- 2026-12-03T10:07:15+00:00 normalized file index: 37 files, 0 non-UTF-8 text files
- 2026-12-03T15:22:44+00:00 licence MIT identified from local file LICENSE at revision 4f9bd9eada62fd06ee3ce3c3a8e988623a219a78 (publisher API unavailable)

## Known limitations
- GitHub metadata unavailable: https://api.github.com/repos/adr/adr.github.io: HTTP 403
- Contains git submodules; submodule contents are NOT fetched (separate upstreams).

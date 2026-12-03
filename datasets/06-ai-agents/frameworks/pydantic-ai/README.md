# Pydantic AI

- **Source ID:** `pydantic-ai`
- **Original URL:** https://github.com/pydantic/pydantic-ai
- **Kind:** git-repository · **Role:** training · **Provenance:** human-authored
- **Revision:** `c131a4b8a44f3fe1db362e4bd968200b836b47d1` · **Snapshot date:** 2026-12-03
- **Licence (publisher-reported):** MIT
- **Download status:** **DOWNLOADED** · **Verification:** **VERIFIED**
- **Files / bytes downloaded:** 7205 / 405643056
- **Scope:** source tree at pinned commit (shallow clone, depth=1)

## What is in this folder
This folder is the Tier-1 (GitHub) record for the source: this card and `manifest.json`.
The raw data lives in the Tier-2 local store at `<store_root>/datasets/06-ai-agents/frameworks/pydantic-ai/raw/`
(`raw/`, `normalized/`, `metadata/`, `reports/`, `checksums.sha256`), produced by
`pure-data download --source pydantic-ai` and checked by `pure-data verify --source pydantic-ai`.

## Verification evidence
- git checkout HEAD == c131a4b8a44f3fe1db362e4bd968200b836b47d1; 7244 tracked files; 7205 files on disk (405643056 bytes)
- 2026-12-03T09:29:56+00:00 integrity: git HEAD=c131a4b8a44f3fe1db362e4bd968200b836b47d1 expected=c131a4b8a44f3fe1db362e4bd968200b836b47d1; working tree clean vs commit tree
- 2026-12-03T09:30:33+00:00 secret scan: 37 pattern hits (see reports/secret_scan.json in store)
- 2026-12-03T10:07:44+00:00 normalized file index: 7205 files, 0 non-UTF-8 text files
- 2026-12-03T15:22:44+00:00 licence MIT identified from local file LICENSE at revision c131a4b8a44f3fe1db362e4bd968200b836b47d1 (publisher API unavailable)

## Known limitations
- GitHub metadata unavailable: https://api.github.com/repos/pydantic/pydantic-ai: HTTP 403
- 37 secret-like strings found upstream (often test fixtures); records containing them are excluded from training exports.

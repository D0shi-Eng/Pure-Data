# Kotlin docs

- **Source ID:** `kotlin-docs`
- **Original URL:** https://kotlinlang.org/docs/home.html
- **Kind:** website · **Role:** reference · **Provenance:** official-structured
- **Revision:** `405bcf2186dbdca16bd9bb8c849ec3df2243d82e` · **Snapshot date:** 2026-12-03
- **Licence (publisher-reported):** Apache-2.0
- **Download status:** **DOWNLOADED** · **Verification:** **VERIFIED**
- **Files / bytes downloaded:** 1926 / 339997642
- **Scope:** official documentation site; mirrored only where licence permits

## What is in this folder
This folder is the Tier-1 (GitHub) record for the source: this card and `manifest.json`.
The raw data lives in the Tier-2 local store at `<store_root>/datasets/01-programming/languages/kotlin/kotlin-docs/raw/`
(`raw/`, `normalized/`, `metadata/`, `reports/`, `checksums.sha256`), produced by
`pure-data download --source kotlin-docs` and checked by `pure-data verify --source kotlin-docs`.

## Verification evidence
- https://kotlinlang.org/docs/home.html reachable: HTTP 200 (3819 bytes landing page) on 2026-12-03T08:59:06+00:00
- git checkout HEAD == 405bcf2186dbdca16bd9bb8c849ec3df2243d82e; 1926 tracked files; 1926 files on disk (339997642 bytes)
- https://kotlinlang.org/docs/home.html reachable: HTTP 200 (3819 bytes landing page) on 2026-12-03T09:00:31+00:00
- 2026-12-03T09:52:58+00:00 integrity: git HEAD=405bcf2186dbdca16bd9bb8c849ec3df2243d82e expected=405bcf2186dbdca16bd9bb8c849ec3df2243d82e; working tree clean vs commit tree
- 2026-12-03T09:53:01+00:00 secret scan: 2 pattern hits (see reports/secret_scan.json in store)
- 2026-12-03T10:06:06+00:00 normalized file index: 1926 files, 1 non-UTF-8 text files
- 2026-12-03T15:22:44+00:00 licence Apache-2.0 identified from local file LICENSE at revision 405bcf2186dbdca16bd9bb8c849ec3df2243d82e (publisher API unavailable)

## Known limitations
- Website not crawled; mirrored from its official source repository JetBrains/kotlin-web-site.
- Contains git submodules; submodule contents are NOT fetched (separate upstreams).
- 2 secret-like strings found upstream (often test fixtures); records containing them are excluded from training exports.

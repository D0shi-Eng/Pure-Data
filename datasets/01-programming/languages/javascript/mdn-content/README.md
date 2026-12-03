# MDN content

- **Source ID:** `mdn-content`
- **Original URL:** https://github.com/mdn/content
- **Kind:** git-repository · **Role:** training · **Provenance:** human-authored
- **Revision:** `8ee859a23122a00f7f47865e55b90ab88b7da3fa` · **Snapshot date:** 2026-12-03
- **Licence (publisher-reported):** CC0-1.0
- **Download status:** **DOWNLOADED** · **Verification:** **VERIFIED**
- **Files / bytes downloaded:** 16456 / 115849998
- **Scope:** source tree at pinned commit (shallow clone, depth=1)

## What is in this folder
This folder is the Tier-1 (GitHub) record for the source: this card and `manifest.json`.
The raw data lives in the Tier-2 local store at `<store_root>/datasets/01-programming/languages/javascript/mdn-content/raw/`
(`raw/`, `normalized/`, `metadata/`, `reports/`, `checksums.sha256`), produced by
`pure-data download --source mdn-content` and checked by `pure-data verify --source mdn-content`.

## Verification evidence
- git checkout HEAD == 8ee859a23122a00f7f47865e55b90ab88b7da3fa; 16456 tracked files; 16456 files on disk (115849998 bytes)
- 2026-12-03T09:25:42+00:00 integrity: git HEAD=8ee859a23122a00f7f47865e55b90ab88b7da3fa expected=8ee859a23122a00f7f47865e55b90ab88b7da3fa; working tree clean vs commit tree
- 2026-12-03T09:25:51+00:00 secret scan: 4 pattern hits (see reports/secret_scan.json in store)
- 2026-12-03T10:05:42+00:00 normalized file index: 16456 files, 0 non-UTF-8 text files
- 2026-12-03T15:22:44+00:00 licence CC0-1.0 identified from local file LICENSE.md at revision 8ee859a23122a00f7f47865e55b90ab88b7da3fa (publisher API unavailable)

## Known limitations
- GitHub metadata unavailable: https://api.github.com/repos/mdn/content: HTTP 403
- 4 secret-like strings found upstream (often test fixtures); records containing them are excluded from training exports.

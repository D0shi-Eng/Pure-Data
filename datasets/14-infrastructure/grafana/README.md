# Grafana

- **Source ID:** `grafana`
- **Original URL:** https://github.com/grafana/grafana
- **Kind:** git-repository · **Role:** training · **Provenance:** human-authored
- **Revision:** `aadedb9855ecfc8bd8e15cd1eb283d4a35e4e845` · **Snapshot date:** 2026-12-03
- **Licence (publisher-reported):** AGPL-3.0
- **Download status:** **DOWNLOADED** · **Verification:** **VERIFIED**
- **Files / bytes downloaded:** 25438 / 233739260
- **Scope:** source tree at pinned commit (shallow clone, depth=1)

## What is in this folder
This folder is the Tier-1 (GitHub) record for the source: this card and `manifest.json`.
The raw data lives in the Tier-2 local store at `<store_root>/datasets/14-infrastructure/grafana/raw/`
(`raw/`, `normalized/`, `metadata/`, `reports/`, `checksums.sha256`), produced by
`pure-data download --source grafana` and checked by `pure-data verify --source grafana`.

## Verification evidence
- git checkout HEAD == aadedb9855ecfc8bd8e15cd1eb283d4a35e4e845; 25445 tracked files; 25438 files on disk (233739260 bytes)
- 2026-12-03T09:34:55+00:00 integrity: git HEAD=aadedb9855ecfc8bd8e15cd1eb283d4a35e4e845 expected=aadedb9855ecfc8bd8e15cd1eb283d4a35e4e845; working tree clean vs commit tree
- 2026-12-03T09:35:15+00:00 secret scan: 97 pattern hits (see reports/secret_scan.json in store)
- 2026-12-03T10:08:31+00:00 normalized file index: 25438 files, 0 non-UTF-8 text files
- 2026-12-03T15:22:44+00:00 licence AGPL-3.0 identified from local file LICENSE at revision aadedb9855ecfc8bd8e15cd1eb283d4a35e4e845 (publisher API unavailable)

## Known limitations
- GitHub metadata unavailable: https://api.github.com/repos/grafana/grafana: HTTP 403
- 97 secret-like strings found upstream (often test fixtures); records containing them are excluded from training exports.

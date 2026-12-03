# Protocol Buffers

- **Source ID:** `protobuf`
- **Original URL:** https://github.com/protocolbuffers/protobuf
- **Kind:** git-repository · **Role:** training · **Provenance:** human-authored
- **Revision:** `e5bed28d750c106809c00ab179f56ed5826474b0` · **Snapshot date:** 2026-12-03
- **Licence (publisher-reported):** BSD-3-Clause
- **Download status:** **DOWNLOADED** · **Verification:** **VERIFIED**
- **Files / bytes downloaded:** 3804 / 107630859
- **Scope:** source tree at pinned commit (shallow clone, depth=1)

## What is in this folder
This folder is the Tier-1 (GitHub) record for the source: this card and `manifest.json`.
The raw data lives in the Tier-2 local store at `<store_root>/datasets/08-tool-calling/protobuf/raw/`
(`raw/`, `normalized/`, `metadata/`, `reports/`, `checksums.sha256`), produced by
`pure-data download --source protobuf` and checked by `pure-data verify --source protobuf`.

## Verification evidence
- git checkout HEAD == e5bed28d750c106809c00ab179f56ed5826474b0; 3804 tracked files; 3804 files on disk (107630859 bytes)
- 2026-12-03T09:30:50+00:00 integrity: git HEAD=e5bed28d750c106809c00ab179f56ed5826474b0 expected=e5bed28d750c106809c00ab179f56ed5826474b0; working tree clean vs commit tree
- 2026-12-03T09:30:53+00:00 secret scan: 0 pattern hits (see reports/secret_scan.json in store)
- 2026-12-03T10:07:47+00:00 normalized file index: 3804 files, 1 non-UTF-8 text files
- 2026-12-03T15:22:44+00:00 licence BSD-3-Clause identified from local file LICENSE at revision e5bed28d750c106809c00ab179f56ed5826474b0 (publisher API unavailable)

## Known limitations
- GitHub metadata unavailable: https://api.github.com/repos/protocolbuffers/protobuf: HTTP 403
- Contains git submodules; submodule contents are NOT fetched (separate upstreams).

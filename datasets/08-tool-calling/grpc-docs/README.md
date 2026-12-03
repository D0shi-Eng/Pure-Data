# gRPC docs

- **Source ID:** `grpc-docs`
- **Original URL:** https://grpc.io/docs/
- **Kind:** website · **Role:** reference · **Provenance:** official-structured
- **Revision:** `1ab023833e329a77051bf6129234d11482283603` · **Snapshot date:** 2026-12-03
- **Licence (publisher-reported):** Apache-2.0
- **Download status:** **DOWNLOADED** · **Verification:** **VERIFIED**
- **Files / bytes downloaded:** 391 / 20643354
- **Scope:** official documentation site; mirrored only where licence permits

## What is in this folder
This folder is the Tier-1 (GitHub) record for the source: this card and `manifest.json`.
The raw data lives in the Tier-2 local store at `<store_root>/datasets/08-tool-calling/grpc-docs/raw/`
(`raw/`, `normalized/`, `metadata/`, `reports/`, `checksums.sha256`), produced by
`pure-data download --source grpc-docs` and checked by `pure-data verify --source grpc-docs`.

## Verification evidence
- git checkout HEAD == 1ab023833e329a77051bf6129234d11482283603; 392 tracked files; 391 files on disk (20643354 bytes)
- 2026-12-03T09:53:34+00:00 integrity: git HEAD=1ab023833e329a77051bf6129234d11482283603 expected=1ab023833e329a77051bf6129234d11482283603; working tree clean vs commit tree
- 2026-12-03T09:53:34+00:00 secret scan: 0 pattern hits (see reports/secret_scan.json in store)
- 2026-12-03T10:07:45+00:00 normalized file index: 391 files, 0 non-UTF-8 text files
- 2026-12-03T15:22:44+00:00 licence Apache-2.0 identified from local file LICENSE at revision 1ab023833e329a77051bf6129234d11482283603 (publisher API unavailable)

## Known limitations
- site unreachable: HTTPSConnectionPool(host='grpc.io', port=443): Max retries exceeded with url: /docs/ (Caused by ProxyError('Unable to connect to proxy', OSError('Tunnel connection failed: 403 Forbidden (agent proxy: no rule or network setting allows this host)')))
- Website not crawled; mirrored from its official source repository grpc/grpc.io.
- Contains git submodules; submodule contents are NOT fetched (separate upstreams).
- site blocked by this environment's egress network policy (not a publisher outage): HTTPSConnectionPool(host='grpc.io', port=443): Max retries exceeded with url: /docs/ (Caused by ProxyError('Unable to connect to proxy', OSError('Tunnel connection failed: 403 Forbidden (agent proxy: 

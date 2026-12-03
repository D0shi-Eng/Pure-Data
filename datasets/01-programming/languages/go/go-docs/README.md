# Go documentation

- **Source ID:** `go-docs`
- **Original URL:** https://go.dev/doc/
- **Kind:** website · **Role:** reference · **Provenance:** official-structured
- **Revision:** `74f57fa2fc09dd419c7ec6e907f212c09de5edbf` · **Snapshot date:** 2026-12-03
- **Licence (publisher-reported):** BSD-3-Clause
- **Download status:** **DOWNLOADED** · **Verification:** **VERIFIED**
- **Files / bytes downloaded:** 0 / 0
- **Scope:** official documentation site; mirrored only where licence permits

## What is in this folder
This folder is the Tier-1 (GitHub) record for the source: this card and `manifest.json`.
The raw data lives in the Tier-2 local store at `<store_root>/datasets/01-programming/languages/go/go-docs/raw/`
(`raw/`, `normalized/`, `metadata/`, `reports/`, `checksums.sha256`), produced by
`pure-data download --source go-docs` and checked by `pure-data verify --source go-docs`.

## Verification evidence
- Content held by git source golang at revision 74f57fa2fc09dd419c7ec6e907f212c09de5edbf.
- 2026-12-03T09:52:41+00:00 integrity: git HEAD=74f57fa2fc09dd419c7ec6e907f212c09de5edbf expected=74f57fa2fc09dd419c7ec6e907f212c09de5edbf; working tree clean vs commit tree
- 2026-12-03T09:52:50+00:00 secret scan: 2 pattern hits (see reports/secret_scan.json in store)
- 2026-12-03T10:05:51+00:00 normalized file index: 16596 files, 10 non-UTF-8 text files
- 2026-12-03T15:22:44+00:00 licence BSD-3-Clause identified from local file LICENSE at revision 74f57fa2fc09dd419c7ec6e907f212c09de5edbf (publisher API unavailable)

## Known limitations
- site unreachable: HTTPSConnectionPool(host='go.dev', port=443): Max retries exceeded with url: /doc/ (Caused by ProxyError('Unable to connect to proxy', OSError('Tunnel connection failed: 403 Forbidden (agent proxy: no rule or network setting allows this host)')))
- Not crawled: content is acquired from its official source repository golang/go (see the git source with that locator) to avoid duplicates.
- site blocked by this environment's egress network policy (not a publisher outage): HTTPSConnectionPool(host='go.dev', port=443): Max retries exceeded with url: /doc/ (Caused by ProxyError('Unable to connect to proxy', OSError('Tunnel connection failed: 403 Forbidden (agent proxy: no
- 2 secret-like strings found upstream (often test fixtures); records containing them are excluded from training exports.

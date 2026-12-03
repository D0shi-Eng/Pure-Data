# ANA-ECC specification status

**Conformance with ANA-ECC v0.3 / v0.4 is not claimed.** The two papers were not available to the session that
prepared this data (nothing attached; Google Drive connector unavailable; not in git history; no public copy
found). Implementing DBAM, K-DNA, KDAC, AADC, routing, verification rings, KEI etc. without the papers would mean
inventing their definitions, so none of them is implemented.

[`requirements.json`](requirements.json) lists all 21 required components, each `BLOCKED_NO_SPEC`, with what
Pure-Data provides today (`PRECURSOR` = a field that may correspond, unverified; `NONE` = nothing).

## To unblock (owner)
1. Commit the papers as `ana-ecc/spec/ANA-ECC-v0.3.pdf` and `ana-ecc/spec/ANA-ECC-v0.4.pdf` (or their source).
2. Start a session and ask for the data-alignment step; it must transcribe each equation/constant used for data
   preparation into `requirements.json` with page references, then implement and test each component.
3. `tests/data_integrity/test_ana_ecc_claims.py` fails if any document claims conformance while
   `requirements.json` still lists a component as `BLOCKED_NO_SPEC`.

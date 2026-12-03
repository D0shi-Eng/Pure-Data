# Knowledge atoms (ANA-ECC precursor format — conformance NOT claimed)

This folder documents the atom format produced by `pure-data export --format knowledge-atoms`.
It borrows the *names* block → cell → stem cell → atom, provenance and verification state, but the
ANA-ECC v0.3 / v0.4 papers were not available to the build session, so **no conformance to ANA-ECC is
claimed or tested**. The 21 required components and their status are in
[`spec/requirements.json`](spec/requirements.json) (all `BLOCKED_NO_SPEC`); how to unblock is in
[`spec/README.md`](spec/README.md). CWE attribution: [`NOTICE-CWE.md`](NOTICE-CWE.md).

`codata.atoms.*` (NIST CODATA constants) are not published here: their licence could not be verified
(www.nist.gov is blocked by the build network), so they are kept locally under
`staging/normalized/ana-ecc/` and are withheld from training (`training/quarantine/codata-atoms.licence.ids.jsonl.gz`).

- Address: `B<block>.C<cell>.S<stem>.A<nnnnnn>` e.g. `B09.C01.S01.A000001` — allocated deterministically, append-only.
- Schema: [`schemas/knowledge-atom.schema.json`](../schemas/knowledge-atom.schema.json); validator: `pure_data.normalization.atoms.validate_atom`.
- `status: active` requires `verification.source_verified = true` **and** evidence; otherwise atoms stay `quarantine`.
- `knowledge_type: counterfactual` atoms must be `provenance_type: machine-generated` and live only under `counterfactual/` paths.
- `sha256` seals subject, relation, value, conditions, source and location.

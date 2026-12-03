# Knowledge atoms (ANA-ECC-compatible)

This folder documents the atom format produced by `pure-data export --format knowledge-atoms`.
It is **compatible with ANA-ECC concepts** (block → cell → stem cell → atom addressing, provenance,
verification state). It is not a reference implementation of ANA-ECC.

- Address: `B<block>.C<cell>.S<stem>.A<nnnnnn>` e.g. `B09.C01.S01.A000001` — allocated deterministically, append-only.
- Schema: [`schemas/knowledge-atom.schema.json`](../schemas/knowledge-atom.schema.json); validator: `pure_data.normalization.atoms.validate_atom`.
- `status: active` requires `verification.source_verified = true` **and** evidence; otherwise atoms stay `quarantine`.
- `knowledge_type: counterfactual` atoms must be `provenance_type: machine-generated` and live only under `counterfactual/` paths.
- `sha256` seals subject, relation, value, conditions, source and location.

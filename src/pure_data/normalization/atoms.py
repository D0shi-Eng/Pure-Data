"""ANA-ECC addressable knowledge atoms.

The atom model follows the fields defined in the Pure-Data brief. The ANA-ECC research code itself
is not part of this repository, so this is an engineering data layer *compatible with* its concepts
(Blocks → Cells → Stem cells → Atoms), not an implementation of ANA-ECC.
"""
from __future__ import annotations

import hashlib
import json
import re
from dataclasses import asdict, dataclass, field

ATOM_ID = re.compile(r"^B\d{2}\.C\d{2}\.S\d{2}\.A\d{6}$")
STATUSES = {"quarantine", "active", "dormant", "rejected", "deleted"}
KNOWLEDGE_TYPES = {"fact", "definition", "relation", "constant", "rule", "procedure", "example", "counterfactual"}

# Block registry: one block per knowledge domain (stable numbering — append only).
BLOCKS = {"B01": "programming", "B02": "software-engineering", "B03": "clean-code", "B04": "architecture",
          "B05": "complex-systems", "B06": "ai-agents", "B07": "mcp", "B08": "tool-calling",
          "B09": "cybersecurity", "B10": "mathematics", "B11": "logic", "B12": "debugging",
          "B13": "ai-engineering", "B14": "infrastructure", "B15": "science", "B16": "general-knowledge"}


@dataclass
class Verification:
    source_verified: bool = False
    test_executed: bool = False
    test_passed: bool | None = None
    evidence: list[str] = field(default_factory=list)


@dataclass
class Atom:
    atom_id: str
    block: str
    cell: str
    stem_cell: str
    knowledge_type: str
    subject: str
    relation: str
    value: object
    source_id: str
    source_url: str
    source_revision: str | None
    source_license: str | None
    source_location: str | None
    provenance_type: str
    conditions: list = field(default_factory=list)
    dependencies: list[str] = field(default_factory=list)
    verification: Verification = field(default_factory=Verification)
    confidence: float | None = None
    version: int = 1
    sha256: str | None = None
    status: str = "quarantine"

    def seal(self) -> "Atom":
        payload = json.dumps([self.subject, self.relation, self.value, self.conditions, self.source_id,
                              self.source_revision, self.source_location], sort_keys=True, ensure_ascii=False)
        self.sha256 = hashlib.sha256(payload.encode()).hexdigest()
        return self

    def to_dict(self) -> dict:
        return asdict(self)


def validate_atom(d: dict) -> list[str]:
    errs = []
    if not ATOM_ID.match(d.get("atom_id", "")):
        errs.append("atom_id format")
    if d.get("block") not in BLOCKS.values():
        errs.append("unknown block")
    if d.get("knowledge_type") not in KNOWLEDGE_TYPES:
        errs.append("knowledge_type")
    if d.get("status") not in STATUSES:
        errs.append("status")
    for k in ("subject", "relation", "source_id", "source_url", "provenance_type"):
        if not d.get(k):
            errs.append(f"missing {k}")
    v = d.get("verification") or {}
    if d.get("status") == "active" and not (v.get("source_verified") and v.get("evidence")):
        errs.append("active atom without source verification evidence")
    if d.get("knowledge_type") == "counterfactual" and d.get("provenance_type") != "machine-generated":
        errs.append("counterfactual atoms must be marked machine-generated")
    if d.get("sha256") and len(d["sha256"]) != 64:
        errs.append("sha256")
    return errs


class AtomAllocator:
    """Deterministic, append-only atom addresses: B<block>.C<cell>.S<stem>.A<n>."""

    def __init__(self, block_code: str, cell: int):
        if block_code not in BLOCKS:
            raise ValueError(block_code)
        self.block_code, self.cell = block_code, cell
        self.counters: dict[int, int] = {}

    def next(self, stem: int) -> str:
        n = self.counters.get(stem, 0) + 1
        if n > 999_999:
            raise OverflowError("stem cell full")
        self.counters[stem] = n
        return f"{self.block_code}.C{self.cell:02d}.S{stem:02d}.A{n:06d}"

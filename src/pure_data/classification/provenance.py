"""Provenance classes (brief §8) and the mapping from source metadata to them."""
from __future__ import annotations

CLASSES = {
    "human-authored": "1. Original human-authored data",
    "real-project": "2. Extracted from real projects",
    "official-structured": "3. Official structured data",
    "machine-generated": "4. Synthetic / machine-generated",
    "mixed": "5. Mixed",
    "unknown": "6. Unknown provenance",
    "machine-verified": "7. Machine-verified",
    "unverified": "8. Unverified",
}


def provenance_dir(provenance_type: str | None) -> str:
    if provenance_type in ("human-authored", "official-structured", "real-project", "machine-verified"):
        return "provenance/human-authored"
    if provenance_type == "machine-generated":
        return "provenance/machine-generated"
    if provenance_type == "mixed":
        return "provenance/mixed"
    return "provenance/unknown"

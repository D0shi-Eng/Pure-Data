"""The gate tally printed in the report must be derived from the gate rows (no hand-typed counts)."""
from pure_data.reporting import final


def test_gate_tally_matches_rows():
    rows = [("G1", "a", "PASS", ""), ("G2", "b", "PARTIAL", ""), ("G3", "c", "PARTIAL", ""),
            ("G4", "d", "BLOCKED", "")]
    assert final.gate_tally(rows) == "PASS 1, PARTIAL 2, BLOCKED 1 (of 4)"


def test_report_tally_consistent_with_table():
    ev = final.evidence()
    text = final.final_report(ev)
    rows = [l for l in text.splitlines() if l.startswith("| GATE ")]
    statuses = [l.split("|")[3].strip().strip("*") for l in rows]
    assert len(rows) == 12
    tally_line = next(l for l in text.splitlines() if l.startswith("Gate tally"))
    for s in set(statuses):
        assert f"{s} {statuses.count(s)}" in tally_line
    assert "**COMPLETE**" not in text.split("\n")[2] or all(s == "PASS" for s in statuses)

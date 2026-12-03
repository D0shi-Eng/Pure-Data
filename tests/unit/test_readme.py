from pure_data.reporting import final

SECTIONS = 26


def test_readmes_have_all_sections_and_badges():
    ev = final.evidence()
    for text in (final.readme_en(ev), final.readme_ar(ev)):
        for i in range(1, SECTIONS + 1):
            assert f"## {i}. " in text, i
        assert 'href="README.md"' in text and 'href="README_AR.md"' in text
        assert "assets/banner.png" in text


def test_gates_cover_all_twelve():
    g = final.gates(final.evidence())
    assert [x[0] for x in g] == [f"GATE {i:02d}" for i in range(1, 13)]
    assert all(x[2] in {"PASS", "PARTIAL", "FAIL", "BLOCKED"} for x in g)

import json
from collections import Counter

from pure_data.config import REPO_ROOT
from pure_data.registry_data import all_sources

CATEGORIES = {
    "01_code_corpora", "02_software_engineering", "03_language_documentation", "04_clean_code_architecture",
    "05_agent_trajectories", "06_agent_frameworks", "07_mcp_tool_calling", "08_complex_systems",
    "09_cybersecurity", "10_mathematics_logic", "11_ai_ml_engineering", "12_science_knowledge",
    "13_evaluation_benchmarks",
}


def test_ids_unique_and_complete():
    srcs = all_sources()
    assert len(srcs) >= 180
    assert len({s.source_id for s in srcs}) == len(srcs)


def test_every_source_has_url_kind_and_destination():
    for s in all_sources():
        assert s.source_url.startswith(("http://", "https://")), s.source_id
        assert s.kind and s.destination and s.category


def test_categories_present():
    cats = Counter(s.category for s in all_sources())
    missing = {c for c in CATEGORIES if not any(k[:2] == c[:2] for k in cats)}
    assert not missing, missing


def test_data_sources_json_matches_registry():
    data = json.loads((REPO_ROOT / "DATA_SOURCES.json").read_text())
    ids = {d["source_id"] for d in (data["sources"] if isinstance(data, dict) else data)}
    assert ids == {s.source_id for s in all_sources()}


def test_evaluation_sources_live_under_evaluation():
    for s in all_sources():
        if s.role == "evaluation":
            assert s.destination.startswith("evaluation/"), s.source_id

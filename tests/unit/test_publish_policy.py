from pure_data.publishing.policy import MB, Candidate, plan


def test_routes_by_documented_limits():
    d = {x.rel: x for x in plan([
        Candidate("small", 10 * MB, True, True), Candidate("mid", 727 * MB, True, True),
        Candidate("huge", 2500 * MB, True, True), Candidate("nolic", 1 * MB, False, True)])}
    assert d["small"].route == "git" and d["mid"].route == "lfs"
    assert d["huge"].route == "tier2" and d["nolic"].route == "tier2"


def test_lfs_budget_is_hard():
    d = plan([Candidate(f"f{i}", 900 * MB, True, True) for i in range(5)], lfs_budget=2000 * MB)
    assert [x.route for x in d].count("lfs") == 2


def test_canonical_before_parquet():
    d = plan([Candidate("a.parquet", 100 * MB, True, False), Candidate("a.jsonl.gz", 150 * MB, True, True)],
             lfs_budget=200 * MB)
    assert {x.rel: x.route for x in d} == {"a.jsonl.gz": "lfs", "a.parquet": "tier2"}

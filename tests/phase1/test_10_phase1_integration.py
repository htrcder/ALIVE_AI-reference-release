from src.router import route
from src.phase1.alias import canonicalize, AliasResolver
from src.phase1.gating import compute_cs, decide
from src.phase1.depth import compute_depth

def test_phase1_integration_smoke():
    # 1) canonicalize + alias
    r = AliasResolver()
    r.add_alias("APPLE!!!", "apple")
    assert r.resolve("APPLE!!!") == "apple"

    # 2) router
    assert route("환율") == "FINANCE"

    # 3) gating (cs) -> decision
    cs = compute_cs("환율", idf_sum=10.0)
    d = decide(cs)
    assert d.max_loops in (0, 4, 8)

    # 4) depth
    depth = compute_depth(global_idf=10.0, alpha=1.0)
    assert 1 <= depth <= 6

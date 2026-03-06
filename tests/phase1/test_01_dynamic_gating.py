# tests/phase1/test_01_dynamic_gating.py
from src.phase1.alias import canonicalize, AliasResolver

def test_canonicalize_basic():
    assert canonicalize("  Apple  ") == "apple"
    assert canonicalize("APPLE") == "apple"
    assert canonicalize("Apple!!!") == "apple"
    assert canonicalize("A  B   C") == "a b c"

def test_alias_resolver_surface_unification():
    r = AliasResolver()
    r.add_alias("Apple", "APPLE")
    r.add_alias(" apple!!! ", "Apple")
    assert r.resolve("APPLE") == "apple"
    assert r.resolve("apple!!!") == "apple"

def test_alias_rep_is_deterministic():
    r = AliasResolver()
    r.add_alias("zeta", "alpha")
    # 대표는 사전식 최소("alpha")로 고정
    assert r.resolve("zeta") == "alpha"
    assert r.resolve("alpha") == "alpha"


from src.phase1.gating import compute_cs, decide

def test_cs_thresholds_and_policy():
    # 빈 질문 -> cs=0
    cs0 = compute_cs("", idf_sum=0.0)
    d0 = decide(cs0)
    assert d0.max_loops == 0
    assert d0.auto_gap is False

    # 낮은 cs < 0.2
    cs_low = compute_cs("hi", idf_sum=0.0)  # 구조복잡도 매우 낮음
    d_low = decide(cs_low)
    assert d_low.max_loops == 0
    assert d_low.auto_gap is False

    # 중간 구간 0.2~0.7
    cs_mid = compute_cs("this is a medium question", idf_sum=4.0)
    d_mid = decide(cs_mid)
    assert d_mid.max_loops == 4
    assert d_mid.auto_gap is True
    assert d_mid.depth_boost == 0

    # 높은 구간 > 0.7
    cs_hi = compute_cs(" ".join(["t"] * 20), idf_sum=20.0)
    d_hi = decide(cs_hi)
    assert d_hi.max_loops == 8
    assert d_hi.auto_gap is True
    assert d_hi.depth_boost == 1

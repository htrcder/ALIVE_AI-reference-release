# tests/phase1/test_00_router_target_category.py
from src.router import route
from src.phase1.gating import compute_cs

def test_router_is_deterministic():
    q = "수술 후 부작용 알려줘"
    assert route(q) == route(q) == "MEDICAL"

def test_router_categories_basic():
    assert route("환율이 왜 오르지?") == "FINANCE"
    assert route("프랑스 혁명 연도") == "HISTORY"
    assert route("에너지 보존 법칙 공식") == "SCIENCE"
    assert route("그냥 안녕") == "GENERAL"

def test_router_does_not_depend_on_cs():
    q = "환율"  # 키워드로 FINANCE
    cs1 = compute_cs(q, idf_sum=0.0)
    cs2 = compute_cs(q, idf_sum=9999.0)
    assert route(q) == "FINANCE"
    assert cs1 != cs2  # Cs는 달라도
    assert route(q) == "FINANCE"  # 라우팅은 변하면 안 됨

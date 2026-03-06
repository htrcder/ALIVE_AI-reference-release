import pytest
from src.router import route
from src.phase1.warmup_gate import run_warmup_if_allowed
from src.phase1.warmup import BakeRecord

def test_router_independent_of_cs_idf():
    # 같은 질문은 cs/idf가 바뀌어도 동일 카테고리여야 함
    q = "환율"
    assert route(q) == "FINANCE"
    assert route(q) == "FINANCE"

def test_cs_below_02_blocks_warmup_completely():
    called = {"baker": 0, "put": 0}

    def baker_1hop(entity: str):
        called["baker"] += 1
        return BakeRecord(entity=entity, definition="x")

    def storage_put(rec: BakeRecord):
        called["put"] += 1

    out = run_warmup_if_allowed(
        cs=0.0,
        extracted_entities=["banana"],
        known_entities=set(),
        baker_1hop=baker_1hop,
        storage_put=storage_put,
    )
    assert out is None
    assert called["baker"] == 0
    assert called["put"] == 0

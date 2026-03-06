from src.phase1.warmup import detect_black_holes

def test_blackhole_detection_and_bake_request():
    extracted = ["apple", "banana", "cat"]
    known = {"apple"}

    result = detect_black_holes(extracted, known)

    assert result.unknown_entities == ["banana", "cat"]
    assert result.bake_requests == [
        "DEFINE::banana",
        "DEFINE::cat",
    ]


from src.phase1.warmup import warmup_loop, BakeRecord

def test_warmup_loop_puts_baked_records_into_storage():
    extracted = ["apple", "banana", "cat"]
    known = {"apple"}

    storage = {}

    def baker_1hop(entity: str):
        # banana만 성공, cat은 실패(None)
        if entity == "banana":
            return BakeRecord(entity="banana", definition="a yellow fruit")
        return None

    def storage_put(rec: BakeRecord):
        storage[rec.entity] = rec.definition

    res = warmup_loop(
        extracted_entities=extracted,
        known_entities=known,
        baker_1hop=baker_1hop,
        storage_put=storage_put,
    )

    # 탐지 결과는 유지
    assert res.unknown_entities == ["banana", "cat"]
    # storage에는 성공한 것만 들어가야 함
    assert storage == {"banana": "a yellow fruit"}
    # known_entities도 갱신(성공한 것만)
    assert "banana" in known
    assert "cat" not in known


from src.phase1.warmup_gate import run_warmup_if_allowed

def test_warmup_blocked_when_cs_below_02():
    extracted = ["banana"]
    known = set()
    storage = {}

    called = {"baker": 0, "put": 0}

    def baker_1hop(entity: str):
        called["baker"] += 1
        return BakeRecord(entity=entity, definition="x")

    def storage_put(rec: BakeRecord):
        called["put"] += 1
        storage[rec.entity] = rec.definition

    out = run_warmup_if_allowed(
        cs=0.0,
        extracted_entities=extracted,
        known_entities=known,
        baker_1hop=baker_1hop,
        storage_put=storage_put,
    )

    assert out is None
    assert called["baker"] == 0
    assert called["put"] == 0
    assert storage == {}

from src.goal2.claim_id import ClaimIdInputs, make_claim_id


def test_claim_id_deterministic_same_input_same_output():
    inp = ClaimIdInputs(
        raw_bytes_hash="a" * 64,
        segment_hash="b" * 64,
        parser="parser@1",
        source_id="example.com",
        claim_text="Hello,   WORLD!!",
    )
    a = make_claim_id(inp)
    b = make_claim_id(inp)
    assert a == b
    assert len(a) == 64

from __future__ import annotations

from src.runtime.v41_truth import TruthChannel
from src.runtime.v41_renderer import render_with_cithash


def test_gate_a_no_cit_tag_forces_unknown() -> None:
    truth = TruthChannel(verdict="OK", reason="OK", cited_claim_ids=["c01"], confidence=1.0)
    r = render_with_cithash(truth=truth, expr_text="hello world")
    assert r.truth.verdict == "UNKNOWN"
    assert r.truth.reason == "NO_CIT_TAG"


def test_gate_a_fact_line_without_cit_forces_unknown() -> None:
    truth = TruthChannel(verdict="OK", reason="OK", cited_claim_ids=["c01"], confidence=1.0)
    expr = "FACT: something happened\nline2 [[CIT:c01]]"
    r = render_with_cithash(truth=truth, expr_text=expr)
    assert r.truth.verdict == "UNKNOWN"
    assert r.truth.reason == "ASSERT_WITHOUT_CIT"


def test_gate_a_ok_when_fact_line_has_cit() -> None:
    truth = TruthChannel(verdict="OK", reason="OK", cited_claim_ids=["c01"], confidence=1.0)
    expr = "FACT: something happened [[CIT:c01]]"
    r = render_with_cithash(truth=truth, expr_text=expr)
    assert r.truth.verdict == "OK"
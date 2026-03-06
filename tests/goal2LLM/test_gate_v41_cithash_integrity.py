from __future__ import annotations

import pytest

from src.runtime.llm_client import AbortError
from src.runtime.v41_truth import TruthChannel
from src.runtime.v41_renderer import render_with_cithash, verify_cithash


def test_gate_b_cithash_ok_then_tamper_abort() -> None:
    truth = TruthChannel(verdict="OK", reason="OK", cited_claim_ids=["c01"], confidence=1.0)
    r = render_with_cithash(truth=truth, expr_text="FACT: hi [[CIT:c01]]")

    # 정상 PASS
    verify_cithash(truth=r.truth, rendered_text=r.rendered_text)

    # 변조 ABORT
    tampered = r.rendered_text.replace("cithash=", "cithash=")[:-1] + ("0" if r.rendered_text[-1] != "0" else "1")
    with pytest.raises(AbortError):
        verify_cithash(truth=r.truth, rendered_text=tampered)
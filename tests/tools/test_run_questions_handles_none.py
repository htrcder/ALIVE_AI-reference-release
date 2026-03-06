from __future__ import annotations

from tools.run_questions_file import _reasoner_str_to_output


def test_run_questions_file_handles_none() -> None:
    r = _reasoner_str_to_output(None)
    assert r.status == "UNKNOWN"

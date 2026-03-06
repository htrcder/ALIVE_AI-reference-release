from __future__ import annotations

from src.phase2.split_rules import SplitRulesLog


def test_split_rules_log_is_append_only(tmp_path, monkeypatch):
    """
    split_rules.log는 append-only.
    기존 내용이 있는 상태에서 새로운 split을 기록하면,
    파일 길이가 줄거나(덮어쓰기) 중간 내용이 바뀌면 FAIL.
    """
    work = tmp_path
    monkeypatch.chdir(work)

    p = work / "split_rules.log"
    p.write_text("", encoding="utf-8")

    log = SplitRulesLog(p)

    log.append_split(1, 2, 3)
    a = p.read_bytes()

    log.append_split(4, 5, 6)
    b = p.read_bytes()

    assert len(b) > len(a)
    assert b[: len(a)] == a

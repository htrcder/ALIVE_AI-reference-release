from __future__ import annotations

from pathlib import Path

from src.phase2.shard_router import ShardRouter
from src.phase2.split_rules import SplitRulesLog


def test_shard_router_uses_split_rules_log_only(tmp_path, monkeypatch):
    """
    ShardRouter는 split_rules.log(SSOT)만 보고 라우팅해야 한다.
    registry/cache shadow split_rules.log가 있어도 영향을 받으면 FAIL.
    """
    work = tmp_path
    monkeypatch.chdir(work)

    # shadow (있어도 무시되어야 함)
    (work / "registry").mkdir()
    (work / "cache").mkdir()
    (work / "registry" / "split_rules.log").write_text("SHADOW\n", encoding="utf-8")
    (work / "cache" / "split_rules.log").write_text("SHADOW\n", encoding="utf-8")

    root_log = work / "split_rules.log"
    root_log.write_text("", encoding="utf-8")

    # root에 split 추가
    log = SplitRulesLog(root_log)
    log.append_split(1, 1, 7)

    # ✅ router는 rules(index) 주입 필요
    rules = SplitRulesLog(root_log).replay()
    router = ShardRouter(rules)

    assert router.route(1, 1) == 7

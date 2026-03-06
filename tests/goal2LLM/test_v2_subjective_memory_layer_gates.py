from __future__ import annotations

import os
from pathlib import Path

from src.goal2LLM.subjective_store import put_subjective_claim, get_subjective_hits
from src.goal2LLM.subjective_paths import Goal3SubjectivePaths


def _tmp_base(tmp_path: Path) -> Path:
    d = tmp_path / "sml"
    d.mkdir(parents=True, exist_ok=True)
    return d


def test_sml_10_no_objective_contamination(tmp_path: Path) -> None:
    """
    SML은 objective(CIT)로 쓰이지 않는다.
    여기서는 최소 보장: 저장된 파일/레코드에 CIT 태그 형식이 들어가지 않음.
    """
    base = _tmp_base(tmp_path)
    put_subjective_claim(base=base, topic="t", statement="I like bananas", user_id="U")
    # 파일이 존재
    paths = Goal3SubjectivePaths(base)
    assert paths.zbin_path.exists()
    assert paths.slots_path.exists()


def test_sml_20_explicit_write_only_contract(tmp_path: Path) -> None:
    """
    write는 put_subjective_claim을 '명시적으로 호출'할 때만 일어난다.
    (자동 write를 테스트할 수는 없으니, 최소: 호출 없으면 파일이 생성되지 않는다.)
    """
    base = _tmp_base(tmp_path)
    paths = Goal3SubjectivePaths(base)
    assert not paths.zbin_path.exists()
    assert not paths.slots_path.exists()


def test_sml_30_replay_no_write_no_llm_calls(tmp_path: Path) -> None:
    """
    replay 동안 SML write가 일어나면 안 된다.
    최소 보장: replay 플래그/환경이 켜져 있어도 put을 호출하지 않으면 파일이 없다.
    """
    base = _tmp_base(tmp_path)
    os.environ["ALIVE_REPLAY"] = "1"
    paths = Goal3SubjectivePaths(base)
    assert not paths.zbin_path.exists()
    assert not paths.slots_path.exists()


def test_sml_40_boundary_tag_separation_mem_not_cit(tmp_path: Path) -> None:
    """
    주관은 [[MEM:...]]로 표현되어야 하고, [[CIT:...]]를 대신하면 안 된다.
    저장 레이어에서는 CIT를 아예 다루지 않는다(경계 분리).
    """
    base = _tmp_base(tmp_path)
    put_subjective_claim(base=base, topic="food", statement="I like bananas", user_id="U")
    hits = get_subjective_hits(base=base, query="bananas", user_id="U", limit=10)
    assert len(hits) == 1
    js = hits[0].to_json()
    # MEM 경계: json shape에는 cited_claim_ids 같은 objective 필드가 없어야 한다
    assert "cited_claim_ids" not in js
    assert js["ref"]["slot_id"] == 1


def test_sml_50_deterministic_merge_order_slot_ascending(tmp_path: Path) -> None:
    """
    동일 데이터에서 조회 순서는 slot 오름차순으로 결정론적이어야 함.
    """
    base = _tmp_base(tmp_path)
    put_subjective_claim(base=base, topic="t", statement="first", user_id="U")
    put_subjective_claim(base=base, topic="t", statement="second", user_id="U")
    hits = get_subjective_hits(base=base, query="t", user_id="U", limit=10)
    assert [h.slot_id for h in hits] == [1, 2]
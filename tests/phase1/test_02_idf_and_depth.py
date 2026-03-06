# tests/phase1/test_02_idf_and_depth.py
import math
from pathlib import Path

from src.phase1.stats import StatsLog


def test_statslog_commit_and_replay(tmp_path: Path):
    p = tmp_path / "stats.log"
    log = StatsLog(p)

    # 문서 1 커밋: a,b (unique)
    log.append_doc_commit(["a", "b"])
    # 문서 2 커밋: b,c
    log.append_doc_commit(["b", "c"])

    s = log.replay()
    assert s.total_docs == 2
    assert s.df["a"] == 1
    assert s.df["b"] == 2
    assert s.df["c"] == 1

    # Mass(word)=ln(TotalDocs/(1+DF))
    # TotalDocs=2
    assert math.isclose(s.mass("a"), math.log(2 / (1 + 1)), rel_tol=0, abs_tol=1e-12)  # ln(1)=0
    assert math.isclose(s.mass("b"), math.log(2 / (1 + 2)), rel_tol=0, abs_tol=1e-12)  # ln(2/3)
    assert math.isclose(s.mass("c"), math.log(2 / (1 + 1)), rel_tol=0, abs_tol=1e-12)

    # 조회(mass/global_idf)는 stats를 바꾸면 안 됨
    td_before = s.total_docs
    df_before = dict(s.df)
    _ = s.mass("b")
    _ = s.global_idf(["a", "b", "c"])
    assert s.total_docs == td_before
    assert s.df == df_before


def test_empty_stats_mass_is_zero(tmp_path: Path):
    log = StatsLog(tmp_path / "stats.log")
    s = log.replay()
    assert s.total_docs == 0
    assert s.mass("anything") == 0.0


from src.phase1.depth import compute_depth

def test_dynamic_depth_clamped_and_deterministic():
    # 0 이하 -> 1
    assert compute_depth(0.0, 1.0) == 1
    assert compute_depth(-1.0, 1.0) == 1

    # gidf=1 => log(1)=0 => int(0)=0 => clamp to 1
    assert compute_depth(1.0, 1.0) == 1

    # 큰 값은 6으로 클램프
    assert compute_depth(10**50, 1.0) == 6

    # 결정론: 같은 입력이면 항상 동일
    for _ in range(50):
        assert compute_depth(100.0, 1.0) == compute_depth(100.0, 1.0)

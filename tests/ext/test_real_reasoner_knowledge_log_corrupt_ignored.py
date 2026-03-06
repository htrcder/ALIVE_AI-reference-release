from pathlib import Path
from src.phase8.real_reasoner import RealReasonerConfig, answer_with_phase4

def test_corrupt_knowledge_log_is_ignored_and_does_not_crash(tmp_path: Path):
    split_rules = Path("split_rules.log")

    # "부분 tail" 흉내: 랜덤 바이트 + 잘린 데이터
    klog = tmp_path / "knowledge.log"
    klog.write_bytes(b"\x00\x01\x02PARTIAL_TAIL")

    q = "(1,1) ... (1,1)"

    # 죽지 않아야 하고, 결과는 deterministic 해야 함
    out1 = answer_with_phase4(q, cfg=RealReasonerConfig(split_rules_log=split_rules, knowledge_log=klog))
    out2 = answer_with_phase4(q, cfg=RealReasonerConfig(split_rules_log=split_rules, knowledge_log=klog))

    assert out1 == out2

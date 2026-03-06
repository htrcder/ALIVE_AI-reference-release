from pathlib import Path
from src.phase8.real_reasoner import RealReasonerConfig, answer_with_phase4

def test_real_reasoner_output_same_with_or_without_knowledge_log(tmp_path: Path):
    # split_rules.log는 기존 테스트/레포 파일을 그대로 가정
    # (프로젝트 루트의 split_rules.log를 쓰는 경로로 맞춤)
    split_rules = Path("split_rules.log")

    # knowledge.log 더미(내용이 뭐든, 출력에 영향 없어야 함)
    klog = tmp_path / "knowledge.log"
    klog.write_bytes(b"garbage-or-anything")

    q = "(1,1) to (1,1)"  # 좌표 2개 포함

    out_no = answer_with_phase4(q, cfg=RealReasonerConfig(split_rules_log=split_rules, knowledge_log=None))
    out_yes = answer_with_phase4(q, cfg=RealReasonerConfig(split_rules_log=split_rules, knowledge_log=klog))

    assert out_no == out_yes

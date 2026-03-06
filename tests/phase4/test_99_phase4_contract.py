from src.phase4.reasoner import Reasoner, ConflictError


def test_phase4_contract_exports():
    # Phase4 contract: Reasoner + ConflictError는 외부에서 import 가능해야 함
    assert Reasoner is not None
    assert ConflictError is not None

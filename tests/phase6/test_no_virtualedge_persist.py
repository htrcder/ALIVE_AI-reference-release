from pathlib import Path

FORBIDDEN_TOKENS = [
    "VirtualEdge",
    "virtual_edge",
    "VIRTUAL_EDGE",
]

# 저장 계층만 검사 (Reasoner 등 in-memory 계층 제외)
PERSIST_LOCATIONS = [
    Path("src/storage"),
    Path("src/quarantine"),
    Path("src/export"),
]

def test_no_virtualedge_persist_token_in_storage_paths():
    """
    VirtualEdge는 in-memory 전용.
    저장 계층 코드 경로에 VirtualEdge 관련 토큰이 있으면 FAIL.
    """
    for base in PERSIST_LOCATIONS:
        if not base.exists():
            continue

        for py in base.rglob("*.py"):
            p = str(py).replace("\\", "/")

            # intersection 관련 파일은 in-memory 전용이라 예외 허용
            if "intersection" in p:
                continue

            text = py.read_text(encoding="utf-8", errors="ignore")
            for tok in FORBIDDEN_TOKENS:
                assert tok not in text, f"VirtualEdge token found in persist path: {tok} in {py}"

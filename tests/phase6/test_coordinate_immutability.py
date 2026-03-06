import re
from pathlib import Path

# "==" "<=" ">=" "!=" 는 제외하고, 진짜 대입만 잡는다.
ASSIGN_XY_RE = re.compile(
    r"""
    \b\w+\.(x|y)\s*=\s*(?![=])   # obj.x = / obj.y = 만 잡고, == 는 제외
    """,
    re.VERBOSE,
)


def test_logical_coordinate_immutability_no_xy_assignment():
    """
    Logical Coordinate(x,y)는 생성 이후 변경 금지.
    코드에서 obj.x = / obj.y = 대입이 존재하면 FAIL.
    (비교 연산 obj.x == 는 허용)
    """
    src = Path("src")
    assert src.exists(), "src directory missing"

    for py in src.rglob("*.py"):
        text = py.read_text(encoding="utf-8")
        m = ASSIGN_XY_RE.search(text)
        assert not m, f"Coordinate assignment detected in {py}: {m.group(0).strip()}"

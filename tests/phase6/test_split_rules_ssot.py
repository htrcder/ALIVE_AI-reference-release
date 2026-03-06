from pathlib import Path

def test_split_rules_is_ssot_only():
    """
    split_rules.log는 SSOT여야 한다.
    registry / cache에 동일 정보가 존재하면 FAIL.
    """
    root = Path(".")
    split = root / "split_rules.log"
    registry = root / "registry"
    cache = root / "cache"

    # split_rules.log 존재해야 함
    assert split.exists(), "SSOT missing: split_rules.log (required)"

    # registry / cache 내부에 split_rules 관련 파일 존재하면 안 됨
    if registry.exists():
        for p in registry.rglob("*split*"):
            assert False, f"registry contains split shadow: {p}"

    if cache.exists():
        for p in cache.rglob("*split*"):
            assert False, f"cache contains split shadow: {p}"

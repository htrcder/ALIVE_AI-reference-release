import json, os, pathlib, pytest

ROOT = pathlib.Path(__file__).resolve().parent.parent

def load_bindings():
    p = ROOT / "bindings" / "goal2_product_bindings_v1.json"
    return json.loads(p.read_text(encoding="utf-8"))

def assert_no_reference_required(obj, path=""):
    if isinstance(obj, str):
        assert obj != "[REFERENCE_REQUIRED]", f"Unbound REFERENCE_REQUIRED at {path}"
    elif isinstance(obj, list):
        for i,v in enumerate(obj):
            assert_no_reference_required(v, f"{path}[{i}]")
    elif isinstance(obj, dict):
        for k,v in obj.items():
            assert_no_reference_required(v, f"{path}.{k}" if path else k)

@pytest.fixture(scope="session")
def bindings():
    b = load_bindings()
    # enforce that REQUIRED block is fully bound
    assert "REQUIRED" in b
    assert_no_reference_required(b["REQUIRED"], "REQUIRED")
    return b

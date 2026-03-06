import json, pathlib, pytest

ROOT = pathlib.Path(__file__).resolve().parent.parent

def load_expected(rel):
    return json.loads((ROOT/"fixtures"/rel/"expected.json").read_text(encoding="utf-8"))

@pytest.mark.parametrize("rel", ["C_SENT","W_DOM","C_CLAIMIZE"])
def test_expected_files_bound(bindings, rel):
    exp = load_expected(rel)
    # bindings fixture already ensured no [REFERENCE_REQUIRED] in REQUIRED,
    # but expected vectors must also be bound by the user.
    def walk(x, path=""):
        if isinstance(x,str):
            assert x != "[REFERENCE_REQUIRED]", f"Unbound expected vector at {rel}:{path}"
        elif isinstance(x,list):
            for i,v in enumerate(x): walk(v, f"{path}[{i}]")
        elif isinstance(x,dict):
            for k,v in x.items(): walk(v, f"{path}.{k}" if path else k)
    walk(exp)

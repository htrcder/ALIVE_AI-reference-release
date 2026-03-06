from src.goal2.from_exportv5 import claims_from_exportv5


def test_claims_from_exportv5_deterministic():
    exportv5 = {
        "version": "ExportV5",
        "nodes": [
            {"id": "n1", "text": "hello"},
            {"id": "n2", "text": "world"},
        ],
        "edges": [],
    }

    a = claims_from_exportv5(exportv5)
    b = claims_from_exportv5(exportv5)

    assert a == b
    assert [c["id"] for c in a] == ["n1", "n2"]

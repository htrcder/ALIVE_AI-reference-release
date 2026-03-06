# tests/ext/test_extract_determinism.py

from src.extract import extract


def test_same_input_same_output():
    a = extract("hello world")
    b = extract("hello world")
    assert a == b


def test_no_raw_text_stored():
    out = extract("secret text")
    assert "secret text" not in str(out)


def test_exportv5_keys():
    out = extract("abc")
    assert set(out.keys()) == {"meta", "nodes", "edges"}

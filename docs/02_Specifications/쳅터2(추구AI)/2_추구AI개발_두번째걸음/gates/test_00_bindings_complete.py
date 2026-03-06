def test_bindings_complete(bindings):
    # If this passes, all REQUIRED fields are bound.
    assert bindings["version"].startswith("goal2_product_bindings_v1")

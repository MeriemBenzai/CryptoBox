import pytest
from cryptobox.core.registry import default_registry


def test_default_registry():
    reg = default_registry()
    assert [c.slug for c in reg.all()] == ["caesar", "substitution", "transposition", "vigenere"]
    with pytest.raises(ValueError):
        reg.register(reg.get("caesar"))

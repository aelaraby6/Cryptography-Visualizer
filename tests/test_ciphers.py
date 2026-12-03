import pytest

from core.registry import CIPHERS

BY_NAME = {c.name: c for c in CIPHERS}

# (cipher name, text, key, expected encrypt result, expected decrypt of that result)
VECTORS = [
    ("Caesar", "ATTACKATDAWN", "3", "DWWDFNDWGDZQ", "ATTACKATDAWN"),
    # each member adds the vectors of their own ciphers here
]


@pytest.mark.parametrize("name,text,key,encrypted,decrypted", VECTORS)
def test_encrypt(name, text, key, encrypted, decrypted):
    result, steps = BY_NAME[name].encrypt(text, key)
    assert result == encrypted
    assert len(steps) > 0


@pytest.mark.parametrize("name,text,key,encrypted,decrypted", VECTORS)
def test_decrypt(name, text, key, encrypted, decrypted):
    result, steps = BY_NAME[name].decrypt(encrypted, key)
    assert result == decrypted
    assert len(steps) > 0

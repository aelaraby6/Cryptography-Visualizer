import pytest

from core.registry import CIPHERS

BY_NAME = {c.name: c for c in CIPHERS}

# (cipher name, text, key, expected encrypt result, expected decrypt of that result)
VECTORS = [
    ("Caesar", "ATTACKATDAWN", "3", "DWWDFNDWGDZQ", "ATTACKATDAWN"),
    ("Affine", "AFFINECIPHER", "5,8", "IHHWVCSWFRCP", "AFFINECIPHER"),
    (
        "Monoalphabetic",
        "HELLO",
        "QWERTYUIOPASDFGHJKLZXCVBNM",
        "ITSSG",
        "HELLO",
    ),
    (
        "Vigenere",
        "WEAREDISCOVEREDSAVEYOURSELF",
        "DECEPTIVE",
        "ZICVTWQNGRZGVTWAVZHCQYGLMGJ",
        "WEAREDISCOVEREDSAVEYOURSELF",
    ),
    (
        "Playfair",
        "INSTRUMENTS",
        "MONARCHY",
        "GATLMZCLRQXA",
        "INSTRUMENTSX",
    ),
    (
        "Hill",
        "PAYMOREMONEY",
        "RRFVSVCCT",
        "LNSHDLEWMTRW",
        "PAYMOREMONEY",
    ),
    (
        "Rail Fence",
        "WEAREDISCOVEREDFLEEATONCE",
        "3",
        "WECRLTEERDSOEEFEAOCAIVDEN",
        "WEAREDISCOVEREDFLEEATONCE",
    ),
    (
        "Row Transposition",
        "ATTACKPOSTPONEDUNTILTWOAMXYZ",
        "4312567",
        "TTNAAPTMTSUOAODWCOIXKNLYPETZ",
        "ATTACKPOSTPONEDUNTILTWOAMXYZ",
    ),
]

BAD_KEYS = [
    ("Caesar", "30"),
    ("Affine", "2,5"),
    ("Monoalphabetic", "ABC"),
    ("Vigenere", ""),
    ("Playfair", ""),
    ("Hill", "ABC"),
    ("Hill", "AAAA"),
    ("Rail Fence", "1"),
    ("Row Transposition", "1123"),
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


@pytest.mark.parametrize("name,key", BAD_KEYS)
def test_bad_key(name, key):
    with pytest.raises(ValueError):
        BY_NAME[name].encrypt("HELLO", key)


def test_hill_2x2_roundtrip():
    cipher = BY_NAME["Hill"]
    encrypted, _ = cipher.encrypt("CRYPTO", "HILL")
    decrypted, _ = cipher.decrypt(encrypted, "HILL")
    assert decrypted == "CRYPTO"

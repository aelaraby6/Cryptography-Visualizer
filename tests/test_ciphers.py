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
    ("Vernam", "HELLO", "XMCKL", "10080F0703", "HELLO"),
    ("DES", "0123456789ABCDEF", "133457799BBCDFF1", "85E813540F0AB405", "0123456789ABCDEF"),
    (
        "AES",
        "00112233445566778899AABBCCDDEEFF",
        "000102030405060708090A0B0C0D0E0F",
        "69C4E0D86A7B0430D8CDB78070B4C55A",
        "00112233445566778899AABBCCDDEEFF",
    ),
    ("RSA", "A", "61,53,17", "2790", "A"),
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
    ("Vernam", "ABC"),
    ("DES", "1234"),
    ("AES", "00010203"),
    ("RSA", "10,53,17"),
    ("RSA", "3,5,3"),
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


def test_password_hashing():
    cipher = BY_NAME["Password Hashing"]
    result, steps = cipher.encrypt("password", "test-salt")
    assert (
        "5e884898da28047151d0e56f8dc6292773603d0d6aabbdd62a11ef721d1542d8"
        in result
    )
    assert "Salt used: test-salt" in result
    assert len(steps) > 0
    assert cipher.can_decrypt is False
    assert cipher.encrypt_label == "Hash"

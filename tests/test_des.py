import pytest

from core.ciphers.des import (
    DES,
    bits_to_hex,
    f_function,
    hex_to_bits,
    left_shift,
    make_subkeys,
    permute,
    sbox_substitution,
    xor,
)
from core.ciphers.des_tables import E, FP, IP, P, PC1, PC2, S_BOXES, SHIFTS


def test_tables_integrity():
    assert len(IP) == 64
    assert len(FP) == 64
    assert sorted(IP) == list(range(1, 65))
    assert sorted(FP) == list(range(1, 65))
    bits = "".join(str(i % 2) for i in range(64))
    assert permute(permute(bits, IP), FP) == bits

    assert len(E) == 48
    assert len(P) == 32
    assert sorted(P) == list(range(1, 33))
    assert len(PC1) == 56
    assert len(PC2) == 48
    assert len(SHIFTS) == 16
    assert sum(SHIFTS) == 28

    for box in S_BOXES:
        assert len(box) == 4
        for row in box:
            assert len(row) == 16
            assert sorted(row) == list(range(16))


def test_bit_helpers():
    bits = hex_to_bits("0123", 16)
    assert bits == "0000000100100011"
    assert bits_to_hex(bits) == "0123"
    assert bits_to_hex("10101111") == "AF"
    assert left_shift("10110", 2) == "11010"
    assert xor("1010", "1100") == "0110"
    assert permute("1010", [4, 3, 2, 1]) == "0101"


def test_des_worked_example_intermediates_and_roundtrip():
    cipher = DES()
    key = "133457799BBCDFF1"
    plaintext = "0123456789ABCDEF"
    expected_ciphertext = "85E813540F0AB405"

    subkeys = make_subkeys(hex_to_bits(key, 64))
    assert len(subkeys) == 16
    assert bits_to_hex(subkeys[0]) == "1B02EFFC7072"

    ciphertext, enc_steps = cipher.encrypt(plaintext.lower(), key.lower())
    assert ciphertext == expected_ciphertext

    # Verify step structure and intermediate values from the worked example
    assert len(enc_steps) == 21
    assert enc_steps[0].title == "Input and key"
    assert enc_steps[1].title == "Key schedule"
    assert enc_steps[1].table[0] == ["Round", "Subkey (hex)"]
    assert len(enc_steps[1].table) == 17

    ip_table = dict(enc_steps[2].table[1:])
    assert ip_table["L0"] == "CC00CCFF"
    assert ip_table["R0"] == "F0AAF0AA"

    round1_table = dict(enc_steps[3].table[1:])
    assert round1_table["K1"] == "1B02EFFC7072"
    assert round1_table["L1"] == "F0AAF0AA"
    assert round1_table["R1"] == "EF4A6544"

    # Verify f_function and sbox_substitution directly on round 1
    r0_bits = hex_to_bits("F0AAF0AA", 32)
    assert bits_to_hex(f_function(r0_bits, subkeys[0])) == "234AA9BB"
    e_xor_k1 = xor(permute(r0_bits, E), subkeys[0])
    assert len(sbox_substitution(e_xor_k1)) == 32

    decrypted, dec_steps = cipher.decrypt(ciphertext.lower(), key)
    assert decrypted == plaintext
    assert len(dec_steps) == 21
    assert dict(dec_steps[3].table[1:])["K16"] == bits_to_hex(subkeys[15])
    assert dict(dec_steps[18].table[1:])["K1"] == bits_to_hex(subkeys[0])


@pytest.mark.parametrize("bad_text", ["", "0123", "0123456789ABCDEF0", "0123456789ABCDEG"])
def test_des_invalid_text(bad_text):
    cipher = DES()
    with pytest.raises(ValueError, match="Text must be 16 hex characters"):
        cipher.encrypt(bad_text, "133457799BBCDFF1")
    with pytest.raises(ValueError, match="Text must be 16 hex characters"):
        cipher.decrypt(bad_text, "133457799BBCDFF1")


@pytest.mark.parametrize("bad_key", ["", "1234", "133457799BBCDFF10", "133457799BBCDFFZ"])
def test_des_invalid_key(bad_key):
    cipher = DES()
    with pytest.raises(ValueError, match="Key must be 16 hex characters"):
        cipher.encrypt("0123456789ABCDEF", bad_key)
    with pytest.raises(ValueError, match="Key must be 16 hex characters"):
        cipher.decrypt("85E813540F0AB405", bad_key)

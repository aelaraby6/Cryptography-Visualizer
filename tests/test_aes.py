import pytest

from core.ciphers.aes import (
    AES,
    bytes_to_state,
    expand_key,
    gf_mul,
    hex_to_bytes,
    mix_columns,
    shift_rows,
    state_to_hex,
    sub_bytes,
)
from core.ciphers.aes_tables import INV_SBOX, RCON, SBOX


def test_aes_tables_integrity():
    assert len(SBOX) == 256
    assert len(INV_SBOX) == 256
    assert sorted(SBOX) == list(range(256))
    assert sorted(INV_SBOX) == list(range(256))
    for i in range(256):
        assert INV_SBOX[SBOX[i]] == i
    assert len(RCON) == 11


def test_gf_mul_and_round_inverses():
    assert gf_mul(0x57, 0x83) == 0xC1
    assert gf_mul(0x57, 0x13) == 0xFE

    state = bytes_to_state(hex_to_bytes("3243F6A8885A308D313198A2E0370734"))
    assert sub_bytes(sub_bytes(state), inverse=True) == state
    assert shift_rows(shift_rows(state), inverse=True) == state
    assert mix_columns(mix_columns(state), inverse=True) == state


def test_aes_fips197_appendix_b_and_intermediates():
    cipher = AES()
    key = "2B7E151628AED2A6ABF7158809CF4F3C"
    plaintext = "3243F6A8885A308D313198A2E0370734"
    expected_ciphertext = "3925841D02DC09FBDC118597196A0B32"

    round_keys = expand_key(hex_to_bytes(key))
    assert len(round_keys) == 11
    assert state_to_hex(round_keys[0]) == key
    assert state_to_hex(round_keys[1]) == "A0FAFE1788542CB123A339392A6C7605"
    assert state_to_hex(round_keys[10]) == "D014F9A8C9EE2589E13F0CC8B6630CA6"

    ciphertext, enc_steps = cipher.encrypt(plaintext.lower(), key.lower())
    assert ciphertext == expected_ciphertext
    assert len(enc_steps) == 43
    assert enc_steps[1].title == "Key expansion"
    assert len(enc_steps[1].table) == 12

    # Verify Round 0 and Round 1 intermediate state hex values from FIPS-197 Appendix B
    assert "193DE3BEA0F4E22B9AC68D2AE9F84808" in enc_steps[2].description
    assert "D42711AEE0BF98F1B8B45DE51E415230" in enc_steps[3].description
    assert "D4BF5D30E0B452AEB84111F11E2798E5" in enc_steps[4].description
    assert "046681E5E0CB199A48F8D37A2806264C" in enc_steps[5].description
    assert "A49C7FF2689F352B6B5BEA43026A5049" in enc_steps[6].description

    decrypted, dec_steps = cipher.decrypt(ciphertext.lower(), key)
    assert decrypted == plaintext
    assert len(dec_steps) == 43


def test_aes_fips197_appendix_c1():
    cipher = AES()
    key = "000102030405060708090A0B0C0D0E0F"
    plaintext = "00112233445566778899AABBCCDDEEFF"
    expected_ciphertext = "69C4E0D86A7B0430D8CDB78070B4C55A"

    ciphertext, _ = cipher.encrypt(plaintext, key)
    assert ciphertext == expected_ciphertext
    decrypted, _ = cipher.decrypt(ciphertext, key)
    assert decrypted == plaintext


@pytest.mark.parametrize(
    "bad_text",
    ["", "001122", "00112233445566778899AABBCCDDEEFF00", "00112233445566778899AABBCCDDEEFG"],
)
def test_aes_invalid_text(bad_text):
    cipher = AES()
    valid_key = "000102030405060708090A0B0C0D0E0F"
    with pytest.raises(ValueError, match="Text must be 32 hex characters"):
        cipher.encrypt(bad_text, valid_key)
    with pytest.raises(ValueError, match="Text must be 32 hex characters"):
        cipher.decrypt(bad_text, valid_key)


@pytest.mark.parametrize(
    "bad_key",
    ["", "000102", "000102030405060708090A0B0C0D0E0F00", "000102030405060708090A0B0C0D0EOZ"],
)
def test_aes_invalid_key(bad_key):
    cipher = AES()
    valid_block = "00112233445566778899AABBCCDDEEFF"
    with pytest.raises(ValueError, match="Key must be 32 hex characters"):
        cipher.encrypt(valid_block, bad_key)
    with pytest.raises(ValueError, match="Key must be 32 hex characters"):
        cipher.decrypt(valid_block, bad_key)

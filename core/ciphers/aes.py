from core.base_cipher import BaseCipher
from core.ciphers.aes_tables import INV_MIX_MATRIX, INV_SBOX, MIX_MATRIX, RCON, SBOX
from core.step import Step

HEX_DIGITS = set("0123456789abcdefABCDEF")


def hex_to_bytes(hex_text):
    """Convert a hexadecimal string into a list of byte integers."""
    return [int(hex_text[i:i + 2], 16) for i in range(0, len(hex_text), 2)]


def bytes_to_hex(byte_list):
    """Convert a list of byte integers into an uppercase hexadecimal string."""
    return "".join(f"{byte:02X}" for byte in byte_list)


def bytes_to_state(block_bytes):
    """Arrange 16 bytes column-major into a 4x4 AES state matrix."""
    return [[block_bytes[row + 4 * col] for col in range(4)] for row in range(4)]


def state_to_bytes(state):
    """Flatten a 4x4 AES state matrix column-major into 16 bytes."""
    return [state[row][col] for col in range(4) for row in range(4)]


def state_to_hex(state):
    """Format a 4x4 AES state matrix as a 32-character uppercase hex string."""
    return bytes_to_hex(state_to_bytes(state))


def format_state_table(state):
    """Build a 4x4 hex table representation of an AES state matrix."""
    rows = [["", "C0", "C1", "C2", "C3"]]
    for row_index, line in enumerate(state):
        rows.append([f"R{row_index}"] + [f"{byte:02X}" for byte in line])
    return rows


def gf_mul(a, b):
    """Multiply two bytes in GF(2^8) modulo x^8 + x^4 + x^3 + x + 1 (0x11B)."""
    product = 0
    for _ in range(8):
        if b & 1:
            product ^= a
        carry = a & 0x80
        a = (a << 1) & 0xFF
        if carry:
            a ^= 0x1B
        b >>= 1
    return product


def rot_word(word):
    """Rotate a 4-byte word one byte to the left."""
    return word[1:] + word[:1]


def sub_word(word):
    """Apply the AES S-box to each byte in a 4-byte word."""
    return [SBOX[byte] for byte in word]


def expand_key(key_bytes):
    """Expand a 16-byte AES-128 key into 11 4x4 round key matrices."""
    words = [key_bytes[i:i + 4] for i in range(0, 16, 4)]
    for index in range(4, 44):
        temp = list(words[index - 1])
        if index % 4 == 0:
            temp = sub_word(rot_word(temp))
            temp[0] ^= RCON[index // 4]
        words.append([a ^ b for a, b in zip(words[index - 4], temp)])

    round_keys = []
    for round_index in range(11):
        chunk = [byte for word in words[round_index * 4:(round_index + 1) * 4] for byte in word]
        round_keys.append(bytes_to_state(chunk))
    return round_keys


def add_round_key(state, round_key):
    """XOR every byte of `state` with the corresponding byte of `round_key`."""
    return [
        [state[row][col] ^ round_key[row][col] for col in range(4)]
        for row in range(4)
    ]


def sub_bytes(state, inverse=False):
    """Substitute each byte of `state` using SBOX (or INV_SBOX when `inverse=True`)."""
    table = INV_SBOX if inverse else SBOX
    return [[table[byte] for byte in line] for line in state]


def shift_rows(state, inverse=False):
    """Cyclically shift row `r` left by `r` bytes (or right when `inverse=True`)."""
    shifted = []
    for row_index, line in enumerate(state):
        offset = (-row_index) % 4 if inverse else row_index
        shifted.append(line[offset:] + line[:offset])
    return shifted


def mix_columns(state, inverse=False):
    """Multiply each column of `state` by the AES MixColumns matrix in GF(2^8)."""
    matrix = INV_MIX_MATRIX if inverse else MIX_MATRIX
    mixed = [[0] * 4 for _ in range(4)]
    for col in range(4):
        for row in range(4):
            value = 0
            for idx in range(4):
                value ^= gf_mul(matrix[row][idx], state[idx][col])
            mixed[row][col] = value
    return mixed


class AES(BaseCipher):
    name = "AES"
    key_help = "32 hexadecimal digits (128 bits)"
    key_example = "000102030405060708090A0B0C0D0E0F"

    def _validate_hex_block(self, value, label):
        text = str(value)
        if len(text) != 32 or any(ch not in HEX_DIGITS for ch in text):
            raise ValueError(f"{label} must be 32 hex characters")
        return text.upper()

    def validate_key(self, key):
        try:
            self._validate_hex_block(key, "Key")
        except ValueError as exc:
            return False, str(exc)
        return True, ""

    def _record_state_step(self, steps, title, description, state):
        steps.append(
            Step(
                title,
                f"{description} State: {state_to_hex(state)}",
                format_state_table(state),
                kind="matrix",
            )
        )

    def _setup_steps(self, block_hex, key_hex, round_keys, decrypt):
        action = "Decrypt" if decrypt else "Encrypt"
        state = bytes_to_state(hex_to_bytes(block_hex))
        steps = [
            Step(
                "Input and key",
                f"{action}ing 128-bit block {block_hex} with 128-bit key {key_hex}.",
                [
                    ["Field", "Value (hex)"],
                    ["Text", block_hex],
                    ["Key", key_hex],
                ],
            )
        ]

        key_rows = [["Round", "Round Key (hex)"]]
        for round_num, rk in enumerate(round_keys):
            key_rows.append([round_num, state_to_hex(rk)])

        key_desc = (
            "Expand the 16-byte key into 44 32-bit words (11 round keys of 128 bits) "
            "using RotWord, SubWord, and Rcon."
        )
        if decrypt:
            key_desc += " Decryption applies round keys in reverse order (K10 down to K0)."
        steps.append(Step("Key expansion", key_desc, key_rows))

        return state, steps

    def encrypt(self, plaintext, key):
        block_hex = self._validate_hex_block(plaintext, "Text")
        key_hex = self._validate_hex_block(key, "Key")
        round_keys = expand_key(hex_to_bytes(key_hex))
        state, steps = self._setup_steps(block_hex, key_hex, round_keys, decrypt=False)

        state = add_round_key(state, round_keys[0])
        self._record_state_step(
            steps,
            "Round 0 - AddRoundKey",
            "XOR the initial 4x4 state matrix with round key K0.",
            state,
        )

        for round_num in range(1, 11):
            state = sub_bytes(state)
            self._record_state_step(
                steps,
                f"Round {round_num} - SubBytes",
                "Replace each byte using the non-linear AES S-box.",
                state,
            )

            state = shift_rows(state)
            self._record_state_step(
                steps,
                f"Round {round_num} - ShiftRows",
                "Rotate rows 0, 1, 2, 3 left by 0, 1, 2, 3 bytes.",
                state,
            )

            if round_num < 10:
                state = mix_columns(state)
                self._record_state_step(
                    steps,
                    f"Round {round_num} - MixColumns",
                    "Mix each column via matrix multiplication in GF(2^8).",
                    state,
                )

            state = add_round_key(state, round_keys[round_num])
            self._record_state_step(
                steps,
                f"Round {round_num} - AddRoundKey",
                f"XOR the state with round key K{round_num}.",
                state,
            )

        result_hex = state_to_hex(state)
        steps.append(
            Step(
                "Result",
                f"Encrypted block: {result_hex}",
                [
                    ["Input (hex)", "Output (hex)"],
                    [block_hex, result_hex],
                ],
            )
        )
        return result_hex, steps

    def decrypt(self, ciphertext, key):
        block_hex = self._validate_hex_block(ciphertext, "Text")
        key_hex = self._validate_hex_block(key, "Key")
        round_keys = expand_key(hex_to_bytes(key_hex))
        state, steps = self._setup_steps(block_hex, key_hex, round_keys, decrypt=True)

        state = add_round_key(state, round_keys[10])
        self._record_state_step(
            steps,
            "Round 0 - AddRoundKey",
            "XOR the initial 4x4 state matrix with round key K10.",
            state,
        )

        for round_num in range(1, 11):
            key_index = 10 - round_num

            state = shift_rows(state, inverse=True)
            self._record_state_step(
                steps,
                f"Round {round_num} - InvShiftRows",
                "Rotate rows 0, 1, 2, 3 right by 0, 1, 2, 3 bytes.",
                state,
            )

            state = sub_bytes(state, inverse=True)
            self._record_state_step(
                steps,
                f"Round {round_num} - InvSubBytes",
                "Replace each byte using the inverse AES S-box.",
                state,
            )

            state = add_round_key(state, round_keys[key_index])
            self._record_state_step(
                steps,
                f"Round {round_num} - AddRoundKey",
                f"XOR the state with round key K{key_index}.",
                state,
            )

            if round_num < 10:
                state = mix_columns(state, inverse=True)
                self._record_state_step(
                    steps,
                    f"Round {round_num} - InvMixColumns",
                    "Apply the inverse MixColumns matrix multiplication in GF(2^8).",
                    state,
                )

        result_hex = state_to_hex(state)
        steps.append(
            Step(
                "Result",
                f"Decrypted block: {result_hex}",
                [
                    ["Input (hex)", "Output (hex)"],
                    [block_hex, result_hex],
                ],
            )
        )
        return result_hex, steps

from core.base_cipher import BaseCipher
from core.ciphers.des_tables import E, FP, IP, P, PC1, PC2, S_BOXES, SHIFTS
from core.step import Step

HEX_DIGITS = set("0123456789abcdefABCDEF")


def hex_to_bits(hex_text, size):
    """Convert a hexadecimal string into a zero-padded bit string of length `size`."""
    return format(int(hex_text, 16), f"0{size}b")


def bits_to_hex(bits):
    """Convert a bit string (length divisible by 4) into uppercase hexadecimal."""
    if not bits:
        return ""
    return format(int(bits, 2), f"0{len(bits) // 4}X")


def permute(bits, table):
    """Rearrange `bits` using a 1-based permutation `table`."""
    return "".join(bits[index - 1] for index in table)


def left_shift(bits, n):
    """Rotate a bit string left by `n` positions."""
    shift = n % len(bits)
    return bits[shift:] + bits[:shift]


def xor(a, b):
    """Return the bitwise XOR of two equal-length bit strings."""
    return "".join("0" if bit_a == bit_b else "1" for bit_a, bit_b in zip(a, b))


def make_subkeys(key_bits):
    """Derive 16 48-bit round subkeys from a 64-bit key bit string."""
    key56 = permute(key_bits, PC1)
    left = key56[:28]
    right = key56[28:]
    subkeys = []
    for shift in SHIFTS:
        left = left_shift(left, shift)
        right = left_shift(right, shift)
        subkeys.append(permute(left + right, PC2))
    return subkeys


def sbox_substitution(bits48):
    """Apply the 8 DES S-boxes to map a 48-bit string to a 32-bit string."""
    output = []
    for box_index in range(8):
        chunk = bits48[box_index * 6:(box_index + 1) * 6]
        row = int(chunk[0] + chunk[5], 2)
        col = int(chunk[1:5], 2)
        value = S_BOXES[box_index][row][col]
        output.append(format(value, "04b"))
    return "".join(output)


def _f_details(right32, subkey48):
    """Run the DES Feistel f-function and return all intermediate bit strings."""
    expanded = permute(right32, E)
    xored = xor(expanded, subkey48)
    sboxed = sbox_substitution(xored)
    result = permute(sboxed, P)
    return expanded, xored, sboxed, result


def f_function(right32, subkey48):
    """Compute the DES Feistel f-function (E, XOR, S-boxes, P)."""
    return _f_details(right32, subkey48)[3]


class DES(BaseCipher):
    name = "DES"
    key_help = "16 hexadecimal digits (64 bits)"
    key_example = "133457799BBCDFF1"

    def _validate_hex_block(self, value, label):
        text = str(value)
        if len(text) != 16 or any(ch not in HEX_DIGITS for ch in text):
            raise ValueError(f"{label} must be 16 hex characters")
        return text.upper()

    def validate_key(self, key):
        try:
            self._validate_hex_block(key, "Key")
        except ValueError as exc:
            return False, str(exc)
        return True, ""

    def _process(self, text, key, decrypt):
        block_hex = self._validate_hex_block(text, "Text")
        key_hex = self._validate_hex_block(key, "Key")

        block_bits = hex_to_bits(block_hex, 64)
        key_bits = hex_to_bits(key_hex, 64)
        subkeys = make_subkeys(key_bits)

        action = "Decrypt" if decrypt else "Encrypt"
        steps = [
            Step(
                "Input and key",
                f"{action}ing 64-bit block {block_hex} with 64-bit key {key_hex}.",
                [
                    ["Field", "Value (hex)"],
                    ["Text", block_hex],
                    ["Key", key_hex],
                ],
            ),
        ]

        key_rows = [["Round", "Subkey (hex)"]]
        for round_num, subkey in enumerate(subkeys, start=1):
            key_rows.append([round_num, bits_to_hex(subkey)])

        key_desc = (
            "Apply PC1 to drop the 8 parity bits (56 bits), split into C0 and D0, "
            "rotate left each round, and apply PC2 to produce 16 48-bit subkeys."
        )
        if decrypt:
            key_desc += " Decryption applies these subkeys in reverse order (K16 to K1)."
        steps.append(Step("Key schedule", key_desc, key_rows))

        permuted = permute(block_bits, IP)
        left = permuted[:32]
        right = permuted[32:]
        steps.append(
            Step(
                "Initial permutation",
                "Apply IP to the 64-bit block and split into 32-bit halves L0 and R0.",
                [
                    ["Part", "Value (hex)"],
                    ["L0", bits_to_hex(left)],
                    ["R0", bits_to_hex(right)],
                ],
            )
        )

        indexed_subkeys = list(enumerate(subkeys, start=1))
        if decrypt:
            indexed_subkeys.reverse()

        for round_num, (subkey_num, subkey) in enumerate(indexed_subkeys, start=1):
            prev_left, prev_right = left, right
            expanded, xored, sboxed, f_out = _f_details(prev_right, subkey)
            left = prev_right
            right = xor(prev_left, f_out)

            steps.append(
                Step(
                    f"Round {round_num}",
                    f"Using subkey K{subkey_num}: L{round_num} = R{round_num - 1}, "
                    f"R{round_num} = L{round_num - 1} XOR f(R{round_num - 1}, K{subkey_num}).",
                    [
                        ["Part", "Value (hex)"],
                        [f"L{round_num - 1}", bits_to_hex(prev_left)],
                        [f"R{round_num - 1}", bits_to_hex(prev_right)],
                        [f"K{subkey_num}", bits_to_hex(subkey)],
                        [f"E(R{round_num - 1})", bits_to_hex(expanded)],
                        [f"E XOR K{subkey_num}", bits_to_hex(xored)],
                        ["S-box output", bits_to_hex(sboxed)],
                        ["f result", bits_to_hex(f_out)],
                        [f"L{round_num}", bits_to_hex(left)],
                        [f"R{round_num}", bits_to_hex(right)],
                    ],
                )
            )

        preoutput = right + left
        final_bits = permute(preoutput, FP)
        result_hex = bits_to_hex(final_bits)

        steps.append(
            Step(
                "Final permutation",
                "Swap the final halves to form R16 + L16, then apply FP (inverse of IP).",
                [
                    ["Part", "Value (hex)"],
                    ["R16 + L16 (before FP)", bits_to_hex(preoutput)],
                    ["After FP", result_hex],
                ],
            )
        )
        steps.append(
            Step(
                "Result",
                f"{action}ed block: {result_hex}",
                [
                    ["Input (hex)", "Output (hex)"],
                    [block_hex, result_hex],
                ],
            )
        )

        return result_hex, steps

    def encrypt(self, plaintext, key):
        return self._process(plaintext, key, decrypt=False)

    def decrypt(self, ciphertext, key):
        return self._process(ciphertext, key, decrypt=True)

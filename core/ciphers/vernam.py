from core.base_cipher import BaseCipher
from core.step import Step


class Vernam(BaseCipher):
    name = "Vernam"
    key_help = "A key at least as long as the text"
    key_example = "XMCKL"

    def _check_ascii(self, value, label):
        if any(ord(character) > 127 for character in value):
            raise ValueError(f"{label} must contain only ASCII characters")

    def _check_lengths(self, text, key):
        if len(key) != len(text):
            raise ValueError("Key must have the same length as the text")

    def encrypt(self, plaintext, key):
        text = str(plaintext)
        key = str(key)
        self._check_ascii(text, "Text")
        self._check_ascii(key, "Key")
        self._check_lengths(text, key)

        rows = [["Char", "Binary", "Key char", "Key binary", "XOR binary", "Hex"]]
        result = []
        for character, key_character in zip(text, key):
            value = ord(character) ^ ord(key_character)
            result.append(f"{value:02X}")
            rows.append([
                character,
                f"{ord(character):08b}",
                key_character,
                f"{ord(key_character):08b}",
                f"{value:08b}",
                f"{value:02X}",
            ])

        result_text = "".join(result)
        steps = [
            Step(
                "Input and key",
                f"The text has {len(text)} characters and the key has "
                f"{len(key)} characters.",
                [
                    ["Text length", "Key length"],
                    [len(text), len(key)],
                ],
            ),
            Step(
                "XOR each character",
                "XOR every character of the text with the matching key "
                "character and write the result as two hex digits.",
                rows,
            ),
            Step(
                "Result",
                f"Encrypted hex: {result_text or '(empty)'}",
                [
                    ["Input", "Output (hex)"],
                    [text, result_text],
                ],
            ),
        ]
        return result_text, steps

    def decrypt(self, ciphertext, key):
        text = str(ciphertext)
        key = str(key)
        if len(text) % 2 != 0 or any(
            character not in "0123456789abcdefABCDEF" for character in text
        ):
            raise ValueError("Text must be an even number of hex digits")
        self._check_ascii(key, "Key")
        if len(text) // 2 != len(key):
            raise ValueError("Key must have the same length as the text")

        rows = [["Hex", "Binary", "Key char", "Key binary", "XOR binary", "Char"]]
        result = []
        for index in range(0, len(text), 2):
            pair = text[index:index + 2]
            value = int(pair, 16)
            key_character = key[index // 2]
            output = value ^ ord(key_character)
            result.append(chr(output))
            rows.append([
                pair.upper(),
                f"{value:08b}",
                key_character,
                f"{ord(key_character):08b}",
                f"{output:08b}",
                chr(output),
            ])

        result_text = "".join(result)
        steps = [
            Step(
                "Input and key",
                f"The ciphertext has {len(text) // 2} characters and the key "
                f"has {len(key)} characters.",
                [
                    ["Cipher length", "Key length"],
                    [len(text) // 2, len(key)],
                ],
            ),
            Step(
                "XOR each character",
                "Convert every two hex digits to a number, XOR it with the "
                "matching key character, and turn the result back into a "
                "character.",
                rows,
            ),
            Step(
                "Result",
                f"Decrypted text: {result_text or '(empty)'}",
                [
                    ["Input (hex)", "Output"],
                    [text, result_text],
                ],
            ),
        ]
        return result_text, steps

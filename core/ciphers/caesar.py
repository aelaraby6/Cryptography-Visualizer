from core.base_cipher import BaseCipher
from core.step import Step
from core.utils import clean_text

ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"


class Caesar(BaseCipher):
    name = "Caesar"
    key_help = "A number from 0 to 25"
    key_example = "3"

    def _parse_key(self, key):
        try:
            shift = int(str(key).strip())
        except (TypeError, ValueError):
            raise ValueError("Key must be a number from 0 to 25") from None
        if not 0 <= shift <= 25:
            raise ValueError("Key must be a number from 0 to 25")
        return shift

    def _transform(self, text, key, decrypt):
        shift = self._parse_key(key)
        source = clean_text(text)
        direction = -shift if decrypt else shift
        action = "Decrypt" if decrypt else "Encrypt"
        operator = "-" if decrypt else "+"

        steps = [
            Step(
                "Input and key",
                f"Cleaned text: {source or '(empty)'}. Shift k = {shift}.",
                [
                    ["Text", "Shift k"],
                    [source, shift],
                ],
            )
        ]

        rows = [["Letter", "Number", f"Number {operator} k", "mod 26", "Result"]]
        result = []
        for letter in source:
            number = ALPHABET.index(letter)
            shifted = number + direction
            new_index = shifted % 26
            new_letter = ALPHABET[new_index]
            result.append(new_letter)
            rows.append([letter, number, shifted, new_index, new_letter])

        steps.append(
            Step(
                f"{action} each letter",
                f"Use C = (P {operator} k) mod 26 for every letter.",
                rows,
            )
        )

        result_text = "".join(result)
        steps.append(
            Step(
                "Result",
                f"{action}ed text: {result_text or '(empty)'}",
                [
                    ["Input", "Output"],
                    [source, result_text],
                ],
            )
        )
        return result_text, steps

    def encrypt(self, plaintext, key):
        return self._transform(plaintext, key, decrypt=False)

    def decrypt(self, ciphertext, key):
        return self._transform(ciphertext, key, decrypt=True)

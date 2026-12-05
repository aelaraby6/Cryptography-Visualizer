from core.base_cipher import BaseCipher
from core.step import Step
from core.utils import clean_text

ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"


class Monoalphabetic(BaseCipher):
    name = "Monoalphabetic"
    key_help = "A permutation of the 26 letters"
    key_example = "QWERTYUIOPASDFGHJKLZXCVBNM"

    def _parse_key(self, key):
        cleaned = clean_text(key)
        if len(cleaned) != 26 or len(set(cleaned)) != 26:
            raise ValueError("Key must contain all 26 letters exactly once")
        return cleaned

    def _transform(self, text, key, decrypt):
        substitution = self._parse_key(key)
        source = clean_text(text)
        action = "Decrypt" if decrypt else "Encrypt"

        steps = [
            Step(
                "Input and key",
                f"Cleaned text: {source or '(empty)'}. Key alphabet: {substitution}.",
                [
                    ["Text", "Key"],
                    [source, substitution],
                ],
            ),
            Step(
                "Substitution table",
                "Each plain letter is replaced by the key letter below it.",
                [
                    ["Plain"] + list(ALPHABET),
                    ["Cipher"] + list(substitution),
                ],
            ),
        ]

        if decrypt:
            mapping = dict(zip(substitution, ALPHABET))
        else:
            mapping = dict(zip(ALPHABET, substitution))

        rows = [["Letter", "Becomes"]]
        result = []
        for letter in source:
            new_letter = mapping[letter]
            result.append(new_letter)
            rows.append([letter, new_letter])

        steps.append(
            Step(
                f"{action} each letter",
                f"Look up every letter in the substitution mapping.",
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

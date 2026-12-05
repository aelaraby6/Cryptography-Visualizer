from core.base_cipher import BaseCipher
from core.step import Step
from core.utils import clean_text

ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"


class Vigenere(BaseCipher):
    name = "Vigenere"
    key_help = "A word made of English letters"
    key_example = "DECEPTIVE"

    def _parse_key(self, key):
        cleaned = clean_text(key)
        if not cleaned:
            raise ValueError("Key must contain at least one letter")
        return cleaned

    def _transform(self, text, key, decrypt):
        keyword = self._parse_key(key)
        source = clean_text(text)
        repeated = "".join(keyword[i % len(keyword)] for i in range(len(source)))
        action = "Decrypt" if decrypt else "Encrypt"
        operator = "-" if decrypt else "+"

        steps = [
            Step(
                "Input and key",
                f"Cleaned text: {source or '(empty)'}. Key word: {keyword}.",
                [
                    ["Text", "Key"],
                    [source, keyword],
                ],
            ),
            Step(
                "Repeat the key",
                "The key word repeats until it is as long as the text.",
                [
                    ["", "Letters"],
                    ["Text", source],
                    ["Key", repeated],
                ],
            ),
        ]

        if decrypt:
            rows = [["Cipher", "C no.", "Key letter", "K no.", "Difference mod 26", "Result"]]
        else:
            rows = [["Plain", "P no.", "Key letter", "K no.", "Sum mod 26", "Result"]]

        result = []
        for letter, key_letter in zip(source, repeated):
            p = ALPHABET.index(letter)
            k = ALPHABET.index(key_letter)
            value = p - k if decrypt else p + k
            new_index = value % 26
            new_letter = ALPHABET[new_index]
            result.append(new_letter)
            rows.append([letter, p, key_letter, k, value, new_letter])

        formula = "P = (C - K) mod 26" if decrypt else "C = (P + K) mod 26"
        steps.append(
            Step(
                f"{action} each letter",
                f"Apply {formula} for every letter.",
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

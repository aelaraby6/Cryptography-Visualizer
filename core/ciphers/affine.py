from core.base_cipher import BaseCipher
from core.step import Step
from core.utils import clean_text, gcd, mod_inverse

ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
VALID_A = [1, 3, 5, 7, 9, 11, 15, 17, 19, 21, 23, 25]


class Affine(BaseCipher):
    name = "Affine"
    key_help = "Two numbers a and b where gcd(a, 26) = 1"
    key_example = "5 8"

    def _parse_key(self, key):
        parts = str(key).replace(",", " ").split()
        if len(parts) != 2:
            raise ValueError("Key must be two numbers separated by a comma, such as 5,8")
        try:
            a = int(parts[0])
            b = int(parts[1])
        except (TypeError, ValueError):
            raise ValueError("Key must be two numbers separated by a comma, such as 5,8") from None
        if not 0 <= b <= 25:
            raise ValueError("b must be a number from 0 to 25")
        if a not in VALID_A or gcd(a, 26) != 1:
            valid = ", ".join(str(value) for value in VALID_A)
            raise ValueError(f"a must have no common factor with 26. Valid values: {valid}")
        return a, b

    def _transform(self, text, key, decrypt):
        a, b = self._parse_key(key)
        source = clean_text(text)
        action = "Decrypt" if decrypt else "Encrypt"

        steps = [
            Step(
                "Input and key",
                f"Cleaned text: {source or '(empty)'}. a = {a}, b = {b}.",
                [
                    ["Text", "a", "b"],
                    [source, a, b],
                ],
            )
        ]

        if decrypt:
            a_inv = mod_inverse(a, 26)
            steps.append(
                Step(
                    "Find the inverse of a",
                    f"a_inv = {a_inv} because ({a} * {a_inv}) mod 26 = "
                    f"{(a * a_inv) % 26}.",
                    [
                        ["a", "a inverse", "Check"],
                        [a, a_inv, f"({a} * {a_inv}) mod 26 = {(a * a_inv) % 26}"],
                    ],
                )
            )
            rows = [["Letter", "Number (C)", "C - b", "a_inv * (C - b)", "mod 26", "Result"]]
        else:
            rows = [["Letter", "Number (P)", "a*P + b", "mod 26", "Result"]]

        result = []
        for letter in source:
            number = ALPHABET.index(letter)
            if decrypt:
                subtracted = number - b
                product = a_inv * subtracted
                new_index = product % 26
                new_letter = ALPHABET[new_index]
                rows.append([letter, number, subtracted, product, new_index, new_letter])
            else:
                total = a * number + b
                new_index = total % 26
                new_letter = ALPHABET[new_index]
                rows.append([letter, number, total, new_index, new_letter])
            result.append(new_letter)

        formula = "P = a_inv * (C - b) mod 26" if decrypt else "C = (a * P + b) mod 26"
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

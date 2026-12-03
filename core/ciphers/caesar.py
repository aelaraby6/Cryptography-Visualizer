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
        preposition = "backward" if decrypt else "forward"

        steps = [
            Step(
                "Prepare the text",
                f"Keep only the letters A-Z and convert them to uppercase: {source}",
                [
                    ["Input", "Cleaned text"],
                    [text, source],
                ],
            ),
            Step(
                "Key",
                f"Move every letter {preposition} by {shift} position(s).",
                [
                    ["Direction", "Shift"],
                    [action, shift],
                ],
            ),
        ]

        result = []
        for letter in source:
            index = ALPHABET.index(letter)
            shifted = index + direction
            new_index = shifted % 26
            new_letter = ALPHABET[new_index]
            result.append(new_letter)
            steps.append(
                Step(
                    f"{action} {letter}",
                    (
                        f"{letter} is {index}. "
                        f"{index} {direction:+d} = {shifted}. "
                        f"{shifted} mod 26 = {new_index}, which is {new_letter}."
                    ),
                    [
                        ["Letter", "Index", "Shifted", "Mod 26", "Result"],
                        [letter, index, shifted, new_index, new_letter],
                    ],
                )
            )

        result_text = "".join(result)
        steps.append(
            Step(
                "Result",
                f"{action}ed text: {result_text}",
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

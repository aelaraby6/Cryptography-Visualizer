from core.base_cipher import BaseCipher
from core.step import Step
from core.utils import clean_text


class RailFence(BaseCipher):
    name = "Rail Fence"
    key_help = "The number of rails (2 or more)"
    key_example = "3"

    def _parse_key(self, key, text_length):
        try:
            rails = int(str(key).strip())
        except (TypeError, ValueError):
            raise ValueError(
                "Rail count must be a whole number between 2 and the length "
                "of the text"
            ) from None
        if not 2 <= rails <= text_length:
            raise ValueError(
                "Rail count must be a whole number between 2 and the length "
                "of the text"
            )
        return rails

    def _pattern(self, length, rails):
        pattern = []
        rail = 0
        direction = 1
        for _ in range(length):
            pattern.append(rail)
            if rail == 0:
                direction = 1
            elif rail == rails - 1:
                direction = -1
            rail += direction
        return pattern

    def _grid_table(self, text, pattern, rails):
        table = [["Rail"] + [str(i + 1) for i in range(len(text))]]
        for rail in range(rails):
            row = [str(rail + 1)]
            for index, position in enumerate(pattern):
                row.append(text[index] if position == rail else ".")
            table.append(row)
        return table

    def encrypt(self, plaintext, key):
        source = clean_text(plaintext)
        rails = self._parse_key(key, len(source))
        pattern = self._pattern(len(source), rails)

        rail_text = [""] * rails
        for letter, rail in zip(source, pattern):
            rail_text[rail] += letter
        result_text = "".join(rail_text)

        read_rows = [["Rail", "Letters"]]
        for rail in range(rails):
            read_rows.append([rail + 1, rail_text[rail] or "(empty)"])
        read_rows.append(["Joined", result_text or "(empty)"])

        steps = [
            Step(
                "Input and key",
                f"Cleaned text: {source or '(empty)'}. Number of rails: {rails}.",
                [
                    ["Text", "Rails"],
                    [source, rails],
                ],
            ),
            Step(
                "The zigzag grid",
                "Write the letters in a zigzag over the rails, starting at the "
                "top and going down, then up, and so on.",
                self._grid_table(source, pattern, rails),
            ),
            Step(
                "Read the rails",
                "Read every rail from top to bottom and join them to get the "
                "ciphertext.",
                read_rows,
            ),
            Step(
                "Result",
                f"Encrypted text: {result_text or '(empty)'}",
                [
                    ["Input", "Output"],
                    [source, result_text],
                ],
            ),
        ]
        return result_text, steps

    def decrypt(self, ciphertext, key):
        source = clean_text(ciphertext)
        rails = self._parse_key(key, len(source))
        pattern = self._pattern(len(source), rails)

        counts = [pattern.count(rail) for rail in range(rails)]
        rail_text = []
        position = 0
        for count in counts:
            rail_text.append(source[position:position + count])
            position += count

        rebuilt = [""] * len(source)
        for rail in range(rails):
            indices = [index for index, value in enumerate(pattern) if value == rail]
            for index, letter in zip(indices, rail_text[rail]):
                rebuilt[index] = letter
        result_text = "".join(rebuilt)

        size_rows = [["Rail", "Count", "Letters"]]
        for rail in range(rails):
            size_rows.append([rail + 1, counts[rail], rail_text[rail] or "(empty)"])

        steps = [
            Step(
                "Input and key",
                f"Cleaned text: {source or '(empty)'}. Number of rails: {rails}.",
                [
                    ["Text", "Rails"],
                    [source, rails],
                ],
            ),
            Step(
                "Rail sizes",
                "Count how many letters belong to each rail, then cut the "
                "ciphertext into rails of those sizes.",
                size_rows,
            ),
            Step(
                "The rebuilt grid",
                "Read the rails following the zigzag to rebuild the original "
                "text.",
                self._grid_table(result_text, pattern, rails),
            ),
            Step(
                "Result",
                f"Decrypted text: {result_text or '(empty)'}",
                [
                    ["Input", "Output"],
                    [source, result_text],
                ],
            ),
        ]
        return result_text, steps

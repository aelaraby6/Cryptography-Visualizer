from core.base_cipher import BaseCipher
from core.step import Step
from core.utils import clean_text

ALPHABET = "ABCDEFGHIKLMNOPQRSTUVWXYZ"


class Playfair(BaseCipher):
    name = "Playfair"
    key_help = "A word (English letters only). J is treated as I."
    key_example = "MONARCHY"

    def _parse_key(self, key):
        cleaned = clean_text(key).replace("J", "I")
        if not cleaned:
            raise ValueError("Key must contain at least one letter")
        return cleaned

    def _build_matrix(self, keyword):
        sequence = []
        for letter in keyword:
            if letter not in sequence:
                sequence.append(letter)
        for letter in ALPHABET:
            if letter not in sequence:
                sequence.append(letter)
        rows = [sequence[i * 5:(i + 1) * 5] for i in range(5)]
        positions = {
            letter: (row, column)
            for row, line in enumerate(rows)
            for column, letter in enumerate(line)
        }
        return rows, positions

    def _prepare_pairs(self, text):
        letters = text.replace("J", "I")
        pairs = []
        index = 0
        while index < len(letters):
            first = letters[index]
            if index + 1 < len(letters):
                second = letters[index + 1]
                if first == second:
                    pairs.append((first, "X"))
                    index += 1
                else:
                    pairs.append((first, second))
                    index += 2
            else:
                pairs.append((first, "X"))
                index += 1
        return pairs

    def _matrix_step(self, rows, title, description, highlight=()):
        table = [["", "1", "2", "3", "4", "5"]]
        for row_index, line in enumerate(rows):
            cells = []
            for letter in line:
                if letter in highlight:
                    cells.append(f"[{letter}]")
                else:
                    cells.append(letter)
            table.append([str(row_index + 1)] + cells)
        return Step(title, description, table)

    def _transform(self, text, key, decrypt):
        keyword = self._parse_key(key)
        rows, positions = self._build_matrix(keyword)
        source = clean_text(text).replace("J", "I")
        action = "Decrypt" if decrypt else "Encrypt"

        steps = [
            Step(
                "Input and key",
                f"Cleaned text: {source or '(empty)'}. Key word: {keyword}.",
                [
                    ["Text", "Key"],
                    [source, keyword],
                ],
            ),
            self._matrix_step(
                rows,
                "The Playfair matrix",
                "Write the key letters without repeats, then the rest of the "
                "alphabet without J, filling 5 rows of 5.",
            ),
        ]

        if decrypt:
            if len(source) % 2 != 0:
                raise ValueError("Playfair ciphertext must have an even length")
            pairs = [(source[i], source[i + 1]) for i in range(0, len(source), 2)]
        else:
            pairs = self._prepare_pairs(source)
            pair_rows = [["#", "Pair"]]
            for index, pair in enumerate(pairs, start=1):
                pair_rows.append([index, "".join(pair)])
            steps.append(
                Step(
                    "The pairs",
                    "Split the text into pairs. Insert X between equal letters "
                    "and add X when a letter is left at the end.",
                    pair_rows,
                )
            )

        result = []
        for index, (first, second) in enumerate(pairs, start=1):
            row_a, col_a = positions[first]
            row_b, col_b = positions[second]

            if row_a == row_b:
                case = "same row"
                if decrypt:
                    new_a = (row_a, (col_a - 1) % 5)
                    new_b = (row_b, (col_b - 1) % 5)
                else:
                    new_a = (row_a, (col_a + 1) % 5)
                    new_b = (row_b, (col_b + 1) % 5)
            elif col_a == col_b:
                case = "same column"
                if decrypt:
                    new_a = ((row_a - 1) % 5, col_a)
                    new_b = ((row_b - 1) % 5, col_b)
                else:
                    new_a = ((row_a + 1) % 5, col_a)
                    new_b = ((row_b + 1) % 5, col_b)
            else:
                case = "rectangle"
                new_a = (row_a, col_b)
                new_b = (row_b, col_a)

            first_out = rows[new_a[0]][new_a[1]]
            second_out = rows[new_b[0]][new_b[1]]
            pair_text = first + second
            output = first_out + second_out
            result.append(output)

            steps.append(
                self._matrix_step(
                    rows,
                    f"Pair {index} - {case}",
                    f"Pair {pair_text} is a {case}. "
                    f"{first} becomes {first_out} and {second} becomes "
                    f"{second_out}. Result: {output}.",
                    highlight=(first, second),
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

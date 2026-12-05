from core.base_cipher import BaseCipher
from core.step import Step
from core.utils import clean_text


class RowTransposition(BaseCipher):
    name = "Row Transposition"
    key_help = "A column order such as 4312567"
    key_example = "4312567"

    def _parse_key(self, key):
        cleaned = "".join(str(key).split())
        count = len(cleaned)
        expected = [str(number) for number in range(1, count + 1)]
        if not cleaned.isdigit() or not 2 <= count <= 9 or sorted(cleaned) != expected:
            raise ValueError("Key must use each digit from 1 to n exactly once")
        return cleaned

    def encrypt(self, plaintext, key):
        keyword = self._parse_key(key)
        columns = len(keyword)
        source = clean_text(plaintext)
        padding = (-len(source)) % columns
        prepared = source + "X" * padding
        rows = [
            prepared[start:start + columns]
            for start in range(0, len(prepared), columns)
        ]

        column_texts = []
        for label in range(1, columns + 1):
            index = keyword.index(str(label))
            column_texts.append("".join(row[index] for row in rows))
        result_text = "".join(column_texts)

        table = [list(keyword)] + [list(row) for row in rows]

        read_rows = [["Order", "Column label", "Letters"]]
        for label in range(1, columns + 1):
            read_rows.append([label, label, column_texts[label - 1] or "(empty)"])
        read_rows.append(["Joined", "-", result_text or "(empty)"])

        steps = [
            Step(
                "Input and key",
                f"Cleaned text: {source or '(empty)'}. Key: {keyword}. "
                f"There are {columns} columns.",
                [
                    ["Text", "Key", "Columns"],
                    [source, keyword, columns],
                ],
            ),
            Step(
                "The table",
                "Add X at the end until the length is a multiple of the number "
                "of columns, then write the text row by row under the key digits.",
                table,
            ),
            Step(
                "Read the columns",
                "Read the columns in the order of the labels 1, 2, ..., n and "
                "join them to get the ciphertext.",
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
        keyword = self._parse_key(key)
        columns = len(keyword)
        source = clean_text(ciphertext)
        if len(source) % columns != 0:
            raise ValueError(f"Text length must be a multiple of {columns}")

        row_count = len(source) // columns
        chunks = [["Order", "Column label", "Chunk"]]
        column_texts = {}
        position = 0
        for label in range(1, columns + 1):
            chunk = source[position:position + row_count]
            position += row_count
            index = keyword.index(str(label))
            column_texts[index] = chunk
            chunks.append([label, label, chunk or "(empty)"])

        rebuilt_rows = [
            "".join(column_texts[column][row] for column in range(columns))
            for row in range(row_count)
        ]
        result_text = "".join(rebuilt_rows)
        table = [list(keyword)] + [list(row) for row in rebuilt_rows]

        steps = [
            Step(
                "Input and key",
                f"Cleaned text: {source or '(empty)'}. Key: {keyword}. "
                f"There are {columns} columns.",
                [
                    ["Text", "Key", "Columns"],
                    [source, keyword, columns],
                ],
            ),
            Step(
                "The chunks",
                "Each column has length / n letters. Cut the ciphertext into "
                "columns in key order; the first chunk goes to the column "
                "labeled 1.",
                chunks,
            ),
            Step(
                "The rebuilt table",
                "Put each chunk under its column label, then read the table row "
                "by row.",
                table,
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

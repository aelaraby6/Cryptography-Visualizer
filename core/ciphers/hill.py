from core.base_cipher import BaseCipher
from core.step import Step
from core.utils import clean_text, gcd, mod_inverse

ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"


class Hill(BaseCipher):
    name = "Hill"
    key_help = "A square matrix key such as GYBNQKURP"
    key_example = "RRFVSVCCT"

    def _parse_key(self, key):
        cleaned = clean_text(key)
        if len(cleaned) not in (4, 9):
            raise ValueError("Key must be 4 or 9 letters")
        return cleaned

    def _build_matrix(self, keyword):
        size = 2 if len(keyword) == 4 else 3
        numbers = [ALPHABET.index(letter) for letter in keyword]
        return [
            numbers[row * size:(row + 1) * size]
            for row in range(size)
        ]

    def _determinant(self, matrix):
        if len(matrix) == 2:
            a, b = matrix[0]
            c, d = matrix[1]
            return a * d - b * c
        a, b, c = matrix[0]
        d, e, f = matrix[1]
        g, h, i = matrix[2]
        return a * (e * i - f * h) - b * (d * i - f * g) + c * (d * h - e * g)

    def _adjugate(self, matrix):
        if len(matrix) == 2:
            a, b = matrix[0]
            c, d = matrix[1]
            return [
                [d, -b],
                [-c, a],
            ]
        a, b, c = matrix[0]
        d, e, f = matrix[1]
        g, h, i = matrix[2]
        cofactors = [
            [e * i - f * h, -(d * i - f * g), d * h - e * g],
            [-(b * i - c * h), a * i - c * g, -(a * h - b * g)],
            [b * f - c * e, -(a * f - c * d), a * e - b * d],
        ]
        return [
            [cofactors[column][row] for column in range(len(matrix))]
            for row in range(len(matrix))
        ]

    def _inverse_matrix(self, matrix, determinant_inverse):
        adjugate = self._adjugate(matrix)
        return [
            [(determinant_inverse * value) % 26 for value in row]
            for row in adjugate
        ]

    def _matrix_table(self, matrix, title, description):
        table = [[""] + [str(i + 1) for i in range(len(matrix))]]
        for row_index, row in enumerate(matrix):
            table.append([str(row_index + 1)] + row)
        return Step(title, description, table)

    def _transform(self, text, key, decrypt):
        keyword = self._parse_key(key)
        matrix = self._build_matrix(keyword)
        size = len(matrix)
        source = clean_text(text)
        action = "Decrypt" if decrypt else "Encrypt"

        determinant = self._determinant(matrix)
        determinant_mod = determinant % 26
        common = gcd(determinant_mod, 26)
        if common != 1:
            raise ValueError("This key matrix cannot be used. Try another key")

        steps = [
            Step(
                "Input and key",
                f"Cleaned text: {source or '(empty)'}. Key letters: {keyword}. "
                f"The key is a {size}x{size} matrix.",
                [
                    ["Text", "Key", "Block size"],
                    [source, keyword, size],
                ],
            ),
            self._matrix_table(
                matrix,
                "The key matrix",
                "Each letter becomes a number (A=0, B=1, ..., Z=25) and the "
                "numbers fill the matrix row by row.",
            ),
            Step(
                "Determinant check",
                f"det = {determinant}, det mod 26 = {determinant_mod}, and "
                f"gcd({determinant_mod}, 26) = {common}. The matrix is "
                f"invertible because the gcd is 1.",
                [
                    ["det", "det mod 26", "gcd(det mod 26, 26)"],
                    [determinant, determinant_mod, common],
                ],
            ),
        ]

        if decrypt:
            determinant_inverse = mod_inverse(determinant_mod, 26)
            inverse = self._inverse_matrix(matrix, determinant_inverse)
            steps.append(
                self._matrix_table(
                    inverse,
                    "The inverse matrix",
                    f"det_inv = {determinant_inverse} because "
                    f"({determinant_mod} * {determinant_inverse}) mod 26 = "
                    f"{(determinant_mod * determinant_inverse) % 26}. "
                    f"K_inv = det_inv * adjugate(K) mod 26.",
                )
            )
            if len(source) % size != 0:
                raise ValueError(f"Text length must be a multiple of {size}")
            prepared = source
            working_matrix = inverse
        else:
            padding = (-len(source)) % size
            prepared = source + "X" * padding
            working_matrix = matrix

        result = []
        for start in range(0, len(prepared), size):
            block = prepared[start:start + size]
            numbers = [ALPHABET.index(letter) for letter in block]
            rows = [["Row", "Multiplication", "Sum", "mod 26", "Letter"]]
            output = []
            for row_index in range(size):
                terms = " + ".join(
                    f"{working_matrix[row_index][column]}*{numbers[column]}"
                    for column in range(size)
                )
                total = sum(
                    working_matrix[row_index][column] * numbers[column]
                    for column in range(size)
                )
                value = total % 26
                letter = ALPHABET[value]
                output.append(letter)
                rows.append([row_index + 1, terms, total, value, letter])
            block_result = "".join(output)
            result.append(block_result)
            matrix_name = "inverse key matrix" if decrypt else "key matrix"
            steps.append(
                Step(
                    f"Block {block}",
                    f"The block {block} has numbers {numbers}. Multiply by the "
                    f"{matrix_name} mod 26 to get {block_result}.",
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

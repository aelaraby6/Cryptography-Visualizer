from core.base_cipher import BaseCipher
from core.step import Step
from core.utils import gcd


class RSA(BaseCipher):
    name = "RSA"
    key_help = "Two primes and a public exponent, such as 61, 53, 17"
    key_example = "61, 53, 17"

    def _is_prime(self, number):
        if number < 2:
            return False
        divisor = 2
        while divisor * divisor <= number:
            if number % divisor == 0:
                return False
            divisor += 1
        return True

    def _parse_key(self, key):
        parts = str(key).replace(",", " ").split()
        if len(parts) != 3:
            raise ValueError(
                "Key must be three whole numbers p, q, e such as 61,53,17"
            )
        try:
            p, q, e = (int(part) for part in parts)
        except (TypeError, ValueError):
            raise ValueError(
                "Key must be three whole numbers p, q, e such as 61,53,17"
            ) from None

        if p == q or not self._is_prime(p) or not self._is_prime(q):
            raise ValueError("p and q must be different prime numbers")

        n = p * q
        if n <= 255:
            raise ValueError("n = p * q must be greater than 255")

        phi = (p - 1) * (q - 1)
        if not 1 < e < phi or gcd(e, phi) != 1:
            raise ValueError("e must satisfy 1 < e < phi and gcd(e, phi) = 1")
        return p, q, e, n, phi

    def _extended_euclid(self, e, phi):
        rows = [["Step", "Dividend", "Divisor", "Quotient", "Remainder",
                 "Coefficient of e"]]
        a, b = e, phi
        x0, x1 = 1, 0
        step = 1
        while b != 0:
            quotient = a // b
            remainder = a - quotient * b
            x2 = x0 - quotient * x1
            rows.append([step, a, b, quotient, remainder, x2])
            a, b = b, remainder
            x0, x1 = x1, x2
            step += 1
        return x0 % phi, rows

    def _check_ascii(self, text):
        if any(ord(character) > 127 for character in text):
            raise ValueError("Text must contain only ASCII characters")

    def encrypt(self, plaintext, key):
        text = str(plaintext)
        p, q, e, n, phi = self._parse_key(key)
        self._check_ascii(text)
        d, euclid_rows = self._extended_euclid(e, phi)

        rows = [["Char", "m (ASCII)", "m^e mod n"]]
        result = []
        for character in text:
            number = ord(character)
            value = pow(number, e, n)
            result.append(str(value))
            rows.append([character, number, value])
        result_text = " ".join(result)

        steps = [
            Step(
                "Input and key",
                f"Text: {text or '(empty)'}. Key: p = {p}, q = {q}, e = {e}.",
                [
                    ["Text", "p", "q", "e"],
                    [text, p, q, e],
                ],
            ),
            Step(
                "Choose p and q",
                f"p = {p} and q = {q} are different prime numbers.",
                [
                    ["Prime", "Value", "Prime?"],
                    ["p", p, "Yes"],
                    ["q", q, "Yes"],
                ],
            ),
            Step(
                "Compute n and phi",
                f"n = p * q = {n} and phi = (p - 1)(q - 1) = {phi}.",
                [
                    ["n = p * q", "phi = (p - 1)(q - 1)"],
                    [n, phi],
                ],
            ),
            Step(
                "Check e",
                f"gcd(e, phi) = gcd({e}, {phi}) = {gcd(e, phi)}, so e is "
                f"valid because it has no common factor with phi.",
                [
                    ["e", "phi", "gcd(e, phi)"],
                    [e, phi, gcd(e, phi)],
                ],
            ),
            Step(
                "Compute d",
                f"The Extended Euclidean Algorithm finds d = {d} because "
                f"({e} * {d}) mod {phi} = {(e * d) % phi} = 1.",
                euclid_rows,
            ),
            Step(
                "Public and private keys",
                "The public key encrypts and the private key decrypts.",
                [
                    ["Public key (e, n)", "Private key (d, n)"],
                    [f"({e}, {n})", f"({d}, {n})"],
                ],
            ),
            Step(
                "Encrypt each character",
                "For every character, take its ASCII number m and compute "
                "c = m^e mod n.",
                rows,
            ),
            Step(
                "Result",
                f"Encrypted text: {result_text or '(empty)'}",
                [
                    ["Input", "Output (numbers)"],
                    [text, result_text],
                ],
            ),
        ]
        return result_text, steps

    def decrypt(self, ciphertext, key):
        text = str(ciphertext)
        p, q, e, n, phi = self._parse_key(key)
        parts = text.split()
        numbers = []
        for part in parts:
            if not part.isdigit():
                raise ValueError(
                    "Text must be numbers separated by spaces, each smaller "
                    "than n"
                )
            value = int(part)
            if value >= n:
                raise ValueError(
                    "Text must be numbers separated by spaces, each smaller "
                    "than n"
                )
            numbers.append(value)

        d, euclid_rows = self._extended_euclid(e, phi)

        rows = [["c", "c^d mod n", "Char"]]
        result = []
        for value in numbers:
            number = pow(value, d, n)
            character = chr(number)
            result.append(character)
            rows.append([value, number, character])
        result_text = "".join(result)

        steps = [
            Step(
                "Input and key",
                f"Ciphertext: {text or '(empty)'}. Key: p = {p}, q = {q}, "
                f"e = {e}.",
                [
                    ["Text", "p", "q", "e"],
                    [text, p, q, e],
                ],
            ),
            Step(
                "Choose p and q",
                f"p = {p} and q = {q} are different prime numbers.",
                [
                    ["Prime", "Value", "Prime?"],
                    ["p", p, "Yes"],
                    ["q", q, "Yes"],
                ],
            ),
            Step(
                "Compute n and phi",
                f"n = p * q = {n} and phi = (p - 1)(q - 1) = {phi}.",
                [
                    ["n = p * q", "phi = (p - 1)(q - 1)"],
                    [n, phi],
                ],
            ),
            Step(
                "Check e",
                f"gcd(e, phi) = gcd({e}, {phi}) = {gcd(e, phi)}, so e is "
                f"valid because it has no common factor with phi.",
                [
                    ["e", "phi", "gcd(e, phi)"],
                    [e, phi, gcd(e, phi)],
                ],
            ),
            Step(
                "Compute d",
                f"The Extended Euclidean Algorithm finds d = {d} because "
                f"({e} * {d}) mod {phi} = {(e * d) % phi} = 1.",
                euclid_rows,
            ),
            Step(
                "Public and private keys",
                "The public key encrypts and the private key decrypts.",
                [
                    ["Public key (e, n)", "Private key (d, n)"],
                    [f"({e}, {n})", f"({d}, {n})"],
                ],
            ),
            Step(
                "Decrypt each number",
                "For every number c, compute m = c^d mod n and turn m back "
                "into a character.",
                rows,
            ),
            Step(
                "Result",
                f"Decrypted text: {result_text or '(empty)'}",
                [
                    ["Input (numbers)", "Output"],
                    [text, result_text],
                ],
            ),
        ]
        return result_text, steps

import hashlib
import secrets
import time

from core.base_cipher import BaseCipher
from core.step import Step


class PasswordHashing(BaseCipher):
    name = "Password Hashing"
    key_help = "A password to hash"
    key_example = "password123"
    can_decrypt = False
    encrypt_label = "Hash"

    def encrypt(self, password, salt):
        password = str(password)
        used_salt = str(salt)
        if not used_salt:
            used_salt = secrets.token_hex(8)

        start = time.perf_counter()
        plain_hash = hashlib.sha256(password.encode()).hexdigest()
        plain_time = time.perf_counter() - start

        start = time.perf_counter()
        salted_hash = hashlib.sha256(
            (used_salt + password).encode()
        ).hexdigest()
        salted_time = time.perf_counter() - start

        start = time.perf_counter()
        pbkdf2_hash = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode(),
            used_salt.encode(),
            100000,
        ).hex()
        pbkdf2_time = time.perf_counter() - start

        result_text = (
            f"SHA-256 (no salt): {plain_hash}\n"
            f"SHA-256 + salt: {salted_hash}\n"
            f"PBKDF2 (100000 iterations): {pbkdf2_hash}\n"
            f"Salt used: {used_salt}"
        )

        steps = [
            Step(
                "Input and salt",
                f"Password: {password or '(empty)'}. Salt used: {used_salt}.",
                [
                    ["Password", "Salt"],
                    [password, used_salt],
                ],
            ),
            Step(
                "Plain SHA-256",
                "The same password always gives the same hash, so attackers "
                "can use tables of known hashes.",
                [
                    ["Method", "Hash"],
                    ["SHA-256 (no salt)", plain_hash],
                ],
            ),
            Step(
                "SHA-256 with salt",
                "A different salt gives a different hash, even for the same "
                "password.",
                [
                    ["Salt + password", "SHA-256 + salt"],
                    [used_salt + password, salted_hash],
                ],
            ),
            Step(
                "PBKDF2",
                f"PBKDF2 repeats the hash 100000 times. It took "
                f"{pbkdf2_time:.6f} seconds, compared with {plain_time:.6f} "
                f"seconds for plain SHA-256.",
                [
                    ["Method", "Time (seconds)"],
                    ["SHA-256 (no salt)", f"{plain_time:.6f}"],
                    ["PBKDF2 (100000 iterations)", f"{pbkdf2_time:.6f}"],
                ],
            ),
            Step(
                "Comparison",
                "The first 16 characters of each hash are shown next to the "
                "time it took.",
                [
                    ["Method", "Hash (first 16 chars)", "Time"],
                    ["SHA-256 (no salt)", plain_hash[:16], f"{plain_time:.6f} s"],
                    ["SHA-256 + salt", salted_hash[:16], f"{salted_time:.6f} s"],
                    [
                        "PBKDF2 (100000 iterations)",
                        pbkdf2_hash[:16],
                        f"{pbkdf2_time:.6f} s",
                    ],
                ],
            ),
            Step(
                "Result",
                result_text,
                None,
            ),
        ]
        return result_text, steps

    def decrypt(self, ciphertext, key):
        raise NotImplementedError

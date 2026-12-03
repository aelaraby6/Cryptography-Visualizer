from core.base_cipher import BaseCipher


class RSA(BaseCipher):
    name = "RSA"
    key_help = "Two primes and a public exponent, such as 61, 53, 17"
    key_example = "61, 53, 17"

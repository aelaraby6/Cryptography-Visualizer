from core.base_cipher import BaseCipher


class Affine(BaseCipher):
    name = "Affine"
    key_help = "Two numbers a and b where gcd(a, 26) = 1"
    key_example = "5 8"

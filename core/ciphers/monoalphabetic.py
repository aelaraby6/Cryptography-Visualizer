from core.base_cipher import BaseCipher


class Monoalphabetic(BaseCipher):
    name = "Monoalphabetic"
    key_help = "A permutation of the 26 letters"
    key_example = "QWERTYUIOPASDFGHJKLZXCVBNM"

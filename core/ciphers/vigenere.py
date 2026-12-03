from core.base_cipher import BaseCipher


class Vigenere(BaseCipher):
    name = "Vigenere"
    key_help = "A word made of English letters"
    key_example = "DECEPTIVE"

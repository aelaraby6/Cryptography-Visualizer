from core.base_cipher import BaseCipher


class Playfair(BaseCipher):
    name = "Playfair"
    key_help = "A word (English letters only). J is treated as I."
    key_example = "MONARCHY"

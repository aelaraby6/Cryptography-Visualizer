from core.base_cipher import BaseCipher


class Caesar(BaseCipher):
    name = "Caesar"
    key_help = "A number from 0 to 25"
    key_example = "3"

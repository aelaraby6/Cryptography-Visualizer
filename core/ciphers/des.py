from core.base_cipher import BaseCipher


class DES(BaseCipher):
    name = "DES"
    key_help = "16 hexadecimal digits (64 bits)"
    key_example = "133457799BBCDFF1"

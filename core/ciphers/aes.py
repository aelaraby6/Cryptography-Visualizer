from core.base_cipher import BaseCipher


class AES(BaseCipher):
    name = "AES"
    key_help = "32 hexadecimal digits (128 bits)"
    key_example = "000102030405060708090A0B0C0D0E0F"

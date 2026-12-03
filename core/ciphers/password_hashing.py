from core.base_cipher import BaseCipher


class PasswordHashing(BaseCipher):
    name = "Password Hashing"
    key_help = "A password to hash"
    key_example = "password123"
    can_decrypt = False
    encrypt_label = "Hash"

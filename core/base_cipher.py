from abc import ABC


class BaseCipher(ABC):
    name = ""
    key_help = ""
    key_example = ""
    can_decrypt = True
    encrypt_label = "Encrypt"

    def validate_key(self, key):
        return True, ""

    def encrypt(self, plaintext, key):
        raise NotImplementedError

    def decrypt(self, ciphertext, key):
        raise NotImplementedError

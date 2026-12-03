from core.base_cipher import BaseCipher


class Vernam(BaseCipher):
    name = "Vernam"
    key_help = "A key at least as long as the text"
    key_example = "XMCKL"

from core.ciphers.caesar import Caesar
from core.ciphers.playfair import Playfair
from core.ciphers.vigenere import Vigenere
from core.ciphers.monoalphabetic import Monoalphabetic
from core.ciphers.vernam import Vernam
from core.ciphers.rail_fence import RailFence
from core.ciphers.row_transposition import RowTransposition
from core.ciphers.hill import Hill
from core.ciphers.affine import Affine
from core.ciphers.des import DES
from core.ciphers.aes import AES
from core.ciphers.rsa import RSA
from core.ciphers.password_hashing import PasswordHashing

CIPHERS = [
    Caesar(), Playfair(), Vigenere(), Monoalphabetic(), Vernam(),
    RailFence(), RowTransposition(), Hill(), Affine(),
    DES(), AES(), RSA(), PasswordHashing(),
]

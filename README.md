# Cryptography-Visualizer

**Don't just get the ciphertext — watch the cipher happen.**

A desktop playground for **13 classical and modern cryptographic algorithms** where every operation returns its full working, not only its output. Pick a cipher, drop in a message and a key, and step through each round: the S-box substitution, the modular arithmetic, the zigzag, the Extended Euclidean Algorithm — every middle value laid out in plain text tables until the result appears.

> Built to make cryptography *explainable* instead of a black box.

---

## Badges

[![CI](https://github.com/aelaraby6/Cryptography-Visualizer/actions/workflows/ci.yml/badge.svg)](https://github.com/aelaraby6/Cryptography-Visualizer/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.10%2B-3776AB?logo=python&logoColor=white)
![GUI](https://img.shields.io/badge/GUI-Tkinter-2F7DF6)
![Tests](https://img.shields.io/badge/tests-pytest-0A9EDC)
![Platform](https://img.shields.io/badge/platform-Windows%20%7C%20macOS%20%7C%20Linux-lightgrey)

---

## Why this one is different

Most cipher demos stop at `encrypt(text, key) -> ciphertext`. This project treats the **process** as the product.

Every algorithm implements the same tiny contract and returns a `(result, steps)` pair. The GUI knows nothing about AES or Playfair — it just renders a list of `Step` objects and lets you walk them with **Prev / Next**. That one design decision gives you:

- A single, consistent interface for nine hand-written classical ciphers, DES, AES-128, RSA, and password hashing.
- Transparent intermediate state — you can see the AES 4x4 state after *every* SubBytes / ShiftRows / MixColumns / AddRoundKey, or the DES `L`/`R` halves after each of the 16 rounds.
- Instant teaching material: the tables in the app are the same tables the unit tests assert against.

---

## Feature tour

- **13 algorithms** behind one keyboard-friendly desktop UI.
- **Step-by-step traces** with real numbers, not just prose.
- **Encrypt and decrypt** everywhere except one-way hashing.
- **Built-in validation** — bad keys fail loudly with a human-readable reason (e.g. `a` must have no inverse mod 26, or `gcd(e, phi) != 1`).
- **Copy-to-clipboard** for any result.
- **Known test vectors** (FIPS-197, the classic DES worked example, the textbook Playfair / Vigenere cases) wired into the test suite.
- **Pure standard library** for the ciphers — no `pycryptodome` in the app. DES, AES, RSA, and the hashing demo are implemented and explained from scratch.
- **Packaging ready** with a PyInstaller spec for a standalone executable.

---

## The cipher lineup

| # | Cipher | Family | Key format | Example | Decrypt |
|---|--------|--------|------------|---------|:-------:|
| 1 | Caesar | Monoalphabetic shift | shift `0`–`25` | `3` | Yes |
| 2 | Affine | Linear substitution | `a,b` with `gcd(a,26)=1` | `5,8` | Yes |
| 3 | Monoalphabetic | Substitution | permutation of all 26 letters | `QWERTYUIOPASDFGHJKLZXCVBNM` | Yes |
| 4 | Vigenere | Polyalphabetic | keyword (letters) | `DECEPTIVE` | Yes |
| 5 | Playfair | Digraph substitution | keyword (`J`→`I`) | `MONARCHY` | Yes |
| 6 | Hill | Matrix / linear algebra | 4 or 9 letters | `RRFVSVCCT` | Yes |
| 7 | Vernam | One-time pad (XOR) | key as long as the text | `XMCKL` | Yes |
| 8 | Rail Fence | Transposition | number of rails `≥ 2` | `3` | Yes |
| 9 | Row Transposition | Transposition | column order of `1..n` | `4312567` | Yes |
| 10 | DES | Block / Feistel, 16 rounds | 16 hex digits (64-bit) | `133457799BBCDFF1` | Yes |
| 11 | AES | Block / SPN, 10 rounds | 32 hex digits (128-bit) | `000102030405060708090A0B0C0D0E0F` | Yes |
| 12 | RSA | Public-key | `p,q,e` | `61,53,17` | Yes |
| 13 | Password Hashing | One-way (SHA-256, PBKDF2) | password (+ optional salt) | `password123` | No |

**Output formats to expect:** classical ciphers return cleaned uppercase `A–Z` text, DES/AES return hex blocks, Vernam returns hex, RSA returns space-separated integers, and Password Hashing returns a comparison of SHA-256, salted SHA-256, and PBKDF2 output.

---

## Quick start

**Requirements:** Python **3.10+** and Tkinter (bundled with most Python installers; on Linux you may need `sudo apt install python3-tk`).

```bash
# 1. get the code
git clone https://github.com/aelaraby6/Cryptography-Visualizer.git
cd Cryptography-Visualizer

# 2. (optional) create a virtual environment
python -m venv .venv
# Windows:  .venv\Scripts\activate
# macOS/Linux:  source .venv/bin/activate

# 3. install dev dependencies (pytest only)
pip install -r requirements.txt

# 4. launch
python main.py
```

The app opens on a home grid of all ciphers. Choose one, enter text and a key, then use **Encrypt / Decrypt** and the **Steps** navigator below the result.

### Build a standalone executable

A PyInstaller spec is included:

```bash
pip install pyinstaller
pyinstaller Cryptography-Visualizer.spec
# output in dist/Cryptography-Visualizer(.exe)
```

---

## Testing

```bash
python -m pytest
```

What the suite covers:

- **`tests/test_ciphers.py`** — a known-answer vector for every cipher (encrypt, then decrypt back), plus a list of rejected bad keys.
- **`tests/test_des.py`** — table integrity, bit helpers, the classic worked example, per-round intermediate values, and input validation.
- **`tests/test_aes.py`** — S-box/Rcon integrity, GF(2⁸) multiplication, Round operations and their inverses, and the full FIPS-197 Appendix B & C.1 vectors with per-step state checks.

CI (`.github/workflows/ci.yml`) compiles the whole package and runs pytest on every push and pull request to `main`.

---

## How it works

### The `Step` — one object to render them all

```python
# core/step.py
@dataclass
class Step:
    title: str                      # "Round 3 - SubBytes"
    description: str                # plain-language explanation
    table: list[list[Any]] | None   # the numbers to display
    data: dict[str, Any]            # extra structured data for renderers
    highlight: list[Any]            # cells to emphasize
    kind: str = "text"              # text | matrix | ...
```

### The `BaseCipher` contract

```python
# core/base_cipher.py
class BaseCipher(ABC):
    name = ""
    key_help = ""          # shown to the user: what is a valid key?
    key_example = ""
    can_decrypt = True
    encrypt_label = "Encrypt"

    def validate_key(self, key): ...                 # (ok, message)
    def encrypt(self, plaintext, key): ...           # -> (result, list[Step])
    def decrypt(self, ciphertext, key): ...          # -> (result, list[Step])
```

Because every cipher returns `(result, steps)`, the UI in `gui/cipher_page.py` is completely generic: it runs the operation, caches the steps, and pages through them. Adding a cipher never requires touching the window.

### Example — a Caesar step

```python
rows = [["Letter", "Number", "Number + k", "mod 26", "Result"]]
for letter in source:
    number = ALPHABET.index(letter)
    shifted = number + shift
    rows.append([letter, number, shifted, shifted % 26, ALPHABET[shifted % 26]])
steps.append(Step("Encrypt each letter",
                  "Use C = (P + k) mod 26 for every letter.", rows))
```

---

## Project structure

```
Cryptography-Visualizer/
├── main.py                     # entry point  ->  gui/app.py
├── requirements.txt            # pytest (dev only)
├── Cryptography-Visualizer.spec# PyInstaller build config
├── core/
│   ├── step.py                 # the Step dataclass
│   ├── base_cipher.py          # the shared cipher interface
│   ├── registry.py             # the single list of all 13 ciphers
│   ├── utils.py                # clean_text, gcd, mod_inverse, format_table
│   └── ciphers/
│       ├── caesar.py           ├── playfair.py     ├── vigenere.py
│       ├── monoalphabetic.py   ├── vernam.py       ├── rail_fence.py
│       ├── row_transposition.py├── hill.py        ├── affine.py
│       ├── des.py  + des_tables.py
│       ├── aes.py  + aes_tables.py
│       ├── rsa.py
│       └── password_hashing.py
├── gui/
│   ├── app.py                  # main window + navigation
│   ├── home_page.py            # cipher grid
│   ├── cipher_page.py          # input, result, step viewer
│   └── theme.py                # colors, fonts, RoundedButton
├── tests/
│   ├── test_ciphers.py
│   ├── test_des.py
│   └── test_aes.py
└── .github/workflows/ci.yml
```

---

## Adding a new cipher

1. Create `core/ciphers/my_cipher.py` with a class extending `BaseCipher`, set `name`, `key_help`, and `key_example`.
2. Implement `encrypt` (and `decrypt`) returning `(result, steps)` — append a `Step` for each meaningful operation.
3. Register an instance in `core/registry.py` and add a test vector to `tests/test_ciphers.py`.

The home grid and the step viewer pick it up automatically.

---

## Educational notes

- This project is built **for learning**. DES and AES-128 are implemented directly from their specifications (including key schedules and round tables) so the internals are inspectable.
- It is **not** production cryptography: no secure key generation, no authenticated modes, no constant-time guarantees, and RSA uses toy-sized primes and per-character encoding.
- Text handling for classical ciphers strips everything outside `A–Z`; numbers, spaces, and punctuation are intentionally ignored.

### References used

- **AES:** NIST FIPS-197 (Appendix B and C.1 vectors).
- **DES:** the standard worked example (`133457799BBCDFF1` / `0123456789ABCDEF` → `85E813540F0AB405`).
- **Classical ciphers:** textbook vectors for Caesar, Playfair, Vigenere, Hill, Rail Fence, and Row Transposition.

---

## License

No license file is currently included. If you plan to reuse this project, please contact the repository owner first.

<p align="center"><sub>Decrypt the process, not just the message.</sub></p>

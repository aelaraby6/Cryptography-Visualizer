# Cryptography Visualizer

A desktop educational tool that implements **13 algorithms** from the course and shows **every encryption step visually** (step-by-step), together with comparison and learning tools.

---

## Table of Contents

1. [Project Idea](#1-project-idea)
2. [Tech Stack](#2-tech-stack)
3. [Project Structure](#3-project-structure)
4. [Architecture](#4-architecture)
   - 4.1 [The central idea: `Step`](#41-the-central-idea-step)
   - 4.2 [Common interface: `BaseCipher`](#42-common-interface-basecipher)
   - 4.3 [Small example (Playfair matrix generation)](#43-small-example-playfair-matrix-generation)
5. [Algorithm Details](#5-algorithm-details-what-to-show-and-what-to-know)
   - 5.1 [Classical Ciphers](#51-classical-ciphers)
     - [Caesar](#1-caesar)
     - [Playfair](#2-playfair)
     - [Vigenere](#3-vigenere)
     - [Monoalphabetic](#4-monoalphabetic)
     - [Vernam (One-Time Pad)](#5-vernam-one-time-pad)
     - [Rail Fence](#6-rail-fence)
     - [Row Transposition](#7-row-transposition)
     - [Hill](#8-hill)
     - [Affine](#9-affine)
   - 5.2 [Modern Ciphers](#52-modern-ciphers)
     - [DES](#10-des)
     - [AES](#11-aes)
     - [RSA (plus)](#12-rsa-plus)
     - [Password Hashing (plus)](#13-password-hashing-plus)
6. [Standout Features](#6-standout-features)
7. [GUI Layout](#7-gui-layout)
8. [Work Split (3 members)](#8-work-split-3-members)
9. [Suggested Timeline](#9-suggested-timeline-4-weeks-adjust-to-your-deadline)
10. [Testing](#10-testing)
11. [Delivery and Discussion Checklist](#11-delivery-and-discussion-checklist)
12. [Quick Review Table for Oral Questions](#12-quick-review-table-for-oral-questions)
13. [Useful References](#13-useful-references)
14. [Final Advice](#14-final-advice)

---

## 1. Project Idea

A Python desktop application where the user can:

1. Pick an algorithm.
2. Enter plaintext and a key.
3. Encrypt or decrypt.
4. **Watch the process step by step** using `Next`, `Prev`, and `Play` controls, instead of only seeing the final output.

**Core design idea:** every algorithm returns a list of `Steps` (not only the result). This lets a single generic GUI display any cipher, and it forces the team to truly understand each step while building it.

---

## 2. Tech Stack

| Part | Choice | Reason |
|---|---|---|
| Language | Python 3.10+ | Fast to write, well suited to cryptography |
| GUI | CustomTkinter (or PySide6 for a more advanced look) | Modern look and built-in dark mode |
| Charts | matplotlib (embedded in the GUI) | Comparison charts (letter frequency, key space) |
| Testing | pytest | Verify each cipher against known test vectors |
| Packaging | PyInstaller | Produce an `.exe` for delivery |
| Hashing | `hashlib` (allowed) | SHA-256 / PBKDF2 |

```bash
pip install customtkinter matplotlib pytest pyinstaller
```

**Important rule:** implement the algorithms yourselves, including DES and AES. Do not use a ready-made library for the cipher itself, because the instructor will ask about the details. A library such as `pycryptodome` may be used only inside tests to confirm your output is correct. Ask the instructor if you are unsure what is allowed.

---

## 3. Project Structure

```
Cryptography-Visualizer/
â”œâ”€â”€ main.py                      # entry point
â”œâ”€â”€ requirements.txt
â”œâ”€â”€ README.md
â”‚
â”œâ”€â”€ core/                        # logic only, no GUI code
â”‚   â”œâ”€â”€ step.py                  # Step dataclass
â”‚   â”œâ”€â”€ base_cipher.py           # BaseCipher (common interface)
â”‚   â”œâ”€â”€ utils.py                 # gcd, modular inverse, text cleaning, bit helpers
â”‚   â”‚
â”‚   â”œâ”€â”€ classical/
â”‚   â”‚   â”œâ”€â”€ caesar.py
â”‚   â”‚   â”œâ”€â”€ playfair.py
â”‚   â”‚   â”œâ”€â”€ vigenere.py
â”‚   â”‚   â”œâ”€â”€ monoalphabetic.py
â”‚   â”‚   â”œâ”€â”€ vernam.py
â”‚   â”‚   â”œâ”€â”€ rail_fence.py
â”‚   â”‚   â”œâ”€â”€ row_transposition.py
â”‚   â”‚   â”œâ”€â”€ hill.py
â”‚   â”‚   â””â”€â”€ affine.py
â”‚   â”‚
â”‚   â”œâ”€â”€ modern/
â”‚   â”‚   â”œâ”€â”€ des.py               # + des_tables.py (IP, E, S-boxes, ...)
â”‚   â”‚   â”œâ”€â”€ aes.py               # + aes_tables.py (S-box, Rcon)
â”‚   â”‚   â”œâ”€â”€ rsa.py               # (plus)
â”‚   â”‚   â””â”€â”€ password_hash.py     # (plus)
â”‚
â”œâ”€â”€ gui/
â”‚   â”œâ”€â”€ app.py                   # main window
â”‚   â”œâ”€â”€ sidebar.py               # algorithm list
â”‚   â”œâ”€â”€ cipher_panel.py          # input, key, buttons
â”‚   â”œâ”€â”€ step_viewer.py           # Next / Prev / Play + canvas
â”‚   â”œâ”€â”€ renderers/               # drawing logic per data type
â”‚   â”‚   â”œâ”€â”€ matrix_renderer.py   # Playfair, Hill, AES state
â”‚   â”‚   â”œâ”€â”€ grid_renderer.py     # Rail Fence, Row Transposition
â”‚   â”‚   â”œâ”€â”€ bits_renderer.py     # Vernam, DES
â”‚   â”‚   â””â”€â”€ text_renderer.py     # Caesar, Vigenere, Affine, Mono, RSA, Hashing
â”‚   â”œâ”€â”€ compare_tab.py
â”‚   â”œâ”€â”€ cascade_tab.py
â”‚   â”œâ”€â”€ learn_tab.py
â”‚   â””â”€â”€ theme.py
â”‚
â””â”€â”€ tests/
    â”œâ”€â”€ test_classical.py
    â”œâ”€â”€ test_des.py
    â”œâ”€â”€ test_aes.py
    â””â”€â”€ test_rsa.py
```

---

## 4. Architecture

### 4.1 The central idea: `Step`

Every step in any algorithm is represented by one common object. The GUI renders it without needing to know which cipher produced it.

```python
# core/step.py
from dataclasses import dataclass, field
from typing import Any

@dataclass
class Step:
    title: str                 # "Round 3 - SubBytes"
    description: str           # plain-language explanation of this step
    data: dict[str, Any] = field(default_factory=dict)   # data used for drawing
    highlight: list = field(default_factory=list)        # cells to color
    kind: str = "text"         # text | matrix | grid | bits (selects the renderer)
```

### 4.2 Common interface: `BaseCipher`

```python
# core/base_cipher.py
from abc import ABC, abstractmethod
from .step import Step

class BaseCipher(ABC):
    name: str = ""
    key_help: str = ""         # text shown to the user describing the key format

    @abstractmethod
    def validate_key(self, key) -> tuple[bool, str]: ...

    @abstractmethod
    def encrypt(self, plaintext: str, key) -> tuple[str, list[Step]]: ...

    @abstractmethod
    def decrypt(self, ciphertext: str, key) -> tuple[str, list[Step]]: ...
```

Each cipher returns `(result, list_of_steps)`. The GUI walks through the list with Next / Prev.

### 4.3 Small example (Playfair matrix generation)

```python
# core/classical/playfair.py (excerpt)
from ..base_cipher import BaseCipher
from ..step import Step

class Playfair(BaseCipher):
    name = "Playfair"
    key_help = "A word (English letters only). J is treated as I."

    def build_matrix(self, key):
        seen, letters = set(), []
        for ch in (key.upper().replace("J", "I") + "ABCDEFGHIKLMNOPQRSTUVWXYZ"):
            if ch.isalpha() and ch not in seen:
                seen.add(ch)
                letters.append(ch)
        return [letters[i:i+5] for i in range(0, 25, 5)]

    def encrypt(self, plaintext, key):
        steps = []
        m = self.build_matrix(key)
        steps.append(Step("Build the matrix",
                          f"Key {key} followed by the remaining letters",
                          data={"matrix": m}, kind="matrix"))
        # ... split into digraphs; each pair becomes a Step with highlighted cells
        return "...", steps
```

---

## 5. Algorithm Details (what to show and what to know)

### 5.1 Classical Ciphers

#### 1) Caesar
- **Type:** Monoalphabetic substitution by a fixed shift (the simplest cipher in the project, and a special case of Affine with `a = 1`).
- **Formula:** `C = (P + k) mod 26`, decryption `P = (C - k) mod 26`.
- **Key:** an integer `k` from 0 to 25 (3 is the classic Caesar shift).
- **Visualizer steps:** draw two alphabet rows, the plain alphabet on top and the shifted alphabet below it, then for each letter highlight the plaintext letter, its number (A=0 ... Z=25), the addition `+ k`, the `mod 26` wrap-around, and the resulting letter.
- **Test vector:** key `3`, plaintext `ATTACKATDAWN` gives `DWWDFNDWGDZQ`.
- **Likely questions:** What is the key space (only 25 useful shifts)? Why is it trivially breakable? How is it related to Affine and Vigenere (Vigenere is Caesar with a different shift per letter)?

#### 2) Playfair
- **Type:** Digraph substitution using a 5x5 matrix.
- **Visualizer steps:**
  1. Build the matrix from the key (I and J merged).
  2. Prepare the text: split into pairs, insert `X` between repeated letters, and append `X` if the length is odd.
  3. For each pair, highlight both letters in the matrix and show the rule applied:
     - Same row: take the letter to the right.
     - Same column: take the letter below.
     - Rectangle: swap columns (each letter takes the letter in its own row and the other letter's column).
  4. Assemble the output.
- **Test vector:** key `MONARCHY`, plaintext `instruments` gives `GATLMZCLRQTX`.
- **Likely questions:** Why is J merged with I? What is the weakness of the padding rule? Why is it stronger than Monoalphabetic? (There are 25x24 possible digraphs instead of 26 single letters.)

#### 3) Vigenere
- **Type:** Polyalphabetic substitution.
- **Formula:** `C = (P + K) mod 26`, decryption `P = (C - K) mod 26`.
- **Visualizer steps:** a three-row table (plaintext, repeated key, ciphertext) with numeric values (A=0 ... Z=25) and the addition for each letter.
- **Optional extra:** Autokey variant.
- **Test vector:** key `DECEPTIVE`, plaintext `wearediscoveredsaveyourself` gives `ZICVTWQNGRZGVTWAVZHCQYGLMGJ`.
- **Likely questions:** How is it broken (Kasiski, Index of Coincidence)? How does key length affect security?

#### 4) Monoalphabetic
- **Type:** Substitution using a random permutation of the 26 letters.
- **Visualizer steps:** show the mapping table (`A->Q, B->W, ...`) and highlight the substituted letter for each character.
- **Key space:** 26! (about 4 x 10^26), so brute force is infeasible.

#### 5) Vernam (One-Time Pad)
- **Type:** XOR of the message with a key that is the same length, truly random, and never reused.
- **Visualizer steps:** each character as ASCII, then binary, then bit-by-bit XOR with the key, then the result in hex.
- **Quick check:** `A (01000001) XOR K (01001011) = 00001010`.
- **Likely questions:** Why does it give perfect secrecy? What happens if the key is reused? (Include a demo: `C1 XOR C2 = P1 XOR P2`.)

#### 6) Rail Fence
- **Type:** Transposition.
- **Visualizer steps:** draw the actual zigzag with the chosen number of rails, then read the rails row by row.
- **Test vector:** plaintext `WEAREDISCOVEREDFLEEATONCE`, 3 rails gives `WECRLTEERDSOEEFEAOCAIVDEN`.

#### 7) Row Transposition
- **Type:** Transposition using a table and a column order.
- **Visualizer steps:** write the text into a table whose width equals the key length, color each column, then read the columns in key order (for example `4312567`).
- **Note:** decide what fills the empty cells (padding with `X`).
- **Likely questions:** How does it differ from Rail Fence? What if we apply it twice (double transposition)?

#### 8) Hill
- **Type:** Polygraphic substitution using linear algebra.
- **Formula:** `C = K * P mod 26`, decryption `P = K^-1 * C mod 26`.
- **Key condition:** `gcd(det(K), 26) = 1`. The GUI must check this and explain why a key is rejected.
- **Visualizer steps:** matrix multiplication with the actual numbers (row times column, sum, then `mod 26`). For decryption, show the determinant, the inverse of the determinant mod 26, and the adjugate matrix.
- **Test vector:** key `GYBNQKURP` (3x3), plaintext `paymoremoney` gives `LNSHDLEWMTRW`.
- **Weakness:** known-plaintext attack (with n plaintext/ciphertext blocks you can solve for the key).

#### 9) Affine
- **Formula:** `C = (a*P + b) mod 26`, decryption `P = a^-1 * (C - b) mod 26`.
- **Condition:** `gcd(a, 26) = 1`, so `a` is one of {1, 3, 5, 7, 9, 11, 15, 17, 19, 21, 23, 25} (12 values).
- **Key space:** 12 x 26 = 312 keys.
- **Visualizer steps:** a per-letter table: letter number, then `a*P + b`, then `mod 26`, then the resulting letter. Also show the modular inverse computed with the Extended Euclidean algorithm.

---

### 5.2 Modern Ciphers

#### 10) DES

| Property | Value |
|---|---|
| Block size | 64 bits |
| Key size | 64 bits (56 effective + 8 parity) |
| Rounds | 16 |
| Structure | Feistel network |
| Subkey | 48 bits per round |

- **Visualizer steps:**
  1. **Key schedule:** PC-1, split into C and D (28 + 28 bits), left shifts, PC-2, giving 16 subkeys.
  2. **Initial Permutation (IP).**
  3. For each round 1 to 16: `L(i) = R(i-1)` and `R(i) = L(i-1) XOR f(R(i-1), K(i))`.
     - Inside `f`: Expansion E (32 to 48 bits), XOR with the subkey, 8 S-boxes (48 to 32 bits), then the P permutation.
  4. 32-bit swap, then the Final Permutation (IP^-1).
- **Display:** L and R in hex after every round, plus S-box input and output (row and column lookup).
- **Test vector:** key `133457799BBCDFF1`, plaintext `0123456789ABCDEF` gives `85E813540F0AB405`.
- **Likely questions:** Why does Feistel decrypt with the same algorithm using reversed subkeys? Why is DES considered broken (short key)? What is 3DES? What are the roles of the S-box (confusion) and the P permutation (diffusion)?

#### 11) AES

| Property | Value |
|---|---|
| Block size | 128 bits (4x4 byte state) |
| Key size | 128 / 192 / 256 bits |
| Rounds | 10 / 12 / 14 |
| Structure | Substitution-Permutation Network (not Feistel) |

- **Visualizer steps (AES-128):**
  1. **Key Expansion:** show the 11 round keys (with RotWord, SubWord, Rcon).
  2. **Round 0:** AddRoundKey.
  3. **Rounds 1 to 9:** SubBytes, ShiftRows, MixColumns, AddRoundKey.
  4. **Round 10:** the same operations **without MixColumns**.
  - Show the 4x4 state matrix in hex after every operation, and highlight the bytes that changed.
- **Test vector (FIPS-197):** key `000102030405060708090a0b0c0d0e0f`, plaintext `00112233445566778899aabbccddeeff` gives `69c4e0d86a7b0430d8cdb78070b4c55a`.
- **Likely questions:** What is MixColumns and GF(2^8)? Why does the last round omit MixColumns? How is the S-box constructed? How does AES differ from DES?
- **Modes (extra):** ECB vs CBC, with a demo using repetitive data that shows the weakness of ECB.

#### 12) RSA (plus)
- **Visualizer steps:**
  1. Choose primes `p` and `q` (with a primality test).
  2. Compute `n = p*q` and `phi(n) = (p-1)(q-1)`.
  3. Choose `e` such that `gcd(e, phi) = 1`.
  4. Compute `d = e^-1 mod phi` (show the Extended Euclid table).
  5. Encrypt `c = m^e mod n`, decrypt `m = c^d mod n` (show square-and-multiply).
- **Test vector:** `p=61, q=53, n=3233, e=17, d=2753`, `m=65` gives `c=2790`.
- **Extra:** a simple digital signature (Sign / Verify).
- **Likely questions:** Why does security rely on the difficulty of factoring `n`? Why is RSA usually used only for key exchange?

#### 13) Password Hashing (plus)
- **Demo comparing:**
  1. Plain SHA-256 (no salt).
  2. SHA-256 with a random **salt**.
  3. **PBKDF2** (`hashlib.pbkdf2_hmac`) with a large iteration count.
- **Visualizer steps:** show `salt || password`, then the hash, then storage as `salt:hash`. At login, recompute and compare.
- **Timing demo:** show how hashing time grows with the iteration count.
- **Likely questions:** Why use a salt? Why is hashing not encryption? Why use many iterations?

---

## 6. Standout Features

| # | Feature | Description |
|---|---|---|
| 1 | Step Viewer | Next / Prev / Play, speed control, slider to jump to any step |
| 2 | Compare Tab | Same text through every cipher, a table (key space, type, weakness), and letter-frequency charts before and after encryption |
| 3 | Cascade Builder | Chain ciphers (Vigenere, then Rail Fence, then AES) and decrypt in reverse order |
| 4 | Learn Tab | Theory plus a worked example for each algorithm |
| 5 | Quiz Mode | The app gives a ciphertext and key, the user solves it, and the app checks the answer |
| 6 | Export | Save steps as PDF / PNG / TXT |
| 7 | Dark / Light mode | Provided by CustomTkinter |

**Priority order if time is short:** Step Viewer, Cascade, Compare, then Learn / Quiz / Export.

---

## 7. GUI Layout

```
+--------------------------------------------------------------+
|  Cryptography-Visualizer                     [Dark/Light]    |
+---------------+----------------------------------------------+
|  Algorithms   |  [Encrypt/Decrypt] [Compare] [Cascade]       |
|  -----------  |  [Learn] [Quiz]                              |
|  > Caesar     | -------------------------------------------- |
|  > Playfair   |  Plaintext:  [____________________________]  |
|  > Vigenere   |  Key:        [______________]  (key help)    |
|  > Monoalpha. |  [Encrypt]  [Decrypt]  [Clear]               |
|  > Vernam     | -------------------------------------------- |
|  > Rail Fence |   +------- Visualization Canvas ----------+  |
|  > Row Trans. |   |  (matrix / table / bits / drawing)     |  |
|  > Hill       |   +----------------------------------------+  |
|  > Affine     |   Step 3/12: "Round 1 - S-box substitution"  |
|  > DES        |   Explanation text for this step...          |
|  > AES        |   [Prev]  [Next]  [Play]  ---o--- speed      |
|  > RSA (+)    | -------------------------------------------- |
|  > Hashing(+) |  Result: ______________________  [Copy]      |
+---------------+----------------------------------------------+
```

**Renderers (one per data type, not per cipher):**
- `matrix_renderer`: Playfair, Hill, AES state
- `grid_renderer`: Rail Fence, Row Transposition
- `bits_renderer`: Vernam, DES
- `text_renderer`: Caesar, Vigenere, Affine, Monoalphabetic, RSA, Hashing

---

## 8. Work Split (3 members)

| Member | Responsibility | Deliverables |
|---|---|---|
| Member 1: Classical | Caesar, Playfair, Vigenere, Mono, Vernam, Rail Fence, Row Transposition, Hill, Affine | All 9 ciphers, their steps, and tests |
| Member 2: Modern | DES, AES, RSA, Hashing | All 4 modules, their steps, tests, and AES modes |
| Member 3: GUI and Integration | Entire GUI, Step Viewer, Renderers, Compare, Cascade, Learn, Export | Complete interface, integration, PyInstaller build |

**Agree from day one** on `Step` and `BaseCipher` (Section 4), before anyone starts coding, so the pieces merge cleanly.

---

## 9. Suggested Timeline (4 weeks, adjust to your deadline)

| Week | Goal |
|---|---|
| 1 | Agree on `Step` / `BaseCipher`, set up structure and a Git repo, get a basic GUI working with one cipher (for example Caesar) |
| 2 | Remaining classical ciphers, DES / AES (without advanced visualization), and the renderers |
| 3 | Step Visualizer for all ciphers, RSA / Hashing |
| 4 | Cascade / Compare / Learn, tests, cleanup, `.exe`, and practice answering questions |

---

## 10. Testing

Use the test vectors listed above.

```python
# tests/test_classical.py
def test_playfair():
    ct, _ = Playfair().encrypt("instruments", "MONARCHY")
    assert ct == "GATLMZCLRQTX"

def test_hill():
    ct, _ = Hill().encrypt("paymoremoney", "GYBNQKURP")
    assert ct == "LNSHDLEWMTRW"

def test_roundtrip_all():
    for cipher, key in CASES:
        ct, _ = cipher.encrypt("HELLOWORLD", key)
        pt, _ = cipher.decrypt(ct, key)
        assert pt == "HELLOWORLD"
```

- **Round trip:** `decrypt(encrypt(x)) == x` for every cipher.
- **DES / AES:** compare against the official FIPS vectors, and against `pycryptodome` inside tests only (if the instructor allows).
- Note: these vectors come from well-known textbook examples. Confirm them when you run your own code.

---

## 11. Delivery and Discussion Checklist

- [ ] The code runs on the delivery machine (keep the `.exe` as a backup).
- [ ] All 13 algorithms work for both encryption and decryption.
- [ ] Every member can explain any part of the project, not only the part they wrote.
- [ ] The team is ready to open the code and explain a specific step (for example, how the S-box output is computed in DES).
- [ ] Each member brings a national ID or college ID on exam day.
- [ ] The project must not be a task that was already assigned in the practical, so confirm your idea is new.
- [ ] Register names, day, and project in the form when it is released.

---

## 12. Quick Review Table for Oral Questions

| Algorithm | Type | Key | Key space | Weakness |
|---|---|---|---|---|
| Caesar | Monoalphabetic (shift) | Integer shift | 25 | Brute force / frequency |
| Playfair | Digraph substitution | Word | about 25! | Digraph frequency |
| Vigenere | Polyalphabetic | Word | 26^m | Kasiski / IC |
| Monoalphabetic | Substitution | Permutation | 26! | Frequency analysis |
| Vernam | XOR stream | Same length as text | n/a | None if conditions hold; reuse breaks it |
| Rail Fence | Transposition | Number of rails | Small | Brute force |
| Row Transposition | Transposition | Column order | m! | Anagramming / brute force |
| Hill | Polygraphic | n x n matrix | Large | Known-plaintext |
| Affine | Substitution | (a, b) | 312 | Brute force / frequency |
| DES | Feistel block cipher | 56 bits | 2^56 | Brute force (short key) |
| AES | SPN block cipher | 128 / 192 / 256 bits | 2^128 or more | None practical |
| RSA | Asymmetric | (e, n) / (d, n) | Depends on n | Factoring (small n) |
| Hashing | One-way | Salt + iterations | n/a | Dictionary / rainbow table (without salt) |

**General questions you must be able to answer:**
- What is the difference between substitution and transposition? What is a product cipher?
- What is the difference between symmetric and asymmetric cryptography?
- What is the difference between block and stream ciphers?
- What are confusion and diffusion? Which one is the S-box and which one is the permutation?
- Why is AES stronger than DES?

---

## 13. Useful References

- **FIPS-197** (AES) and **FIPS 46** (DES): official tables and test vectors.
- *Cryptography and Network Security* by William Stallings: the source of most Playfair / Hill / Vigenere examples.
- "A Stick Figure Guide to the Advanced Encryption Standard (AES)" by Jeff Moser: a simple explanation of AES.

---

## 14. Final Advice

The visualizer is not a substitute for understanding. It is the best way to study, because writing a `Step` for every operation forces you to understand it correctly. Start with **Caesar** (the simplest), get it fully working with the GUI and Step Viewer, then repeat the same pattern for the rest.
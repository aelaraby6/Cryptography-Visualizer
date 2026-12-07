# Cryptography-Visualizer

Cryptography-Visualizer is a desktop application for exploring classical and modern ciphers. The home page lists every supported cipher, and each cipher uses the same page for entering text and a key, encrypting or decrypting, and viewing the explanation steps.

## Run the app

```bash
python main.py
```

The application requires Python 3.10 or newer and Tkinter, which is included with most Python installations.

## Run the tests

```bash
python -m pytest
```

Cipher test vectors live in `tests/test_ciphers.py`. Tests for ciphers that are not implemented yet will fail until those ciphers are completed.

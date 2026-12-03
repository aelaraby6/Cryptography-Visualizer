from tkinter import ttk

from core.registry import CIPHERS


class HomePage(ttk.Frame):
    def __init__(self, parent, on_select):
        super().__init__(parent)
        ttk.Label(self, text="CipherLab", font=("Arial", 26, "bold")).pack(pady=(40, 5))
        ttk.Label(self, text="Choose a cipher to start", font=("Arial", 13)).pack(pady=(0, 25))

        grid = ttk.Frame(self)
        grid.pack()
        for i, cipher in enumerate(CIPHERS):
            button = ttk.Button(
                grid,
                text=cipher.name,
                width=22,
                command=lambda c=cipher: on_select(c),
            )
            button.grid(row=i // 3, column=i % 3, padx=8, pady=8)

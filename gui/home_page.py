import tkinter as tk
from tkinter import ttk

from core.registry import CIPHERS
from gui import theme


class HomePage(tk.Frame):
    def __init__(self, parent, on_select):
        super().__init__(parent, bg=theme.BG)
        self.on_select = on_select
        self._build()

    def _build(self):
        tk.Frame(self, bg=theme.ACCENT, height=4).pack(fill="x")

        content = tk.Frame(self, bg=theme.BG)
        content.pack(fill="both", expand=True, padx=44, pady=(26, 24))
        content.grid_columnconfigure(0, weight=1)
        content.grid_rowconfigure(2, weight=1)

        header = tk.Frame(content, bg=theme.BG)
        header.grid(row=0, column=0, sticky="ew")
        header.grid_columnconfigure(0, weight=1)

        title_group = tk.Frame(header, bg=theme.BG)
        title_group.grid(row=0, column=0, sticky="w")
        tk.Label(
            title_group,
            text="CRYPTOGRAPHY PLAYGROUND",
            bg=theme.BG,
            fg=theme.ACCENT_LIGHT,
            font=(theme.FONT, 9, "bold"),
        ).pack(anchor="w")
        tk.Label(
            title_group,
            text="CipherLab",
            bg=theme.BG,
            fg=theme.TEXT,
            font=(theme.FONT, 32, "bold"),
        ).pack(anchor="w", pady=(4, 0))
        tk.Label(
            title_group,
            text="Choose a cipher to start",
            bg=theme.BG,
            fg=theme.MUTED,
            font=(theme.FONT, 12),
        ).pack(anchor="w", pady=(6, 0))

        tk.Label(
            header,
            text=f"{len(CIPHERS)} CIPHERS",
            bg=theme.SURFACE,
            fg=theme.ACCENT_LIGHT,
            font=(theme.FONT, 9, "bold"),
            padx=14,
            pady=7,
            highlightbackground=theme.BORDER,
            highlightthickness=1,
        ).grid(row=0, column=1, sticky="ne")

        panel = tk.Frame(
            content,
            bg=theme.SURFACE,
            padx=16,
            pady=16,
            highlightbackground=theme.BORDER,
            highlightthickness=1,
        )
        panel.grid(row=2, column=0, sticky="nsew", pady=(24, 0))

        for column in range(3):
            panel.grid_columnconfigure(column, weight=1, uniform="cipher")

        for index, cipher in enumerate(CIPHERS):
            row = index // 3
            column = index % 3
            if index == len(CIPHERS) - 1:
                column = 1
            panel.grid_rowconfigure(row, weight=1)
            style_name = (
                theme.HIGHLIGHT_BUTTON
                if cipher.name in theme.HIGHLIGHTED_CIPHERS
                else theme.PRIMARY_BUTTON
            )
            button = ttk.Button(
                panel,
                text=cipher.name,
                style=style_name,
                command=lambda c=cipher: self.on_select(c),
            )
            button.grid(row=row, column=column, padx=6, pady=6, sticky="nsew")

        tk.Label(
            content,
            text="Encrypt  |  Decrypt  |  Explore every step",
            bg=theme.BG,
            fg=theme.MUTED,
            font=(theme.FONT, 10),
        ).grid(row=3, column=0, pady=(16, 0))

import tkinter as tk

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
            fg=theme.ACCENT,
            font=(theme.FONT, 10, "bold"),
        ).pack(anchor="w")
        tk.Label(
            title_group,
            text="Cryptography-Visualizer",
            bg=theme.BG,
            fg=theme.TEXT,
            font=(theme.FONT, 34, "bold"),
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
            bg="#EEF4FF",
            fg=theme.ACCENT,
            font=(theme.FONT, 9, "bold"),
            padx=14,
            pady=7,
            highlightbackground=theme.BORDER,
            highlightthickness=1,
        ).grid(row=0, column=1, sticky="ne")

        panel = tk.Frame(
            content,
            bg=theme.SURFACE,
            padx=18,
            pady=18,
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
            is_highlight = cipher.name in theme.HIGHLIGHTED_CIPHERS
            button = theme.RoundedButton(
                panel,
                text=cipher.name,
                command=lambda c=cipher: self.on_select(c),
                height=58,
                radius=20,
                bg=theme.HIGHLIGHT_START if is_highlight else theme.BUTTON_BG,
                hover_bg=theme.HIGHLIGHT_END if is_highlight else theme.BUTTON_HOVER,
                fg="#FFFFFF" if is_highlight else theme.TEXT,
                border=theme.HIGHLIGHT_BORDER if is_highlight else theme.BUTTON_BORDER,
                font=(theme.FONT, 11, "bold"),
            )
            button.grid(row=row, column=column, padx=8, pady=8, sticky="nsew")

        tk.Label(
            content,
            text="Encrypt  |  Decrypt  |  Explore every step",
            bg=theme.BG,
            fg=theme.MUTED,
            font=(theme.FONT, 10),
        ).grid(row=3, column=0, pady=(16, 0))

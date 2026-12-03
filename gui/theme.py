from tkinter import ttk

BG = "#0D1520"
SURFACE = "#131D2B"
BUTTON_BG = "#0F213D"
BUTTON_BORDER = "#2B6CB0"
GLOW = "#38BDF8"
HIGHLIGHT_START = "#1B7A9E"
HIGHLIGHT_END = "#2585B2"
HIGHLIGHT_BORDER = "#4DD0E1"
TEXT = "#FFFFFF"

BORDER = BUTTON_BORDER
ACCENT = GLOW
ACCENT_LIGHT = GLOW
MUTED = GLOW
CARD_TEXT = TEXT
FONT = "Segoe UI"

PRIMARY_BUTTON = "CipherPrimary.TButton"
HIGHLIGHT_BUTTON = "CipherHighlight.TButton"
HIGHLIGHTED_CIPHERS = {"Password Hashing"}


def configure_styles(root):
    style = ttk.Style(root)
    style.theme_use("clam")
    style.configure("App.TFrame", background=BG)

    style.configure(
        PRIMARY_BUTTON,
        font=(FONT, 11, "bold"),
        padding=(18, 16),
        background=BUTTON_BG,
        foreground=TEXT,
        borderwidth=1,
        bordercolor=BUTTON_BORDER,
        lightcolor=BUTTON_BORDER,
        darkcolor=BUTTON_BORDER,
        focuscolor=GLOW,
        focusthickness=1,
        relief="solid",
    )
    style.map(
        PRIMARY_BUTTON,
        background=[
            ("pressed", BUTTON_BG),
            ("active", BUTTON_BG),
        ],
        bordercolor=[
            ("focus", GLOW),
            ("active", GLOW),
        ],
        lightcolor=[
            ("focus", GLOW),
            ("active", GLOW),
        ],
        darkcolor=[
            ("focus", GLOW),
            ("active", GLOW),
        ],
        focuscolor=[
            ("focus", GLOW),
            ("active", GLOW),
        ],
        foreground=[
            ("disabled", MUTED),
            ("active", TEXT),
        ],
    )

    style.configure(
        HIGHLIGHT_BUTTON,
        font=(FONT, 11, "bold"),
        padding=(18, 16),
        background=HIGHLIGHT_START,
        foreground=TEXT,
        borderwidth=1,
        bordercolor=HIGHLIGHT_BORDER,
        lightcolor=HIGHLIGHT_BORDER,
        darkcolor=HIGHLIGHT_BORDER,
        focuscolor=GLOW,
        focusthickness=1,
        relief="solid",
    )
    style.map(
        HIGHLIGHT_BUTTON,
        background=[
            ("pressed", HIGHLIGHT_END),
            ("active", HIGHLIGHT_END),
        ],
        bordercolor=[
            ("focus", GLOW),
            ("active", HIGHLIGHT_BORDER),
        ],
        lightcolor=[
            ("focus", GLOW),
            ("active", HIGHLIGHT_BORDER),
        ],
        darkcolor=[
            ("focus", GLOW),
            ("active", HIGHLIGHT_BORDER),
        ],
        focuscolor=[
            ("focus", GLOW),
            ("active", GLOW),
        ],
        foreground=[
            ("disabled", MUTED),
            ("active", TEXT),
        ],
    )

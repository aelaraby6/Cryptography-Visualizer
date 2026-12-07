from tkinter import ttk
import tkinter as tk

BG = "#F6F8FB"
SURFACE = "#FFFFFF"
BUTTON_BG = "#FFFFFF"
BUTTON_HOVER = "#EEF4FF"
BUTTON_BORDER = "#D7E3F3"
GLOW = "#2F7DF6"
HIGHLIGHT_START = "#2F7DF6"
HIGHLIGHT_END = "#4A93FF"
HIGHLIGHT_BORDER = "#2F7DF6"
TEXT = "#1F2A37"
MUTED = "#5F6F82"
ACCENT = "#2F7DF6"
ACCENT_LIGHT = "#2F7DF6"
BORDER = "#D9E5F2"
CARD_TEXT = TEXT
FONT = "Bahnschrift"

PRIMARY_BUTTON = "CipherPrimary.TButton"
HIGHLIGHT_BUTTON = "CipherHighlight.TButton"
HIGHLIGHTED_CIPHERS = {"Password Hashing"}


def configure_styles(root):
    style = ttk.Style(root)
    style.theme_use("clam")
    style.configure("App.TFrame", background=BG)
    style.configure("TFrame", background=BG)
    style.configure("TLabel", background=BG, foreground=TEXT, font=(FONT, 10))
    style.configure(
        "TEntry",
        fieldbackground=SURFACE,
        foreground=TEXT,
        bordercolor=BORDER,
        lightcolor=BORDER,
        darkcolor=BORDER,
        padding=6,
    )
    style.configure(
        "TButton",
        font=(FONT, 10, "bold"),
        padding=(14, 8),
        background=SURFACE,
        foreground=TEXT,
        borderwidth=1,
        bordercolor=BORDER,
        focusthickness=0,
        relief="flat",
    )
    style.map(
        "TButton",
        background=[("active", BUTTON_HOVER), ("pressed", "#E4EEFF")],
        bordercolor=[("active", ACCENT), ("focus", ACCENT)],
        foreground=[("disabled", MUTED)],
    )


def _rounded_rect(canvas, x1, y1, x2, y2, r, **kwargs):
    points = [
        x1 + r, y1, x2 - r, y1, x2, y1, x2, y1 + r,
        x2, y2 - r, x2, y2, x2 - r, y2, x1 + r, y2,
        x1, y2, x1, y2 - r, x1, y1 + r, x1, y1,
    ]
    return canvas.create_polygon(points, smooth=True, **kwargs)


class RoundedButton(tk.Canvas):
    def __init__(self, parent, text, command, width=220, height=56, radius=18,
                 bg=BUTTON_BG, hover_bg=BUTTON_HOVER, fg=TEXT,
                 border=BORDER, font=(FONT, 11, "bold"), canvas_bg=BG):
        try:
            parent_bg = parent["bg"]
        except Exception:
            parent_bg = canvas_bg
        super().__init__(
            parent, width=width, height=height, bg=parent_bg,
            highlightthickness=0, bd=0, cursor="hand2",
        )
        self.command = command
        self._bg = bg
        self._hover_bg = hover_bg
        self._fg = fg
        self._border = border
        self._radius = radius
        self._text = text
        self._font = font
        self._shape = None
        self._label = None
        self._enabled = True
        self.bind("<Configure>", self._draw)
        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)
        self.bind("<Button-1>", self._on_click)

    def _draw(self, _event=None):
        self.delete("all")
        w = max(self.winfo_width(), 10)
        h = max(self.winfo_height(), 10)
        r = min(self._radius, w // 2, h // 2)
        fill = self._bg if self._enabled else "#F0F3F7"
        outline = self._border if self._enabled else "#DCE3EA"
        fg = self._fg if self._enabled else "#9AA6B2"
        self._shape = _rounded_rect(self, 2, 2, w - 2, h - 2, r, fill=fill, outline=outline, width=1)
        self._label = self.create_text(w // 2, h // 2, text=self._text, fill=fg, font=self._font)

    def _on_enter(self, _event=None):
        if self._enabled and self._shape:
            self.itemconfigure(self._shape, fill=self._hover_bg, outline=ACCENT)

    def _on_leave(self, _event=None):
        if self._shape:
            self._draw()

    def _on_click(self, _event=None):
        if self._enabled and self.command:
            self.command()

    def set_enabled(self, enabled):
        self._enabled = bool(enabled)
        self.configure(cursor="hand2" if self._enabled else "arrow")
        self._draw()

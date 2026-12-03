import tkinter as tk
from tkinter import ttk

from gui.cipher_page import CipherPage
from gui.home_page import HomePage


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("CipherLab")
        self.geometry("900x650")
        self.container = ttk.Frame(self)
        self.container.pack(fill="both", expand=True)
        self.show_home()

    def _clear(self):
        for widget in self.container.winfo_children():
            widget.destroy()

    def show_home(self):
        self._clear()
        HomePage(self.container, on_select=self.show_cipher).pack(fill="both", expand=True)

    def show_cipher(self, cipher):
        self._clear()
        CipherPage(self.container, cipher, on_back=self.show_home).pack(fill="both", expand=True)

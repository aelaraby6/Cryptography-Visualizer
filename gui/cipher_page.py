import tkinter as tk
from tkinter import ttk

from core.utils import format_table
from gui import theme


class CipherPage(ttk.Frame):
    def __init__(self, parent, cipher, on_back):
        super().__init__(parent, style="App.TFrame")
        self.cipher = cipher
        self.on_back = on_back
        self.steps = []
        self.step_index = 0

        self.text_var = tk.StringVar()
        self.key_var = tk.StringVar()
        self.result_var = tk.StringVar()
        self.error_var = tk.StringVar()
        self.step_counter_var = tk.StringVar()

        self._build()

    def _build(self):
        header = ttk.Frame(self, style="App.TFrame")
        header.pack(fill="x", padx=24, pady=(20, 10))
        theme.RoundedButton(
            header, text="< Back", command=self.on_back,
            width=96, height=38, radius=14,
            bg=theme.SURFACE, hover_bg=theme.BUTTON_HOVER, fg=theme.TEXT,
            border=theme.BORDER, font=(theme.FONT, 10, "bold"),
        ).pack(side="left")
        ttk.Label(
            header,
            text=self.cipher.name,
            font=(theme.FONT, 24, "bold"),
            background=theme.BG,
            foreground=theme.TEXT,
        ).pack(side="left", expand=True)

        body = ttk.Frame(self, style="App.TFrame")
        body.pack(fill="both", expand=True, padx=24)

        ttk.Label(
            body,
            text=f"Key: {self.cipher.key_help}",
            background=theme.BG,
            foreground=theme.MUTED,
            font=(theme.FONT, 10),
        ).pack(anchor="w")

        text_row = ttk.Frame(body, style="App.TFrame")
        text_row.pack(fill="x", pady=(10, 5))
        ttk.Label(text_row, text="Text:", background=theme.BG, foreground=theme.TEXT, font=(theme.FONT, 10, "bold")).pack(side="left")
        self.text_entry = ttk.Entry(text_row, textvariable=self.text_var, font=(theme.FONT, 10))
        self.text_entry.pack(side="left", fill="x", expand=True, padx=(8, 0))

        key_row = ttk.Frame(body, style="App.TFrame")
        key_row.pack(fill="x", pady=5)
        ttk.Label(key_row, text="Key:", background=theme.BG, foreground=theme.TEXT, font=(theme.FONT, 10, "bold")).pack(side="left")
        self.key_entry = ttk.Entry(key_row, textvariable=self.key_var, width=30, font=(theme.FONT, 10))
        self.key_entry.pack(side="left", padx=(8, 12))
        ttk.Label(
            key_row,
            text=f"Example: {self.cipher.key_example}",
            background=theme.BG,
            foreground=theme.MUTED,
            font=(theme.FONT, 10),
        ).pack(side="left")

        buttons = ttk.Frame(body, style="App.TFrame")
        buttons.pack(fill="x", pady=(12, 6))
        self.action_button = theme.RoundedButton(
            buttons, text=self.cipher.encrypt_label, command=self.encrypt,
            width=120, height=40, radius=14,
            bg=theme.ACCENT, hover_bg=theme.HIGHLIGHT_END, fg="#FFFFFF",
            border=theme.ACCENT, font=(theme.FONT, 10, "bold"),
        )
        self.action_button.pack(side="left")
        if self.cipher.can_decrypt:
            self.decrypt_button = theme.RoundedButton(
                buttons, text="Decrypt", command=self.decrypt,
                width=110, height=40, radius=14,
                bg=theme.SURFACE, hover_bg=theme.BUTTON_HOVER, fg=theme.TEXT,
                border=theme.BORDER, font=(theme.FONT, 10, "bold"),
            )
            self.decrypt_button.pack(side="left", padx=(10, 0))
        else:
            self.decrypt_button = None

        self.error_label = ttk.Label(
            body,
            textvariable=self.error_var,
            foreground="#D14343",
            background=theme.BG,
            font=(theme.FONT, 10),
        )
        self.error_label.pack(anchor="w", pady=(0, 5))

        result_row = ttk.Frame(body, style="App.TFrame")
        result_row.pack(fill="x", pady=5)
        ttk.Label(result_row, text="Result:", background=theme.BG, foreground=theme.TEXT, font=(theme.FONT, 10, "bold")).pack(side="left")
        self.result_entry = ttk.Entry(result_row, textvariable=self.result_var, font=(theme.FONT, 10))
        self.result_entry.pack(side="left", fill="x", expand=True, padx=(8, 8))
        theme.RoundedButton(
            result_row, text="Copy", command=self.copy_result,
            width=80, height=36, radius=14,
            bg=theme.SURFACE, hover_bg=theme.BUTTON_HOVER, fg=theme.TEXT,
            border=theme.BORDER, font=(theme.FONT, 10, "bold"),
        ).pack(side="left")

        steps_header = ttk.Frame(body, style="App.TFrame")
        steps_header.pack(fill="x", pady=(14, 6))
        ttk.Label(
            steps_header, text="Steps",
            font=(theme.FONT, 12, "bold"),
            background=theme.BG, foreground=theme.TEXT,
        ).pack(side="left")
        ttk.Label(
            steps_header,
            textvariable=self.step_counter_var,
            background=theme.BG, foreground=theme.MUTED, font=(theme.FONT, 10),
        ).pack(side="right")

        self.step_text = tk.Text(
            body,
            height=12,
            wrap="word",
            font=("Cascadia Mono", 10),
            state="disabled",
            relief="flat",
            borderwidth=1,
            highlightbackground=theme.BORDER,
            highlightthickness=1,
            bg=theme.SURFACE,
            fg=theme.TEXT,
            padx=10,
            pady=10,
        )
        self.step_text.pack(fill="both", expand=True)

        nav = ttk.Frame(body, style="App.TFrame")
        nav.pack(fill="x", pady=(10, 20))
        self.prev_button = theme.RoundedButton(
            nav, text="< Prev", command=self.previous_step,
            width=96, height=38, radius=14,
            bg=theme.SURFACE, hover_bg=theme.BUTTON_HOVER, fg=theme.TEXT,
            border=theme.BORDER, font=(theme.FONT, 10, "bold"),
        )
        self.prev_button.pack(side="left")
        self.next_button = theme.RoundedButton(
            nav, text="Next >", command=self.next_step,
            width=96, height=38, radius=14,
            bg=theme.SURFACE, hover_bg=theme.BUTTON_HOVER, fg=theme.TEXT,
            border=theme.BORDER, font=(theme.FONT, 10, "bold"),
        )
        self.next_button.pack(side="right")

        self._show_step()

    def _run(self, operation):
        try:
            result, steps = operation(self.text_var.get(), self.key_var.get())
        except NotImplementedError:
            self._show_error("This cipher is not implemented yet")
            return
        except ValueError as exc:
            self._show_error(str(exc))
            return

        self.error_var.set("")
        self.result_var.set(result)
        self.steps = list(steps or [])
        self.step_index = 0
        self._show_step()

    def encrypt(self):
        self._run(self.cipher.encrypt)

    def decrypt(self):
        self._run(self.cipher.decrypt)

    def _show_error(self, message):
        self.error_var.set(message)
        self.result_var.set("")
        self.steps = []
        self.step_index = 0
        self._show_step()

    def _show_step(self):
        if not self.steps:
            self.step_counter_var.set("Step 0 of 0")
            content = "No steps to show."
        else:
            self.step_index = max(0, min(self.step_index, len(self.steps) - 1))
            step = self.steps[self.step_index]
            self.step_counter_var.set(
                f"Step {self.step_index + 1} of {len(self.steps)}"
            )
            parts = [step.title, step.description]
            if step.table:
                parts.append(format_table(step.table))
            content = "\n\n".join(part for part in parts if part)

        self.step_text.configure(state="normal")
        self.step_text.delete("1.0", "end")
        self.step_text.insert("1.0", content)
        self.step_text.configure(state="disabled")

        self.prev_button.set_enabled(self.step_index > 0)
        self.next_button.set_enabled(
            bool(self.steps) and self.step_index < len(self.steps) - 1
        )

    def previous_step(self):
        if self.step_index > 0:
            self.step_index -= 1
            self._show_step()

    def next_step(self):
        if self.step_index < len(self.steps) - 1:
            self.step_index += 1
            self._show_step()

    def copy_result(self):
        self.clipboard_clear()
        self.clipboard_append(self.result_var.get())

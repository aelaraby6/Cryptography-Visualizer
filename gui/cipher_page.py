import tkinter as tk
from tkinter import ttk

from core.utils import format_table


class CipherPage(ttk.Frame):
    def __init__(self, parent, cipher, on_back):
        super().__init__(parent)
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
        header = ttk.Frame(self)
        header.pack(fill="x", padx=20, pady=(20, 10))
        ttk.Button(header, text="< Back", command=self.on_back).pack(side="left")
        ttk.Label(
            header,
            text=self.cipher.name,
            font=("Arial", 22, "bold"),
        ).pack(side="left", expand=True)

        body = ttk.Frame(self)
        body.pack(fill="both", expand=True, padx=20)

        ttk.Label(body, text=f"Key: {self.cipher.key_help}").pack(anchor="w")

        text_row = ttk.Frame(body)
        text_row.pack(fill="x", pady=(10, 5))
        ttk.Label(text_row, text="Text:").pack(side="left")
        self.text_entry = ttk.Entry(text_row, textvariable=self.text_var)
        self.text_entry.pack(side="left", fill="x", expand=True, padx=(6, 0))

        key_row = ttk.Frame(body)
        key_row.pack(fill="x", pady=5)
        ttk.Label(key_row, text="Key:").pack(side="left")
        self.key_entry = ttk.Entry(key_row, textvariable=self.key_var, width=30)
        self.key_entry.pack(side="left", padx=(6, 12))
        ttk.Label(key_row, text=f"Example: {self.cipher.key_example}").pack(side="left")

        buttons = ttk.Frame(body)
        buttons.pack(fill="x", pady=(10, 4))
        self.action_button = ttk.Button(
            buttons,
            text=self.cipher.encrypt_label,
            command=self.encrypt,
        )
        self.action_button.pack(side="left")
        self.decrypt_button = ttk.Button(
            buttons,
            text="Decrypt",
            command=self.decrypt,
        )
        if self.cipher.can_decrypt:
            self.decrypt_button.pack(side="left", padx=(8, 0))

        self.error_label = ttk.Label(
            body,
            textvariable=self.error_var,
            foreground="red",
        )
        self.error_label.pack(anchor="w", pady=(0, 5))

        result_row = ttk.Frame(body)
        result_row.pack(fill="x", pady=5)
        ttk.Label(result_row, text="Result:").pack(side="left")
        self.result_entry = ttk.Entry(result_row, textvariable=self.result_var)
        self.result_entry.pack(side="left", fill="x", expand=True, padx=(6, 6))
        ttk.Button(result_row, text="Copy", command=self.copy_result).pack(side="left")

        steps_header = ttk.Frame(body)
        steps_header.pack(fill="x", pady=(12, 4))
        ttk.Label(steps_header, text="Steps", font=("Arial", 12, "bold")).pack(side="left")
        ttk.Label(
            steps_header,
            textvariable=self.step_counter_var,
        ).pack(side="right")

        self.step_text = tk.Text(
            body,
            height=12,
            wrap="word",
            font=("Courier", 11),
            state="disabled",
            relief="solid",
            borderwidth=1,
        )
        self.step_text.pack(fill="both", expand=True)

        nav = ttk.Frame(body)
        nav.pack(fill="x", pady=(8, 20))
        self.prev_button = ttk.Button(nav, text="< Prev", command=self.previous_step)
        self.prev_button.pack(side="left")
        self.next_button = ttk.Button(nav, text="Next >", command=self.next_step)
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

        self.prev_button.configure(
            state="normal" if self.step_index > 0 else "disabled"
        )
        self.next_button.configure(
            state="normal"
            if self.steps and self.step_index < len(self.steps) - 1
            else "disabled"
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

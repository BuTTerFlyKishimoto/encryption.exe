import tkinter as tk
from tkinter import ttk, messagebox
import cryptolib


LANG = {
    "ru": {
        "title": "BuTTerFlyCrypt - текстовый шифратор",
        "algorithm": "Алгоритм шифрования:",
        "input": "Исходный текст:",
        "password": "Пароль:",
        "encrypt": "🔒 Зашифровать",
        "decrypt": "🔓 Расшифровать",
        "result": "Результат:",
        "lang": "Язык:",
        "error": "Ошибка",
        "password_required": "Для этого алгоритма нужен пароль.",
    },
    "en": {
        "title": "BuTTerFlyCrypt - Text Encryptor",
        "algorithm": "Encryption algorithm:",
        "input": "Input text:",
        "password": "Password:",
        "encrypt": "🔒 Encrypt",
        "decrypt": "🔓 Decrypt",
        "result": "Output:",
        "lang": "Language:",
        "error": "Error",
        "password_required": "Password is required for this algorithm.",
    }
}


class CryptoBoxApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.current_lang = "ru"
        self.root.geometry("700x580")

        main = ttk.Frame(root, padding=10)
        main.pack(fill="both", expand=True)

        # ==== ЯЗЫК ====
        lang_frame = ttk.Frame(main)
        lang_frame.pack(fill="x")

        self.lang_label = ttk.Label(lang_frame, text="Язык:")
        self.lang_label.pack(side="left")

        self.lang_var = tk.StringVar(value="RU")
        self.lang_menu = ttk.Combobox(
            lang_frame, textvariable=self.lang_var, values=["RU", "EN"], width=5, state="readonly"
        )
        self.lang_menu.pack(side="left", padx=5)
        self.lang_menu.bind("<<ComboboxSelected>>", self.change_language)

        # ==== АЛГОРИТМ ====
        self.algo_label = ttk.Label(main, text="Алгоритм шифрования:")
        self.algo_label.pack(anchor="w")

        self.selected_algo = tk.StringVar()
        self.algo_menu = ttk.Combobox(
            main,
            textvariable=self.selected_algo,
            values=["AES-256", "XOR", "Caesar", "ROT13", "Base64", "SHA-256 (hash)"],
            state="readonly",
        )
        self.algo_menu.current(0)
        self.algo_menu.pack(fill="x", pady=(0, 10))
        self.algo_menu.bind("<<ComboboxSelected>>", self.on_algo_change)

        # ==== ВВОД ====
        self.lbl_input = ttk.Label(main, text="Исходный текст:")
        self.lbl_input.pack(anchor="w")

        self.txt_input = tk.Text(main, height=8, wrap="word")
        self.txt_input.pack(fill="both", expand=True, pady=(0, 10))

        # ==== ПАРОЛЬ ====
        pw = ttk.Frame(main)
        pw.pack(fill="x", pady=(0, 10))

        self.lbl_password = ttk.Label(pw, text="Пароль:")
        self.lbl_password.pack(side="left")

        self.entry_password = ttk.Entry(pw, show="*")
        self.entry_password.pack(side="left", fill="x", expand=True, padx=5)

        # ==== КНОПКИ ====
        btns = ttk.Frame(main)
        btns.pack(fill="x", pady=(0, 10))

        self.btn_encrypt = ttk.Button(btns, text="🔒 Зашифровать", command=self.on_encrypt)
        self.btn_encrypt.pack(side="left", expand=True, fill="x", padx=(0, 5))

        self.btn_decrypt = ttk.Button(btns, text="🔓 Расшифровать", command=self.on_decrypt)
        self.btn_decrypt.pack(side="left", expand=True, fill="x", padx=(5, 0))

        # ==== РЕЗУЛЬТАТ ====
        self.lbl_output = ttk.Label(main, text="Результат:")
        self.lbl_output.pack(anchor="w")

        self.txt_output = tk.Text(main, height=8, wrap="word")
        self.txt_output.pack(fill="both", expand=True)

        # ==== ГОРЯЧИЕ КЛАВИШИ (фикс раскладки) ====
        self.bind_global_hotkeys()

        # ==== Контекстное меню ====
        self.add_context_menu(self.txt_input)
        self.add_context_menu(self.txt_output)

        self.update_titles()
        self.on_algo_change(None)

    # ============================================================
    # GLOBAL HOTKEY FIX — работает при любой раскладке
    # ============================================================
    def bind_global_hotkeys(self):

        # Ловим ВСЕ Ctrl+KeyPress события на Text
        self.root.bind_class("Text", "<Control-KeyPress>", self._fix_ctrl)

    def _fix_ctrl(self, event):
        """Исправление хоткеев под русскую раскладку"""

        # print(event.keycode)  ← можно включить для отладки

        # A
        if event.keycode == 65:
            event.widget.tag_add("sel", "1.0", "end")
            return "break"

        # C
        if event.keycode == 67:
            event.widget.event_generate("<<Copy>>")
            return "break"

        # V
        if event.keycode == 86:
            event.widget.event_generate("<<Paste>>")
            return "break"

        # X
        if event.keycode == 88:
            event.widget.event_generate("<<Cut>>")
            return "break"

        return None

    # ============================================================
    # LANGUAGE
    # ============================================================
    def change_language(self, event):
        self.current_lang = "ru" if self.lang_var.get() == "RU" else "en"
        self.update_titles()

    def update_titles(self):
        L = LANG[self.current_lang]

        self.root.title(L["title"])
        self.lang_label.config(text=L["lang"])
        self.algo_label.config(text=L["algorithm"])
        self.lbl_input.config(text=L["input"])
        self.lbl_password.config(text=L["password"])
        self.btn_encrypt.config(text=L["encrypt"])
        self.btn_decrypt.config(text=L["decrypt"])
        self.lbl_output.config(text=L["result"])

    # ============================================================
    # CONTEXT MENU
    # ============================================================
    def add_context_menu(self, widget):
        menu = tk.Menu(widget, tearoff=0)
        menu.add_command(label="Copy", command=lambda: widget.event_generate("<<Copy>>"))
        menu.add_command(label="Paste", command=lambda: widget.event_generate("<<Paste>>"))
        menu.add_command(label="Cut", command=lambda: widget.event_generate("<<Cut>>"))
        menu.add_separator()
        menu.add_command(label="Select All", command=lambda: self._fix_ctrl(type("Event", (), {"widget": widget, "keycode": 65})()))
        widget.bind("<Button-3>", lambda e: menu.tk_popup(e.x_root, e.y_root))

    # ============================================================
    # ALGO CHANGE
    # ============================================================
    def on_algo_change(self, event):
        algo = self.selected_algo.get()

        if algo == "SHA-256 (hash)":
            self.btn_decrypt.config(state="disabled")
            self.entry_password.config(state="disabled")

        elif algo in ("ROT13", "Caesar", "Base64"):
            self.btn_decrypt.config(state="normal")
            self.entry_password.config(state="disabled")

        else:
            self.btn_decrypt.config(state="normal")
            self.entry_password.config(state="normal")

    # ============================================================
    # ENCRYPT / DECRYPT
    # ============================================================
    def on_encrypt(self):
        text = self.txt_input.get("1.0", "end").strip()
        password = self.entry_password.get()
        algo = self.selected_algo.get()

        try:
            if algo in ("AES-256", "XOR") and not password:
                messagebox.showerror(LANG[self.current_lang]["error"],
                                     LANG[self.current_lang]["password_required"])
                return

            if algo == "AES-256":
                res = cryptolib.aes_encrypt(text, password)
            elif algo == "XOR":
                res = cryptolib.xor_encrypt(text, password)
            elif algo == "Caesar":
                res = cryptolib.caesar_encrypt(text)
            elif algo == "ROT13":
                res = cryptolib.rot13(text)
            elif algo == "Base64":
                res = cryptolib.base64_encode(text)
            elif algo == "SHA-256 (hash)":
                res = cryptolib.sha256_hash(text)
            else:
                raise ValueError("Unknown algorithm.")

            self.txt_output.delete("1.0", "end")
            self.txt_output.insert("end", res)

        except Exception as e:
            messagebox.showerror("Error", str(e))

    def on_decrypt(self):
        text = self.txt_input.get("1.0", "end").strip()
        password = self.entry_password.get()
        algo = self.selected_algo.get()

        try:
            if algo in ("AES-256", "XOR") and not password:
                messagebox.showerror(LANG[self.current_lang]["error"],
                                     LANG[self.current_lang]["password_required"])
                return

            if algo == "AES-256":
                res = cryptolib.aes_decrypt(text, password)
            elif algo == "XOR":
                res = cryptolib.xor_decrypt(text, password)
            elif algo == "Caesar":
                res = cryptolib.caesar_decrypt(text)
            elif algo == "ROT13":
                res = cryptolib.rot13(text)
            elif algo == "Base64":
                res = cryptolib.base64_decode(text)
            else:
                raise ValueError("Этот алгоритм нельзя расшифровать.")

            self.txt_output.delete("1.0", "end")
            self.txt_output.insert("end", res)

        except Exception as e:
            messagebox.showerror("Error", str(e))


def main():
    root = tk.Tk()
    CryptoBoxApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()

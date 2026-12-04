import threading
import customtkinter as ctk
from api_client import ApiError
from theme import get_palette


class BaseAuthView(ctk.CTkScrollableFrame):
    def __init__(self, master, app):
        self.app = app
        self.palette = get_palette(app.client.theme)
        super().__init__(master, fg_color=self.palette["bg_main"], corner_radius=0)

        self.wrapper = ctk.CTkFrame(self, fg_color="transparent")
        self.wrapper.pack(fill="both", expand=True, padx=24, pady=36)

        self.card = ctk.CTkFrame(
            self.wrapper,
            width=440,
            fg_color=self.palette["bg_card"],
            border_color=self.palette["border_subtle"],
            border_width=1,
            corner_radius=18
        )
        self.card.pack(anchor="center")

        self.inner = ctk.CTkFrame(self.card, fg_color="transparent")
        self.inner.pack(fill="both", expand=True, padx=30, pady=28)

    def _build_server_box(self):
        p = self.palette
        srv_frame = ctk.CTkFrame(self.inner, fg_color="transparent")
        srv_frame.pack(fill="x", pady=(0, 14))

        ctk.CTkLabel(
            srv_frame,
            text="Адреса сервера Django (спільна БД)",
            font=ctk.CTkFont(family="Inter", size=11, weight="bold"),
            text_color=p["text_muted"]
        ).pack(anchor="w", pady=(0, 4))

        self.server_entry = ctk.CTkEntry(
            srv_frame,
            height=34,
            font=ctk.CTkFont(family="Consolas", size=12),
            fg_color=p["bg_input"],
            border_color=p["border_subtle"],
            text_color=p["text_secondary"]
        )
        self.server_entry.insert(0, self.app.client.server_url)
        self.server_entry.pack(fill="x")


class RegisterView(BaseAuthView):
    def __init__(self, master, app):
        super().__init__(master, app)
        p = self.palette

        icon = ctk.CTkFrame(self.inner, width=42, height=42, fg_color=p["blue_bg"], corner_radius=11)
        icon.pack(anchor="w", pady=(0, 14))
        icon.pack_propagate(False)
        ctk.CTkLabel(icon, text="+", font=ctk.CTkFont(size=22, weight="bold"), text_color=p["blue_text"]).place(relx=0.5, rely=0.5, anchor="center")

        ctk.CTkLabel(
            self.inner,
            text="Створення акаунта",
            font=ctk.CTkFont(family="Inter", size=22, weight="bold"),
            text_color=p["text_primary"]
        ).pack(anchor="w", pady=(0, 4))

        ctk.CTkLabel(
            self.inner,
            text="Вкажіть ім'я, пошту та пароль — ми надішлемо 6-значний код підтвердження на вашу пошту.",
            font=ctk.CTkFont(family="Inter", size=13),
            text_color=p["text_secondary"],
            wraplength=370,
            justify="left"
        ).pack(anchor="w", pady=(0, 18))

        self.error_lbl = ctk.CTkLabel(
            self.inner,
            text="",
            font=ctk.CTkFont(family="Inter", size=12),
            text_color=p["red"],
            wraplength=370,
            justify="left"
        )

        # Name
        ctk.CTkLabel(self.inner, text="Ваше ім'я", font=ctk.CTkFont(size=12, weight="bold"), text_color=p["text_primary"]).pack(anchor="w", pady=(0, 5))
        self.name_entry = ctk.CTkEntry(
            self.inner, placeholder_text="Наприклад: Олександр", height=40,
            fg_color=p["bg_input"], border_color=p["border_subtle"], text_color=p["text_primary"]
        )
        self.name_entry.pack(fill="x", pady=(0, 14))

        # Email
        ctk.CTkLabel(self.inner, text="Електронна пошта", font=ctk.CTkFont(size=12, weight="bold"), text_color=p["text_primary"]).pack(anchor="w", pady=(0, 5))
        self.email_entry = ctk.CTkEntry(
            self.inner, placeholder_text="name@company.ua", height=40,
            fg_color=p["bg_input"], border_color=p["border_subtle"], text_color=p["text_primary"]
        )
        self.email_entry.pack(fill="x", pady=(0, 14))

        # Password
        ctk.CTkLabel(self.inner, text="Пароль", font=ctk.CTkFont(size=12, weight="bold"), text_color=p["text_primary"]).pack(anchor="w", pady=(0, 5))
        self.pass_entry = ctk.CTkEntry(
            self.inner, placeholder_text="Мінімум 6 символів", show="•", height=40,
            fg_color=p["bg_input"], border_color=p["border_subtle"], text_color=p["text_primary"]
        )
        self.pass_entry.pack(fill="x", pady=(0, 16))

        self._build_server_box()

        self.submit_btn = ctk.CTkButton(
            self.inner,
            text="Отримати код підтвердження",
            font=ctk.CTkFont(family="Inter", size=14, weight="bold"),
            fg_color=p["blue"],
            hover_color=p["blue_hover"],
            height=42,
            corner_radius=10,
            command=self._on_submit
        )
        self.submit_btn.pack(fill="x", pady=(4, 16))

        footer = ctk.CTkFrame(self.inner, fg_color="transparent")
        footer.pack()
        ctk.CTkLabel(footer, text="Вже маєте акаунт?", font=ctk.CTkFont(size=12), text_color=p["text_secondary"]).pack(side="left", padx=(0, 6))
        ctk.CTkButton(
            footer, text="Увійти", width=50, height=24, fg_color="transparent",
            hover_color=p["bg_elevated"], text_color=p["blue_text"], font=ctk.CTkFont(size=12, weight="bold"),
            command=lambda: self.app.show_view("login")
        ).pack(side="left")

    def _on_submit(self):
        name = self.name_entry.get().strip()
        email = self.email_entry.get().strip()
        password = self.pass_entry.get()
        self.app.client.set_server_url(self.server_entry.get())

        if not name or not email or not password:
            self._show_error("Заповніть усі поля форми.")
            return

        self.submit_btn.configure(state="disabled", text="Відправка коду...")
        self.error_lbl.pack_forget()

        def worker():
            try:
                res = self.app.client.register(name, email, password)
                self.after(0, lambda: self._on_success(res))
            except ApiError as exc:
                self.after(0, lambda: self._on_fail(str(exc)))

        threading.Thread(target=worker, daemon=True).start()

    def _show_error(self, msg: str):
        self.error_lbl.configure(text=msg)
        self.error_lbl.pack(anchor="w", pady=(0, 12))

    def _on_fail(self, msg: str):
        self.submit_btn.configure(state="normal", text="Отримати код підтвердження")
        self._show_error(msg)

    def _on_success(self, res: dict):
        self.app.show_toast(f"Код підтвердження надіслано на {res['email']}.", "info")
        self.app.show_view("verify", verification_data=res)


class LoginView(BaseAuthView):
    def __init__(self, master, app):
        super().__init__(master, app)
        p = self.palette

        icon = ctk.CTkFrame(self.inner, width=42, height=42, fg_color=p["blue_bg"], corner_radius=11)
        icon.pack(anchor="w", pady=(0, 14))
        icon.pack_propagate(False)
        ctk.CTkLabel(icon, text="🔒", font=ctk.CTkFont(size=18), text_color=p["blue_text"]).place(relx=0.5, rely=0.5, anchor="center")

        ctk.CTkLabel(
            self.inner,
            text="Вхід у систему",
            font=ctk.CTkFont(family="Inter", size=22, weight="bold"),
            text_color=p["text_primary"]
        ).pack(anchor="w", pady=(0, 4))

        ctk.CTkLabel(
            self.inner,
            text="Введіть пошту та пароль. Після перевірки ми надішлемо 6-значний код підтвердження на вашу пошту.",
            font=ctk.CTkFont(family="Inter", size=13),
            text_color=p["text_secondary"],
            wraplength=370,
            justify="left"
        ).pack(anchor="w", pady=(0, 18))

        self.error_lbl = ctk.CTkLabel(
            self.inner,
            text="",
            font=ctk.CTkFont(family="Inter", size=12),
            text_color=p["red"],
            wraplength=370,
            justify="left"
        )

        # Email
        ctk.CTkLabel(self.inner, text="Електронна пошта", font=ctk.CTkFont(size=12, weight="bold"), text_color=p["text_primary"]).pack(anchor="w", pady=(0, 5))
        self.email_entry = ctk.CTkEntry(
            self.inner, placeholder_text="name@company.ua", height=40,
            fg_color=p["bg_input"], border_color=p["border_subtle"], text_color=p["text_primary"]
        )
        self.email_entry.pack(fill="x", pady=(0, 14))

        # Password
        ctk.CTkLabel(self.inner, text="Пароль", font=ctk.CTkFont(size=12, weight="bold"), text_color=p["text_primary"]).pack(anchor="w", pady=(0, 5))
        self.pass_entry = ctk.CTkEntry(
            self.inner, placeholder_text="Введіть пароль", show="•", height=40,
            fg_color=p["bg_input"], border_color=p["border_subtle"], text_color=p["text_primary"]
        )
        self.pass_entry.pack(fill="x", pady=(0, 16))
        self.pass_entry.bind("<Return>", lambda _e: self._on_submit())

        self._build_server_box()

        self.submit_btn = ctk.CTkButton(
            self.inner,
            text="Продовжити",
            font=ctk.CTkFont(family="Inter", size=14, weight="bold"),
            fg_color=p["blue"],
            hover_color=p["blue_hover"],
            height=42,
            corner_radius=10,
            command=self._on_submit
        )
        self.submit_btn.pack(fill="x", pady=(4, 16))

        footer = ctk.CTkFrame(self.inner, fg_color="transparent")
        footer.pack()
        ctk.CTkLabel(footer, text="Ще не зареєстровані?", font=ctk.CTkFont(size=12), text_color=p["text_secondary"]).pack(side="left", padx=(0, 6))
        ctk.CTkButton(
            footer, text="Створити акаунт", width=90, height=24, fg_color="transparent",
            hover_color=p["bg_elevated"], text_color=p["blue_text"], font=ctk.CTkFont(size=12, weight="bold"),
            command=lambda: self.app.show_view("register")
        ).pack(side="left")

    def _on_submit(self):
        email = self.email_entry.get().strip()
        password = self.pass_entry.get()
        self.app.client.set_server_url(self.server_entry.get())

        if not email or not password:
            self._show_error("Введіть пошту та пароль.")
            return

        self.submit_btn.configure(state="disabled", text="Перевірка даних...")
        self.error_lbl.pack_forget()

        def worker():
            try:
                res = self.app.client.login(email, password)
                self.after(0, lambda: self._on_success(res))
            except ApiError as exc:
                self.after(0, lambda: self._on_fail(str(exc)))

        threading.Thread(target=worker, daemon=True).start()

    def _show_error(self, msg: str):
        self.error_lbl.configure(text=msg)
        self.error_lbl.pack(anchor="w", pady=(0, 12))

    def _on_fail(self, msg: str):
        self.submit_btn.configure(state="normal", text="Продовжити")
        self._show_error(msg)

    def _on_success(self, res: dict):
        self.app.show_toast(f"Код для входу надіслано на {res['email']}.", "info")
        self.app.show_view("verify", verification_data=res)


class VerifyView(BaseAuthView):
    def __init__(self, master, app, verification_data: dict):
        super().__init__(master, app)
        self.verification_data = verification_data
        p = self.palette

        icon = ctk.CTkFrame(self.inner, width=42, height=42, fg_color=p["green_bg"], corner_radius=11)
        icon.pack(anchor="w", pady=(0, 14))
        icon.pack_propagate(False)
        ctk.CTkLabel(icon, text="✉", font=ctk.CTkFont(size=18), text_color=p["green"]).place(relx=0.5, rely=0.5, anchor="center")

        ctk.CTkLabel(
            self.inner,
            text="Підтвердження пошти",
            font=ctk.CTkFont(family="Inter", size=22, weight="bold"),
            text_color=p["text_primary"]
        ).pack(anchor="w", pady=(0, 4))

        ctk.CTkLabel(
            self.inner,
            text=f"Ми надіслали 6-значний код підтвердження на адресу:\n{verification_data.get('email', '')}",
            font=ctk.CTkFont(family="Inter", size=13),
            text_color=p["text_secondary"],
            wraplength=370,
            justify="left"
        ).pack(anchor="w", pady=(0, 14))

        if verification_data.get("is_console_email"):
            hint = ctk.CTkFrame(
                self.inner,
                fg_color=p["amber_bg"],
                border_color=p["amber_border"],
                border_width=1,
                corner_radius=10
            )
            hint.pack(fill="x", pady=(0, 14))
            ctk.CTkLabel(
                hint,
                text="Локальний режим: код підтвердження виведено у термінал сервера Django (runserver).",
                font=ctk.CTkFont(family="Inter", size=12),
                text_color=p["amber"],
                wraplength=350,
                justify="left"
            ).pack(padx=12, pady=10)

        self.error_lbl = ctk.CTkLabel(
            self.inner,
            text="",
            font=ctk.CTkFont(family="Inter", size=12),
            text_color=p["red"],
            wraplength=370,
            justify="left"
        )

        ctk.CTkLabel(self.inner, text="Код підтвердження з пошти", font=ctk.CTkFont(size=12, weight="bold"), text_color=p["text_primary"]).pack(anchor="w", pady=(0, 6))
        self.code_entry = ctk.CTkEntry(
            self.inner,
            placeholder_text="000000",
            height=48,
            justify="center",
            font=ctk.CTkFont(family="Consolas", size=22, weight="bold"),
            fg_color=p["bg_input"],
            border_color=p["border_subtle"],
            text_color=p["text_primary"]
        )
        self.code_entry.pack(fill="x", pady=(0, 16))
        self.code_entry.focus()
        self.code_entry.bind("<Return>", lambda _e: self._on_verify())

        btn_text = (
            "Підтвердити та створити акаунт"
            if verification_data.get("purpose") == "register"
            else "Підтвердити вхід"
        )
        self.submit_btn = ctk.CTkButton(
            self.inner,
            text=btn_text,
            font=ctk.CTkFont(family="Inter", size=14, weight="bold"),
            fg_color=p["blue"],
            hover_color=p["blue_hover"],
            height=42,
            corner_radius=10,
            command=self._on_verify
        )
        self.submit_btn.pack(fill="x", pady=(0, 14))

        resend_row = ctk.CTkFrame(self.inner, fg_color="transparent")
        resend_row.pack()
        ctk.CTkLabel(resend_row, text="Не отримали код?", font=ctk.CTkFont(size=12), text_color=p["text_secondary"]).pack(side="left", padx=(0, 6))
        self.resend_btn = ctk.CTkButton(
            resend_row,
            text="Надіслати повторно",
            width=110,
            height=24,
            fg_color="transparent",
            hover_color=p["bg_elevated"],
            text_color=p["blue_text"],
            font=ctk.CTkFont(size=12, weight="bold"),
            command=self._on_resend
        )
        self.resend_btn.pack(side="left")

    def _on_verify(self):
        code = self.code_entry.get().strip()
        if len(code) != 6 or not code.isdigit():
            self._show_error("Введіть рівно 6 цифр коду з листа.")
            return

        self.submit_btn.configure(state="disabled", text="Перевірка коду...")
        self.error_lbl.pack_forget()

        def worker():
            try:
                res = self.app.client.verify_code(self.verification_data["verification_id"], code)
                self.after(0, lambda: self._on_verified(res))
            except ApiError as exc:
                self.after(0, lambda: self._on_fail(str(exc)))

        threading.Thread(target=worker, daemon=True).start()

    def _show_error(self, msg: str):
        self.error_lbl.configure(text=msg)
        self.error_lbl.pack(anchor="w", pady=(0, 12))

    def _on_fail(self, msg: str):
        btn_text = (
            "Підтвердити та створити акаунт"
            if self.verification_data.get("purpose") == "register"
            else "Підтвердити вхід"
        )
        self.submit_btn.configure(state="normal", text=btn_text)
        self._show_error(msg)

    def _on_verified(self, res: dict):
        user_name = res.get("user", {}).get("name", "")
        self.app.refresh_navbar()
        self.app.show_toast(f"Вітаємо, {user_name}! Вхід виконано.", "success")
        self.app.show_view("dashboard")

    def _on_resend(self):
        self.resend_btn.configure(state="disabled", text="Надсилаємо...")

        def worker():
            try:
                res = self.app.client.resend_code(self.verification_data["verification_id"])
                self.after(0, lambda: self._on_resent(res))
            except ApiError as exc:
                self.after(0, lambda: self._on_resend_fail(str(exc)))

        threading.Thread(target=worker, daemon=True).start()

    def _on_resent(self, res: dict):
        self.verification_data["verification_id"] = res["verification_id"]
        self.resend_btn.configure(state="normal", text="Надіслати повторно")
        self.app.show_toast(f"Новий 6-значний код надіслано на {res['email']}.", "success")

    def _on_resend_fail(self, msg: str):
        self.resend_btn.configure(state="normal", text="Надіслати повторно")
        self._show_error(msg)

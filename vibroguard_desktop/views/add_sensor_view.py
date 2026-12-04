import random
import threading
import customtkinter as ctk
from api_client import ApiError
from theme import get_palette


class AddSensorView(ctk.CTkScrollableFrame):
    def __init__(self, master, app):
        self.app = app
        self.palette = get_palette(app.client.theme)
        super().__init__(master, fg_color=self.palette["bg_main"], corner_radius=0)

        self._build_ui()

    def _build_ui(self):
        p = self.palette
        wrapper = ctk.CTkFrame(self, fg_color="transparent")
        wrapper.pack(fill="both", expand=True, padx=24, pady=28)

        top_nav = ctk.CTkFrame(wrapper, width=580, fg_color="transparent")
        top_nav.pack(anchor="center", pady=(0, 14))
        ctk.CTkButton(
            top_nav,
            text="← Назад до моїх датчиків",
            fg_color="transparent",
            hover_color=p["bg_elevated"],
            text_color=p["text_secondary"],
            font=ctk.CTkFont(family="Inter", size=13, weight="bold"),
            command=lambda: self.app.show_view("dashboard")
        ).pack(side="left")

        card = ctk.CTkFrame(
            wrapper,
            width=580,
            fg_color=p["bg_card"],
            border_color=p["border_subtle"],
            border_width=1,
            corner_radius=18
        )
        card.pack(anchor="center")

        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(fill="both", expand=True, padx=30, pady=28)

        icon = ctk.CTkFrame(inner, width=42, height=42, fg_color=p["blue_bg"], corner_radius=11)
        icon.pack(anchor="w", pady=(0, 14))
        icon.pack_propagate(False)
        ctk.CTkLabel(icon, text="+", font=ctk.CTkFont(size=22, weight="bold"), text_color=p["blue_text"]).place(relx=0.5, rely=0.5, anchor="center")

        ctk.CTkLabel(
            inner,
            text="Додати новий датчик",
            font=ctk.CTkFont(family="Inter", size=22, weight="bold"),
            text_color=p["text_primary"]
        ).pack(anchor="w", pady=(0, 4))

        ctk.CTkLabel(
            inner,
            text="Прив'яжіть промисловий датчик до вашого акаунта за серійним номером на корпусі пристрою.",
            font=ctk.CTkFont(family="Inter", size=13),
            text_color=p["text_secondary"],
            wraplength=510,
            justify="left"
        ).pack(anchor="w", pady=(0, 18))

        self.error_lbl = ctk.CTkLabel(
            inner,
            text="",
            font=ctk.CTkFont(family="Inter", size=12),
            text_color=p["red"],
            wraplength=510,
            justify="left"
        )

        # Name
        ctk.CTkLabel(inner, text="Назва датчика", font=ctk.CTkFont(size=12, weight="bold"), text_color=p["text_primary"]).pack(anchor="w", pady=(0, 5))
        self.name_entry = ctk.CTkEntry(
            inner,
            placeholder_text="Наприклад: Motor 01 — Насосна станція",
            height=40,
            fg_color=p["bg_input"],
            border_color=p["border_subtle"],
            text_color=p["text_primary"]
        )
        self.name_entry.pack(fill="x", pady=(0, 14))

        # Serial Number + Generate button
        sn_header = ctk.CTkFrame(inner, fg_color="transparent")
        sn_header.pack(fill="x", pady=(0, 5))
        ctk.CTkLabel(sn_header, text="Серійний номер пристрою (S/N)", font=ctk.CTkFont(size=12, weight="bold"), text_color=p["text_primary"]).pack(side="left")
        ctk.CTkButton(
            sn_header,
            text="Згенерувати S/N",
            width=110,
            height=24,
            fg_color="transparent",
            hover_color=p["bg_elevated"],
            text_color=p["blue_text"],
            font=ctk.CTkFont(size=12, weight="bold"),
            command=self._generate_sn
        ).pack(side="right")

        self.sn_entry = ctk.CTkEntry(
            inner,
            height=40,
            font=ctk.CTkFont(family="Consolas", size=14, weight="bold"),
            fg_color=p["bg_input"],
            border_color=p["border_subtle"],
            text_color=p["text_primary"]
        )
        self.sn_entry.insert(0, f"SNS-2026-{random.randint(100, 999)}")
        self.sn_entry.pack(fill="x", pady=(0, 4))

        ctk.CTkLabel(
            inner,
            text="Унікальний ідентифікатор, за яким плата датчика передаватиме дані на сервер.",
            font=ctk.CTkFont(size=11),
            text_color=p["text_muted"]
        ).pack(anchor="w", pady=(0, 14))

        # Location
        ctk.CTkLabel(inner, text="Обладнання / Лінія встановлення", font=ctk.CTkFont(size=12, weight="bold"), text_color=p["text_primary"]).pack(anchor="w", pady=(0, 5))
        self.loc_entry = ctk.CTkEntry(
            inner,
            placeholder_text="Наприклад: Лінія А · Конвеєр 02",
            height=40,
            fg_color=p["bg_input"],
            border_color=p["border_subtle"],
            text_color=p["text_primary"]
        )
        self.loc_entry.insert(0, "Лінія А · Промисловий вузол")
        self.loc_entry.pack(fill="x", pady=(0, 14))

        # Two thresholds row
        thresh_row = ctk.CTkFrame(inner, fg_color="transparent")
        thresh_row.pack(fill="x", pady=(0, 14))
        thresh_row.grid_columnconfigure(0, weight=1, uniform="th")
        thresh_row.grid_columnconfigure(1, weight=1, uniform="th")

        w_col = ctk.CTkFrame(thresh_row, fg_color="transparent")
        w_col.grid(row=0, column=0, sticky="ew", padx=(0, 8))
        ctk.CTkLabel(w_col, text="Поріг попередження (мм/с)", font=ctk.CTkFont(size=12, weight="bold"), text_color=p["text_primary"]).pack(anchor="w", pady=(0, 5))
        self.warn_entry = ctk.CTkEntry(w_col, height=40, fg_color=p["bg_input"], border_color=p["border_subtle"], text_color=p["text_primary"])
        self.warn_entry.insert(0, "4.5")
        self.warn_entry.pack(fill="x")

        c_col = ctk.CTkFrame(thresh_row, fg_color="transparent")
        c_col.grid(row=0, column=1, sticky="ew", padx=(8, 0))
        ctk.CTkLabel(c_col, text="Аварійний поріг (мм/с)", font=ctk.CTkFont(size=12, weight="bold"), text_color=p["text_primary"]).pack(anchor="w", pady=(0, 5))
        self.crit_entry = ctk.CTkEntry(c_col, height=40, fg_color=p["bg_input"], border_color=p["border_subtle"], text_color=p["text_primary"])
        self.crit_entry.insert(0, "7.1")
        self.crit_entry.pack(fill="x")

        # Demo data checkbox
        self.demo_var = ctk.BooleanVar(value=True)
        ctk.CTkCheckBox(
            inner,
            text="Згенерувати початкові тестові показники (для перевірки інтерфейсу до підключення плати)",
            variable=self.demo_var,
            font=ctk.CTkFont(family="Inter", size=12),
            text_color=p["text_secondary"],
            fg_color=p["blue"],
            hover_color=p["blue_hover"]
        ).pack(anchor="w", pady=(4, 20))

        # Action buttons
        btns = ctk.CTkFrame(inner, fg_color="transparent")
        btns.pack(fill="x")

        ctk.CTkButton(
            btns,
            text="Скасувати",
            height=40,
            fg_color=p["bg_elevated"],
            hover_color=p["border_subtle"],
            text_color=p["text_primary"],
            border_color=p["border_subtle"],
            border_width=1,
            corner_radius=10,
            font=ctk.CTkFont(family="Inter", size=13, weight="bold"),
            command=lambda: self.app.show_view("dashboard")
        ).pack(side="left")

        self.save_btn = ctk.CTkButton(
            btns,
            text="Зберегти та підключити датчик",
            height=40,
            fg_color=p["blue"],
            hover_color=p["blue_hover"],
            corner_radius=10,
            font=ctk.CTkFont(family="Inter", size=13, weight="bold"),
            command=self._on_submit
        )
        self.save_btn.pack(side="right")

    def _generate_sn(self):
        num = random.randint(1000, 9999)
        chars = "ABCDEFGHJKLMNPQRSTUVWXYZ"
        suffix = random.choice(chars) + str(random.randint(1, 9))
        self.sn_entry.delete(0, "end")
        self.sn_entry.insert(0, f"SNS-2026-{num}-{suffix}")

    def _on_submit(self):
        name = self.name_entry.get().strip()
        sn = self.sn_entry.get().strip().upper()
        loc = self.loc_entry.get().strip()

        if not name or not sn:
            self._show_error("Вкажіть назву датчика та серійний номер.")
            return

        try:
            warn = float(self.warn_entry.get().replace(",", "."))
            crit = float(self.crit_entry.get().replace(",", "."))
        except ValueError:
            self._show_error("Пороги вібрації мають бути числами (наприклад, 4.5 та 7.1).")
            return

        self.save_btn.configure(state="disabled", text="Збереження...")
        self.error_lbl.pack_forget()

        def worker():
            try:
                res = self.app.client.add_sensor(name, sn, loc, warn, crit, self.demo_var.get())
                self.after(0, lambda: self._on_created(res))
            except ApiError as exc:
                self.after(0, lambda: self._on_fail(str(exc)))

        threading.Thread(target=worker, daemon=True).start()

    def _show_error(self, msg: str):
        self.error_lbl.configure(text=msg)
        self.error_lbl.pack(anchor="w", pady=(0, 12))

    def _on_fail(self, msg: str):
        self.save_btn.configure(state="normal", text="Зберегти та підключити датчик")
        self._show_error(msg)

    def _on_created(self, res: dict):
        sensor = res["sensor"]
        self.app.show_toast(f"Датчик «{sensor['name']}» ({sensor['serial_number']}) додано до спільної БД.", "success")
        self.app.show_view("detail", sensor_id=sensor["id"])

import customtkinter as ctk
from theme import get_palette
from ui_components import SparklineCanvas, StatusPill, VibrationProgressBar


class LandingView(ctk.CTkScrollableFrame):
    def __init__(self, master, app):
        self.app = app
        self.palette = get_palette(app.client.theme)
        super().__init__(master, fg_color=self.palette["bg_main"], corner_radius=0)

        self.current_cols = None
        self.build_ui()
        self.bind("<Configure>", self._on_resize)

    def build_ui(self):
        p = self.palette
        self.container = ctk.CTkFrame(self, fg_color="transparent")
        self.container.pack(fill="both", expand=True, padx=28, pady=24)

        # Hero grid container
        self.hero_frame = ctk.CTkFrame(self.container, fg_color="transparent")
        self.hero_frame.pack(fill="x", pady=(8, 28))

        # Left column: Copy
        self.copy_box = ctk.CTkFrame(self.hero_frame, fg_color="transparent")

        badge = ctk.CTkFrame(
            self.copy_box,
            fg_color=p["green_bg"],
            border_color=p["green_border"],
            border_width=1,
            corner_radius=999
        )
        badge.pack(anchor="w", pady=(0, 14))
        ctk.CTkLabel(
            badge,
            text="●  МОНІТОРИНГ ОБЛАДНАННЯ В РЕАЛЬНОМУ ЧАСІ",
            font=ctk.CTkFont(family="Inter", size=11, weight="bold"),
            text_color=p["green"]
        ).pack(padx=14, pady=5)

        ctk.CTkLabel(
            self.copy_box,
            text="Запобігайте аваріям двигунів\nдо їх зупинки",
            font=ctk.CTkFont(family="Inter", size=30, weight="bold"),
            text_color=p["text_primary"],
            justify="left",
            anchor="w"
        ).pack(fill="x", pady=(0, 12))

        ctk.CTkLabel(
            self.copy_box,
            text=(
                "Інтелектуальний IoT-модуль кріпиться на корпус обладнання та безперервно аналізує "
                "вібрацію (мм/с), напругу мережі (В) та акустичний шум (дБ), миттєво попереджаючи "
                "про знос підшипників чи перевантаження. Спільна база даних із веб-платформою."
            ),
            font=ctk.CTkFont(family="Inter", size=14),
            text_color=p["text_secondary"],
            wraplength=540,
            justify="left",
            anchor="w"
        ).pack(fill="x", pady=(0, 22))

        cta_row = ctk.CTkFrame(self.copy_box, fg_color="transparent")
        cta_row.pack(anchor="w", pady=(0, 24))

        if self.app.client.is_authenticated:
            ctk.CTkButton(
                cta_row,
                text="Перейти до моїх датчиків →",
                font=ctk.CTkFont(family="Inter", size=14, weight="bold"),
                fg_color=p["blue"],
                hover_color=p["blue_hover"],
                height=42,
                corner_radius=10,
                command=lambda: self.app.show_view("dashboard")
            ).pack(side="left", padx=(0, 12))

            ctk.CTkButton(
                cta_row,
                text="+ Додати датчик",
                font=ctk.CTkFont(family="Inter", size=14, weight="bold"),
                fg_color=p["bg_elevated"],
                hover_color=p["border_subtle"],
                text_color=p["text_primary"],
                border_color=p["border_subtle"],
                border_width=1,
                height=42,
                corner_radius=10,
                command=lambda: self.app.show_view("add_sensor")
            ).pack(side="left")
        else:
            ctk.CTkButton(
                cta_row,
                text="Почати роботу",
                font=ctk.CTkFont(family="Inter", size=14, weight="bold"),
                fg_color=p["blue"],
                hover_color=p["blue_hover"],
                height=42,
                corner_radius=10,
                command=lambda: self.app.show_view("register")
            ).pack(side="left", padx=(0, 12))

            ctk.CTkButton(
                cta_row,
                text="Увійти в систему",
                font=ctk.CTkFont(family="Inter", size=14, weight="bold"),
                fg_color=p["bg_elevated"],
                hover_color=p["border_subtle"],
                text_color=p["text_primary"],
                border_color=p["border_subtle"],
                border_width=1,
                height=42,
                corner_radius=10,
                command=lambda: self.app.show_view("login")
            ).pack(side="left")

        # KPI strip
        kpi_row = ctk.CTkFrame(self.copy_box, fg_color="transparent")
        kpi_row.pack(fill="x")
        for idx, (num, lbl) in enumerate([
            ("24/7", "Телеметрія в реальному часі"),
            ("3 в 1", "Вібрація, напруга та звук"),
            ("SYNC", "Спільна БД із сайтом"),
        ]):
            col = ctk.CTkFrame(kpi_row, fg_color="transparent")
            col.pack(side="left", padx=(0, 26))
            ctk.CTkLabel(
                col,
                text=num,
                font=ctk.CTkFont(family="Inter", size=20, weight="bold"),
                text_color=p["text_primary"]
            ).pack(anchor="w")
            ctk.CTkLabel(
                col,
                text=lbl,
                font=ctk.CTkFont(family="Inter", size=12),
                text_color=p["text_secondary"]
            ).pack(anchor="w")

        # Right column: Live UI Preview Cards
        self.preview_box = ctk.CTkFrame(self.hero_frame, fg_color="transparent")

        # Summary Preview Card
        sum_card = ctk.CTkFrame(
            self.preview_box,
            fg_color=p["bg_card"],
            border_color=p["border_subtle"],
            border_width=1,
            corner_radius=16
        )
        sum_card.pack(fill="x", pady=(0, 14))

        sum_inner = ctk.CTkFrame(sum_card, fg_color="transparent")
        sum_inner.pack(fill="x", padx=18, pady=16)

        stripe = ctk.CTkFrame(sum_inner, width=4, height=44, fg_color=p["amber"], corner_radius=2)
        stripe.pack(side="left", padx=(0, 14))

        head_txt = ctk.CTkFrame(sum_inner, fg_color="transparent")
        head_txt.pack(side="left", fill="x", expand=True)
        ctk.CTkLabel(
            head_txt,
            text="ЗАГАЛЬНИЙ СТАН ПІДПРИЄМСТВА",
            font=ctk.CTkFont(family="Inter", size=10, weight="bold"),
            text_color=p["text_secondary"]
        ).pack(anchor="w")
        ctk.CTkLabel(
            head_txt,
            text="Потребує уваги",
            font=ctk.CTkFont(family="Inter", size=18, weight="bold"),
            text_color=p["text_primary"]
        ).pack(anchor="w")

        stats_row = ctk.CTkFrame(sum_card, fg_color="transparent")
        stats_row.pack(fill="x", padx=18, pady=(0, 14))
        for val, lbl, color in [
            ("6", "Моторів онлайн", p["text_primary"]),
            ("1", "Аварія", p["red"]),
            ("2", "Попередження", p["amber"]),
        ]:
            sc = ctk.CTkFrame(stats_row, fg_color="transparent")
            sc.pack(side="left", expand=True, fill="x")
            ctk.CTkLabel(sc, text=val, font=ctk.CTkFont(size=20, weight="bold"), text_color=color).pack(anchor="w")
            ctk.CTkLabel(sc, text=lbl, font=ctk.CTkFont(size=11), text_color=p["text_secondary"]).pack(anchor="w")

        # Motor 01 Preview Card
        m_card = ctk.CTkFrame(
            self.preview_box,
            fg_color=p["bg_card"],
            border_color=p["green_border"],
            border_width=1,
            corner_radius=16
        )
        m_card.pack(fill="x")

        m_body = ctk.CTkFrame(m_card, fg_color="transparent")
        m_body.pack(fill="x", padx=18, pady=16)

        top_r = ctk.CTkFrame(m_body, fg_color="transparent")
        top_r.pack(fill="x", pady=(0, 10))
        ctk.CTkLabel(
            top_r,
            text="Motor 01  ·  Лінія А · Насосна станція",
            font=ctk.CTkFont(family="Inter", size=14, weight="bold"),
            text_color=p["text_primary"]
        ).pack(side="left")
        StatusPill(top_r, p, "normal", "Норма").pack(side="right")

        ctk.CTkLabel(
            m_body,
            text="ПОТОЧНА ВІБРАЦІЯ",
            font=ctk.CTkFont(family="Inter", size=10, weight="bold"),
            text_color=p["text_secondary"]
        ).pack(anchor="w")
        ctk.CTkLabel(
            m_body,
            text="2.4 мм/с",
            font=ctk.CTkFont(family="Inter", size=26, weight="bold"),
            text_color=p["green"]
        ).pack(anchor="w", pady=(2, 6))

        bar = VibrationProgressBar(m_body, p, 24.0, 45.0, "normal")
        bar.pack(fill="x", pady=(0, 12))

        bot_r = ctk.CTkFrame(m_body, fg_color="transparent")
        bot_r.pack(fill="x")
        ctk.CTkLabel(
            bot_r,
            text="Напруга: 222 В    ·    Звук: 54 дБ",
            font=ctk.CTkFont(family="Inter", size=12, weight="bold"),
            text_color=p["text_primary"]
        ).pack(side="left")
        SparklineCanvas(bot_r, p, "normal").pack(side="right")

        # Bottom 3 Features Section
        ctk.CTkLabel(
            self.container,
            text="Як працює система VibroGuard",
            font=ctk.CTkFont(family="Inter", size=20, weight="bold"),
            text_color=p["text_primary"]
        ).pack(anchor="w", pady=(6, 4))
        ctk.CTkLabel(
            self.container,
            text="Повний цикл контролю технічного стану від апаратного модуля до кабінету на ПК і в браузері",
            font=ctk.CTkFont(family="Inter", size=13),
            text_color=p["text_secondary"]
        ).pack(anchor="w", pady=(0, 16))

        self.features_frame = ctk.CTkFrame(self.container, fg_color="transparent")
        self.features_frame.pack(fill="x")

        self.feature_cards = []
        features_data = [
            (
                "Вібромоніторинг (мм/с)",
                "Фіксація віброшвидкості у реальному часі з автоматичним порівнянням із порогами попередження (4.5 мм/с) та аварії (7.1 мм/с).",
                p["green"], p["green_bg"]
            ),
            (
                "Контроль напруги (В)",
                "Відстеження стабільності живлення електродвигунів для виявлення просідань напруги, перекосу фаз та перевантажень.",
                p["amber"], p["amber_bg"]
            ),
            (
                "Акустичний аналіз (дБ)",
                "Виявлення сторонніх шумів, тертя чи кавітації насосів на ранніх стадіях ще до критичного нагріву вузла.",
                p["blue_text"], p["blue_bg"]
            ),
        ]
        for title, desc, fg, bg in features_data:
            card = ctk.CTkFrame(
                self.features_frame,
                fg_color=p["bg_card"],
                border_color=p["border_subtle"],
                border_width=1,
                corner_radius=14
            )
            inner = ctk.CTkFrame(card, fg_color="transparent")
            inner.pack(fill="both", expand=True, padx=18, pady=18)

            pill = ctk.CTkFrame(inner, width=36, height=36, fg_color=bg, corner_radius=9)
            pill.pack(anchor="w", pady=(0, 12))
            pill.pack_propagate(False)
            ctk.CTkLabel(pill, text="◈", font=ctk.CTkFont(size=16, weight="bold"), text_color=fg).place(relx=0.5, rely=0.5, anchor="center")

            ctk.CTkLabel(
                inner,
                text=title,
                font=ctk.CTkFont(family="Inter", size=15, weight="bold"),
                text_color=p["text_primary"]
            ).pack(anchor="w", pady=(0, 6))

            lbl_desc = ctk.CTkLabel(
                inner,
                text=desc,
                font=ctk.CTkFont(family="Inter", size=12),
                text_color=p["text_secondary"],
                wraplength=290,
                justify="left",
                anchor="w"
            )
            lbl_desc.pack(fill="x")
            self.feature_cards.append(card)

        self._reflow(980)

    def _on_resize(self, event):
        if event.widget == self:
            self._reflow(event.width)

    def _reflow(self, width: int):
        cols = 2 if width >= 960 else 1
        if cols == self.current_cols:
            return
        self.current_cols = cols

        self.copy_box.grid_forget()
        self.preview_box.grid_forget()

        if cols == 2:
            self.hero_frame.grid_columnconfigure(0, weight=11, uniform="hero")
            self.hero_frame.grid_columnconfigure(1, weight=9, uniform="hero")
            self.copy_box.grid(row=0, column=0, sticky="nsew", padx=(0, 24))
            self.preview_box.grid(row=0, column=1, sticky="nsew")
        else:
            self.hero_frame.grid_columnconfigure(0, weight=1)
            self.hero_frame.grid_columnconfigure(1, weight=0)
            self.copy_box.grid(row=0, column=0, sticky="ew", pady=(0, 20))
            self.preview_box.grid(row=1, column=0, sticky="ew")

        f_cols = 3 if width >= 920 else 1
        for i in range(3):
            self.features_frame.grid_columnconfigure(i, weight=0)
        for idx, card in enumerate(self.feature_cards):
            card.grid_forget()
            if f_cols == 3:
                self.features_frame.grid_columnconfigure(idx, weight=1, uniform="feat")
                card.grid(row=0, column=idx, sticky="nsew", padx=(0 if idx == 0 else 8, 0 if idx == 2 else 8))
            else:
                self.features_frame.grid_columnconfigure(0, weight=1)
                card.grid(row=idx, column=0, sticky="ew", pady=(0, 12))

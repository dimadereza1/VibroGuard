import threading
import customtkinter as ctk
from api_client import ApiError
from theme import get_palette, get_state_colors
from ui_components import SparklineCanvas, StatusPill, VibrationProgressBar


class DashboardView(ctk.CTkScrollableFrame):
    def __init__(self, master, app):
        self.app = app
        self.palette = get_palette(app.client.theme)
        super().__init__(master, fg_color=self.palette["bg_main"], corner_radius=0)

        self.sensors_data = []
        self.card_widgets = []
        self.current_cols = None
        self.auto_refresh_var = ctk.BooleanVar(value=True)
        self._after_id = None

        self._build_scaffold()
        self.bind("<Configure>", self._on_resize)
        self.load_data()
        self._schedule_auto_refresh()

    def destroy(self):
        if self._after_id:
            try:
                self.after_cancel(self._after_id)
            except Exception:
                pass
        super().destroy()

    def _schedule_auto_refresh(self):
        self._after_id = self.after(5000, self._auto_refresh_tick)

    def _auto_refresh_tick(self):
        if self.winfo_exists():
            if self.auto_refresh_var.get():
                self.load_data(silent=True)
            self._schedule_auto_refresh()

    def _build_scaffold(self):
        p = self.palette
        self.container = ctk.CTkFrame(self, fg_color="transparent")
        self.container.pack(fill="both", expand=True, padx=28, pady=24)

        # Top header row
        header = ctk.CTkFrame(self.container, fg_color="transparent")
        header.pack(fill="x", pady=(0, 20))

        title_col = ctk.CTkFrame(header, fg_color="transparent")
        title_col.pack(side="left")
        ctk.CTkLabel(
            title_col,
            text="Мої датчики",
            font=ctk.CTkFont(family="Inter", size=26, weight="bold"),
            text_color=p["text_primary"]
        ).pack(anchor="w")
        ctk.CTkLabel(
            title_col,
            text="Моніторинг обладнання в реальному часі (спільна база даних із сайтом)",
            font=ctk.CTkFont(family="Inter", size=13),
            text_color=p["text_secondary"]
        ).pack(anchor="w")

        actions_col = ctk.CTkFrame(header, fg_color="transparent")
        actions_col.pack(side="right")

        ctk.CTkSwitch(
            actions_col,
            text="Авто (5с)",
            variable=self.auto_refresh_var,
            font=ctk.CTkFont(family="Inter", size=12),
            text_color=p["text_secondary"],
            progress_color=p["green"]
        ).pack(side="left", padx=(0, 12))

        self.refresh_btn = ctk.CTkButton(
            actions_col,
            text="↻ Оновити",
            width=96,
            height=38,
            fg_color=p["bg_elevated"],
            hover_color=p["border_subtle"],
            text_color=p["text_primary"],
            border_color=p["border_subtle"],
            border_width=1,
            corner_radius=10,
            font=ctk.CTkFont(family="Inter", size=13, weight="bold"),
            command=lambda: self.load_data(silent=False)
        )
        self.refresh_btn.pack(side="left", padx=(0, 10))

        ctk.CTkButton(
            actions_col,
            text="+ Додати датчик",
            height=38,
            fg_color=p["blue"],
            hover_color=p["blue_hover"],
            corner_radius=10,
            font=ctk.CTkFont(family="Inter", size=13, weight="bold"),
            command=lambda: self.app.show_view("add_sensor")
        ).pack(side="left")

        # Overall Summary Card
        self.summary_card = ctk.CTkFrame(
            self.container,
            fg_color=p["bg_card"],
            border_color=p["border_subtle"],
            border_width=1,
            corner_radius=16
        )
        self.summary_card.pack(fill="x", pady=(0, 22))

        sum_top = ctk.CTkFrame(self.summary_card, fg_color="transparent")
        sum_top.pack(fill="x", padx=20, pady=(18, 14))

        self.sum_stripe = ctk.CTkFrame(sum_top, width=4, height=46, fg_color=p["green"], corner_radius=2)
        self.sum_stripe.pack(side="left", padx=(0, 14))

        sum_txt = ctk.CTkFrame(sum_top, fg_color="transparent")
        sum_txt.pack(side="left")
        ctk.CTkLabel(
            sum_txt,
            text="ЗАГАЛЬНИЙ СТАН ОБЛАДНАННЯ",
            font=ctk.CTkFont(family="Inter", size=10, weight="bold"),
            text_color=p["text_secondary"]
        ).pack(anchor="w")
        self.sum_heading = ctk.CTkLabel(
            sum_txt,
            text="Завантаження...",
            font=ctk.CTkFont(family="Inter", size=20, weight="bold"),
            text_color=p["text_primary"]
        )
        self.sum_heading.pack(anchor="w")

        stats_row = ctk.CTkFrame(self.summary_card, fg_color="transparent")
        stats_row.pack(fill="x", padx=20, pady=(0, 16))

        self.stat_total_lbl = self._make_stat_col(stats_row, "0", "Датчиків онлайн", p["text_primary"])
        self.stat_crit_lbl = self._make_stat_col(stats_row, "0", "Аварія", p["text_primary"])
        self.stat_warn_lbl = self._make_stat_col(stats_row, "0", "Попередження", p["text_primary"])

        # Subheader + LIVE badge
        sub_row = ctk.CTkFrame(self.container, fg_color="transparent")
        sub_row.pack(fill="x", pady=(0, 14))

        sub_left = ctk.CTkFrame(sub_row, fg_color="transparent")
        sub_left.pack(side="left")
        ctk.CTkLabel(
            sub_left,
            text="Підключене обладнання",
            font=ctk.CTkFont(family="Inter", size=17, weight="bold"),
            text_color=p["text_primary"]
        ).pack(anchor="w")
        ctk.CTkLabel(
            sub_left,
            text="Натисніть на картку датчика для перегляду детальної телеметрії",
            font=ctk.CTkFont(family="Inter", size=12),
            text_color=p["text_secondary"]
        ).pack(anchor="w")

        live_pill = ctk.CTkFrame(
            sub_row,
            fg_color=p["green_bg"],
            border_color=p["green_border"],
            border_width=1,
            corner_radius=999
        )
        live_pill.pack(side="right")
        ctk.CTkLabel(
            live_pill,
            text="●  LIVE",
            font=ctk.CTkFont(family="Inter", size=11, weight="bold"),
            text_color=p["green"]
        ).pack(padx=12, pady=4)

        # Dynamic Grid Container
        self.grid_frame = ctk.CTkFrame(self.container, fg_color="transparent")
        self.grid_frame.pack(fill="both", expand=True)

    def _make_stat_col(self, parent, val_text: str, lbl_text: str, color: str):
        col = ctk.CTkFrame(parent, fg_color="transparent")
        col.pack(side="left", expand=True, fill="x")
        val_lbl = ctk.CTkLabel(col, text=val_text, font=ctk.CTkFont(family="Inter", size=22, weight="bold"), text_color=color)
        val_lbl.pack(anchor="w")
        ctk.CTkLabel(col, text=lbl_text, font=ctk.CTkFont(family="Inter", size=12), text_color=self.palette["text_secondary"]).pack(anchor="w")
        return val_lbl

    def load_data(self, silent: bool = False):
        if not silent:
            self.refresh_btn.configure(state="disabled", text="Оновлення...")

        def worker():
            try:
                res = self.app.client.get_sensors()
                if self.winfo_exists():
                    self.after(0, lambda: self._render_data(res, silent))
            except ApiError as exc:
                if self.winfo_exists():
                    self.after(0, lambda: self._on_error(str(exc), silent))

        threading.Thread(target=worker, daemon=True).start()

    def _on_error(self, msg: str, silent: bool):
        self.refresh_btn.configure(state="normal", text="↻ Оновити")
        if not silent:
            self.app.show_toast(msg, "error")
        if not self.app.client.is_authenticated:
            self.app.refresh_navbar()
            self.app.show_view("login")

    def _render_data(self, res: dict, silent: bool):
        self.refresh_btn.configure(state="normal", text="↻ Оновити")
        p = self.palette
        summary = res.get("summary", {})
        overall_state = summary.get("overall_state", "normal")
        state_fg, _, _ = get_state_colors(p, overall_state)

        self.sum_stripe.configure(fg_color=state_fg)
        self.sum_heading.configure(text=summary.get("overall_label", "Система в нормі"))

        total_c = summary.get("total_count", 0)
        crit_c = summary.get("critical_count", 0)
        warn_c = summary.get("warning_count", 0)

        self.stat_total_lbl.configure(text=str(total_c))
        self.stat_crit_lbl.configure(text=str(crit_c), text_color=p["red"] if crit_c > 0 else p["text_primary"])
        self.stat_warn_lbl.configure(text=str(warn_c), text_color=p["amber"] if warn_c > 0 else p["text_primary"])

        self.sensors_data = res.get("sensors", [])
        self._rebuild_cards()

    def _rebuild_cards(self):
        for w in self.grid_frame.winfo_children():
            w.destroy()
        self.card_widgets.clear()
        p = self.palette

        if not self.sensors_data:
            empty = ctk.CTkFrame(
                self.grid_frame,
                fg_color=p["bg_card"],
                border_color=p["border_subtle"],
                border_width=1,
                corner_radius=16
            )
            empty.pack(fill="x", pady=10)
            inner = ctk.CTkFrame(empty, fg_color="transparent")
            inner.pack(padx=32, pady=38)

            ctk.CTkLabel(
                inner,
                text="У вас ще немає підключених датчиків",
                font=ctk.CTkFont(family="Inter", size=17, weight="bold"),
                text_color=p["text_primary"]
            ).pack(pady=(0, 8))
            ctk.CTkLabel(
                inner,
                text="Додайте свій перший промисловий датчик за його серійним номером, щоб розпочати моніторинг вібрації, напруги та звуку.",
                font=ctk.CTkFont(family="Inter", size=13),
                text_color=p["text_secondary"],
                wraplength=440
            ).pack(pady=(0, 18))
            ctk.CTkButton(
                inner,
                text="+ Додати перший датчик",
                font=ctk.CTkFont(family="Inter", size=13, weight="bold"),
                fg_color=p["blue"],
                hover_color=p["blue_hover"],
                height=40,
                corner_radius=10,
                command=lambda: self.app.show_view("add_sensor")
            ).pack()
            return

        for sensor in self.sensors_data:
            card = self._create_sensor_card(sensor)
            self.card_widgets.append(card)

        self.current_cols = None
        self._reflow(max(self.winfo_width(), 900))

    def _create_sensor_card(self, sensor: dict) -> ctk.CTkFrame:
        p = self.palette
        st = sensor.get("status_code", "normal")
        fg_color, bg_tint, border_color = get_state_colors(p, st)

        card = ctk.CTkFrame(
            self.grid_frame,
            fg_color=p["bg_card"],
            border_color=border_color,
            border_width=1,
            corner_radius=16,
            cursor="hand2"
        )

        # Left colored stripe
        stripe = ctk.CTkFrame(card, width=4, fg_color=fg_color, corner_radius=2)
        stripe.pack(side="left", fill="y", padx=(0, 0), pady=12)

        body = ctk.CTkFrame(card, fg_color="transparent")
        body.pack(side="left", fill="both", expand=True, padx=16, pady=16)

        # Top row: chip icon + status pill
        top_row = ctk.CTkFrame(body, fg_color="transparent")
        top_row.pack(fill="x", pady=(0, 12))

        chip = ctk.CTkFrame(top_row, width=38, height=38, fg_color=bg_tint, border_color=border_color, border_width=1, corner_radius=10)
        chip.pack(side="left")
        chip.pack_propagate(False)
        ctk.CTkLabel(chip, text="▣", font=ctk.CTkFont(size=16, weight="bold"), text_color=fg_color).place(relx=0.5, rely=0.5, anchor="center")

        StatusPill(top_row, p, st, sensor.get("status_label", "Норма")).pack(side="right")

        # Title + serial/location
        title_row = ctk.CTkFrame(body, fg_color="transparent")
        title_row.pack(fill="x", pady=(0, 14))

        t_left = ctk.CTkFrame(title_row, fg_color="transparent")
        t_left.pack(side="left", fill="x", expand=True)
        ctk.CTkLabel(
            t_left,
            text=sensor.get("name", "Sensor"),
            font=ctk.CTkFont(family="Inter", size=17, weight="bold"),
            text_color=p["text_primary"],
            anchor="w"
        ).pack(fill="x")
        ctk.CTkLabel(
            t_left,
            text=f"{sensor.get('serial_number', '')} · {sensor.get('location', '')}",
            font=ctk.CTkFont(family="Inter", size=12),
            text_color=p["text_secondary"],
            anchor="w"
        ).pack(fill="x")

        ctk.CTkLabel(
            title_row,
            text="›",
            font=ctk.CTkFont(family="Inter", size=22),
            text_color=p["text_muted"]
        ).pack(side="right")

        # Big vibration metric + progress bar
        ctk.CTkLabel(
            body,
            text="ПОТОЧНА ВІБРАЦІЯ",
            font=ctk.CTkFont(family="Inter", size=10, weight="bold"),
            text_color=p["text_secondary"]
        ).pack(anchor="w")

        val_row = ctk.CTkFrame(body, fg_color="transparent")
        val_row.pack(fill="x", pady=(2, 6))
        ctk.CTkLabel(
            val_row,
            text=f"{sensor.get('vibration', 0.0):.1f}",
            font=ctk.CTkFont(family="Inter", size=28, weight="bold"),
            text_color=fg_color
        ).pack(side="left")
        ctk.CTkLabel(
            val_row,
            text=" мм/с",
            font=ctk.CTkFont(family="Inter", size=13),
            text_color=p["text_secondary"]
        ).pack(side="left", pady=(8, 0))

        bar = VibrationProgressBar(
            body,
            p,
            sensor.get("vibration_percent", 0.0),
            sensor.get("warning_marker_percent", 45.0),
            st
        )
        bar.pack(fill="x", pady=(0, 14))

        # Bottom row: Voltage, Sound, Sparkline
        bot_row = ctk.CTkFrame(body, fg_color="transparent")
        bot_row.pack(fill="x")

        v_box = ctk.CTkFrame(bot_row, fg_color="transparent")
        v_box.pack(side="left", expand=True, fill="x")
        ctk.CTkLabel(v_box, text="Напруга", font=ctk.CTkFont(size=11), text_color=p["text_secondary"]).pack(anchor="w")
        ctk.CTkLabel(v_box, text=f"{sensor.get('voltage', 0):.0f} В", font=ctk.CTkFont(size=14, weight="bold"), text_color=p["text_primary"]).pack(anchor="w")

        s_box = ctk.CTkFrame(bot_row, fg_color="transparent")
        s_box.pack(side="left", expand=True, fill="x")
        ctk.CTkLabel(s_box, text="Звук", font=ctk.CTkFont(size=11), text_color=p["text_secondary"]).pack(anchor="w")
        ctk.CTkLabel(s_box, text=f"{sensor.get('sound_level', 0):.0f} дБ", font=ctk.CTkFont(size=14, weight="bold"), text_color=p["text_primary"]).pack(anchor="w")

        SparklineCanvas(bot_row, p, st).pack(side="right", anchor="s")

        sensor_id = sensor["id"]
        self._bind_click_recursive(card, lambda _e, sid=sensor_id: self.app.show_view("detail", sensor_id=sid))
        return card

    def _bind_click_recursive(self, widget, callback):
        widget.bind("<Button-1>", callback)
        for child in widget.winfo_children():
            self._bind_click_recursive(child, callback)

    def _on_resize(self, event):
        if event.widget == self and self.card_widgets:
            self._reflow(event.width)

    def _reflow(self, width: int):
        if not self.card_widgets:
            return
        if width >= 1120:
            cols = 3
        elif width >= 740:
            cols = 2
        else:
            cols = 1

        if cols == self.current_cols:
            return
        self.current_cols = cols

        for c in range(3):
            self.grid_frame.grid_columnconfigure(c, weight=0)
        for c in range(cols):
            self.grid_frame.grid_columnconfigure(c, weight=1, uniform="scard")

        for idx, card in enumerate(self.card_widgets):
            card.grid_forget()
            r = idx // cols
            c = idx % cols
            pad_l = 0 if c == 0 else 8
            pad_r = 0 if c == cols - 1 else 8
            card.grid(row=r, column=c, sticky="nsew", padx=(pad_l, pad_r), pady=(0, 16))

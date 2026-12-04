import threading
from tkinter import messagebox
import customtkinter as ctk
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

from api_client import ApiError
from theme import get_palette, get_state_colors
from ui_components import StatusPill, VibrationProgressBar


class SensorDetailView(ctk.CTkScrollableFrame):
    def __init__(self, master, app, sensor_id: int):
        self.app = app
        self.sensor_id = sensor_id
        self.palette = get_palette(app.client.theme)
        super().__init__(master, fg_color=self.palette["bg_main"], corner_radius=0)

        self.sensor = None
        self.current_cols = None
        self.canvas_widget = None

        self._build_scaffold()
        self.bind("<Configure>", self._on_resize)
        self.load_detail()

    def _build_scaffold(self):
        p = self.palette
        self.container = ctk.CTkFrame(self, fg_color="transparent")
        self.container.pack(fill="both", expand=True, padx=28, pady=24)

        # Breadcrumb row
        nav = ctk.CTkFrame(self.container, fg_color="transparent")
        nav.pack(fill="x", pady=(0, 18))

        ctk.CTkButton(
            nav,
            text="← Назад до списку датчиків",
            fg_color="transparent",
            hover_color=p["bg_elevated"],
            text_color=p["text_secondary"],
            font=ctk.CTkFont(family="Inter", size=13, weight="bold"),
            command=lambda: self.app.show_view("dashboard")
        ).pack(side="left")

        ctk.CTkButton(
            nav,
            text="+ Додати датчик",
            height=34,
            fg_color=p["blue"],
            hover_color=p["blue_hover"],
            corner_radius=8,
            font=ctk.CTkFont(family="Inter", size=12, weight="bold"),
            command=lambda: self.app.show_view("add_sensor")
        ).pack(side="right")

        # Header card
        self.header_card = ctk.CTkFrame(
            self.container,
            fg_color=p["bg_card"],
            border_color=p["border_subtle"],
            border_width=1,
            corner_radius=16
        )
        self.header_card.pack(fill="x", pady=(0, 18))

        h_body = ctk.CTkFrame(self.header_card, fg_color="transparent")
        h_body.pack(fill="x", padx=22, pady=20)

        self.h_left = ctk.CTkFrame(h_body, fg_color="transparent")
        self.h_left.pack(side="left", fill="x", expand=True)

        self.badges_row = ctk.CTkFrame(self.h_left, fg_color="transparent")
        self.badges_row.pack(anchor="w", pady=(0, 6))

        self.title_lbl = ctk.CTkLabel(
            self.h_left,
            text="Завантаження датчика...",
            font=ctk.CTkFont(family="Inter", size=22, weight="bold"),
            text_color=p["text_primary"]
        )
        self.title_lbl.pack(anchor="w")

        self.sub_lbl = ctk.CTkLabel(
            self.h_left,
            text="",
            font=ctk.CTkFont(family="Inter", size=12),
            text_color=p["text_secondary"]
        )
        self.sub_lbl.pack(anchor="w")

        # Simulation controls
        sim_box = ctk.CTkFrame(h_body, fg_color="transparent")
        sim_box.pack(side="right")

        ctk.CTkLabel(
            sim_box,
            text="ТЕСТ ТЕЛЕМЕТРІЇ:",
            font=ctk.CTkFont(family="Inter", size=10, weight="bold"),
            text_color=p["text_secondary"]
        ).pack(anchor="w", pady=(0, 6))

        sim_btns = ctk.CTkFrame(sim_box, fg_color="transparent")
        sim_btns.pack()

        for label, mode in [("Норма", "normal"), ("Попередження", "warning"), ("Аварія", "critical")]:
            ctk.CTkButton(
                sim_btns,
                text=label,
                height=32,
                width=98,
                fg_color=p["bg_elevated"],
                hover_color=p["border_subtle"],
                text_color=p["text_primary"],
                border_color=p["border_subtle"],
                border_width=1,
                corner_radius=8,
                font=ctk.CTkFont(family="Inter", size=12, weight="bold"),
                command=lambda m=mode: self._simulate(m)
            ).pack(side="left", padx=(0, 6))

        # 3 Telemetry metric cards grid
        self.metrics_grid = ctk.CTkFrame(self.container, fg_color="transparent")
        self.metrics_grid.pack(fill="x", pady=(0, 18))

        # Card 1: Vibration
        self.vib_card = ctk.CTkFrame(self.metrics_grid, fg_color=p["bg_card"], border_color=p["border_subtle"], border_width=1, corner_radius=16)
        v_in = ctk.CTkFrame(self.vib_card, fg_color="transparent")
        v_in.pack(fill="both", expand=True, padx=20, pady=18)
        ctk.CTkLabel(v_in, text="ВІБРАЦІЯ  (мм/с)", font=ctk.CTkFont(size=11, weight="bold"), text_color=p["text_secondary"]).pack(anchor="w")
        self.vib_val_lbl = ctk.CTkLabel(v_in, text="0.0 мм/с", font=ctk.CTkFont(size=28, weight="bold"), text_color=p["green"])
        self.vib_val_lbl.pack(anchor="w", pady=(6, 8))
        self.vib_bar = VibrationProgressBar(v_in, p, 0.0, 45.0, "normal")
        self.vib_bar.pack(fill="x", pady=(0, 8))
        self.vib_foot_lbl = ctk.CTkLabel(v_in, text="Поріг уваги: 4.5 · Аварія: 7.1 мм/с", font=ctk.CTkFont(size=11), text_color=p["text_secondary"])
        self.vib_foot_lbl.pack(anchor="w")

        # Card 2: Voltage
        self.volt_card = ctk.CTkFrame(self.metrics_grid, fg_color=p["bg_card"], border_color=p["border_subtle"], border_width=1, corner_radius=16)
        u_in = ctk.CTkFrame(self.volt_card, fg_color="transparent")
        u_in.pack(fill="both", expand=True, padx=20, pady=18)
        ctk.CTkLabel(u_in, text="НАПРУГА ЖИВЛЕННЯ  (В)", font=ctk.CTkFont(size=11, weight="bold"), text_color=p["text_secondary"]).pack(anchor="w")
        self.volt_val_lbl = ctk.CTkLabel(u_in, text="0.0 В", font=ctk.CTkFont(size=28, weight="bold"), text_color=p["text_primary"])
        self.volt_val_lbl.pack(anchor="w", pady=(6, 12))
        ctk.CTkLabel(u_in, text="Номінальний діапазон: 210 – 235 В", font=ctk.CTkFont(size=11), text_color=p["text_secondary"]).pack(anchor="w")

        # Card 3: Sound
        self.sound_card = ctk.CTkFrame(self.metrics_grid, fg_color=p["bg_card"], border_color=p["border_subtle"], border_width=1, corner_radius=16)
        s_in = ctk.CTkFrame(self.sound_card, fg_color="transparent")
        s_in.pack(fill="both", expand=True, padx=20, pady=18)
        ctk.CTkLabel(s_in, text="РІВЕНЬ ЗВУКУ  (дБ)", font=ctk.CTkFont(size=11, weight="bold"), text_color=p["text_secondary"]).pack(anchor="w")
        self.sound_val_lbl = ctk.CTkLabel(s_in, text="0.0 дБ", font=ctk.CTkFont(size=28, weight="bold"), text_color=p["text_primary"])
        self.sound_val_lbl.pack(anchor="w", pady=(6, 12))
        ctk.CTkLabel(s_in, text="Акустичний фон вузла", font=ctk.CTkFont(size=11), text_color=p["text_secondary"]).pack(anchor="w")

        self.metric_cards = [self.vib_card, self.volt_card, self.sound_card]
        self._reflow(980)

        # Chart Panel
        self.chart_panel = ctk.CTkFrame(
            self.container,
            fg_color=p["bg_card"],
            border_color=p["border_subtle"],
            border_width=1,
            corner_radius=16
        )
        self.chart_panel.pack(fill="x", pady=(0, 18))

        c_head = ctk.CTkFrame(self.chart_panel, fg_color="transparent")
        c_head.pack(fill="x", padx=22, pady=(18, 8))
        ctk.CTkLabel(c_head, text="Динаміка показників", font=ctk.CTkFont(size=16, weight="bold"), text_color=p["text_primary"]).pack(anchor="w")
        ctk.CTkLabel(c_head, text="Останні зафіксовані вимірювання вібрації, напруги та звуку", font=ctk.CTkFont(size=12), text_color=p["text_secondary"]).pack(anchor="w")

        self.chart_holder = ctk.CTkFrame(self.chart_panel, fg_color="transparent", height=270)
        self.chart_holder.pack(fill="x", padx=18, pady=(0, 18))

        # REST API Credentials Panel
        self.api_panel = ctk.CTkFrame(
            self.container,
            fg_color=p["bg_card"],
            border_color=p["border_subtle"],
            border_width=1,
            corner_radius=16
        )
        self.api_panel.pack(fill="x", pady=(0, 18))

        api_in = ctk.CTkFrame(self.api_panel, fg_color="transparent")
        api_in.pack(fill="x", padx=22, pady=18)

        ctk.CTkLabel(api_in, text="Підключення фізичного датчика (REST API)", font=ctk.CTkFont(size=16, weight="bold"), text_color=p["text_primary"]).pack(anchor="w")
        ctk.CTkLabel(api_in, text="Використовуйте ці параметри у прошивці ESP32 / Raspberry Pi для передачі реальних даних", font=ctk.CTkFont(size=12), text_color=p["text_secondary"]).pack(anchor="w", pady=(0, 12))

        self.cred_box = ctk.CTkFrame(api_in, fg_color=p["bg_input"], border_color=p["border_subtle"], border_width=1, corner_radius=10)
        self.cred_box.pack(fill="x")

        self.cred_lbl = ctk.CTkLabel(
            self.cred_box,
            text="",
            font=ctk.CTkFont(family="Consolas", size=12),
            text_color=p["blue_text"],
            justify="left",
            anchor="w"
        )
        self.cred_lbl.pack(side="left", fill="x", expand=True, padx=14, pady=12)

        ctk.CTkButton(
            self.cred_box,
            text="Копіювати токен",
            width=125,
            height=32,
            fg_color=p["bg_elevated"],
            hover_color=p["border_subtle"],
            text_color=p["text_primary"],
            font=ctk.CTkFont(size=12, weight="bold"),
            command=self._copy_token
        ).pack(side="right", padx=14)

        # Delete button row
        del_row = ctk.CTkFrame(self.container, fg_color="transparent")
        del_row.pack(fill="x")
        ctk.CTkButton(
            del_row,
            text="Видалити датчик з акаунта",
            height=36,
            fg_color=p["red_bg"],
            hover_color=p["red_border"],
            text_color=p["red"],
            border_color=p["red_border"],
            border_width=1,
            corner_radius=8,
            font=ctk.CTkFont(size=12, weight="bold"),
            command=self._confirm_delete
        ).pack(side="right")

    def _on_resize(self, event):
        if event.widget == self:
            self._reflow(event.width)

    def _reflow(self, width: int):
        cols = 3 if width >= 880 else 1
        if cols == self.current_cols:
            return
        self.current_cols = cols

        for c in range(3):
            self.metrics_grid.grid_columnconfigure(c, weight=0)
        for idx, card in enumerate(self.metric_cards):
            card.grid_forget()
            if cols == 3:
                self.metrics_grid.grid_columnconfigure(idx, weight=1, uniform="mcard")
                card.grid(row=0, column=idx, sticky="nsew", padx=(0 if idx == 0 else 8, 0 if idx == 2 else 8))
            else:
                self.metrics_grid.grid_columnconfigure(0, weight=1)
                card.grid(row=idx, column=0, sticky="ew", pady=(0, 12))

    def load_detail(self):
        def worker():
            try:
                res = self.app.client.get_sensor_detail(self.sensor_id)
                if self.winfo_exists():
                    self.after(0, lambda: self._render_sensor(res["sensor"]))
            except ApiError as exc:
                if self.winfo_exists():
                    self.after(0, lambda: self.app.show_toast(str(exc), "error"))

        threading.Thread(target=worker, daemon=True).start()

    def _render_sensor(self, sensor: dict):
        self.sensor = sensor
        p = self.palette
        st = sensor.get("status_code", "normal")
        fg_color, _, border_color = get_state_colors(p, st)

        self.header_card.configure(border_color=border_color)

        for w in self.badges_row.winfo_children():
            w.destroy()
        StatusPill(self.badges_row, p, st, sensor.get("status_label", "Норма")).pack(side="left", padx=(0, 8))

        sn_badge = ctk.CTkFrame(self.badges_row, fg_color=p["bg_elevated"], border_color=p["border_subtle"], border_width=1, corner_radius=6)
        sn_badge.pack(side="left")
        ctk.CTkLabel(
            sn_badge,
            text=f"ID: {sensor.get('serial_number', '')}",
            font=ctk.CTkFont(family="Consolas", size=11, weight="bold"),
            text_color=p["text_secondary"]
        ).pack(padx=10, pady=2)

        self.title_lbl.configure(text=sensor.get("name", ""))
        self.sub_lbl.configure(text=f"{sensor.get('location', '')} · Оновлено: {sensor.get('updated_at', '')}")

        self.vib_val_lbl.configure(text=f"{sensor.get('vibration', 0.0):.1f} мм/с", text_color=fg_color)
        self.vib_bar.update_data(
            p,
            sensor.get("vibration_percent", 0.0),
            sensor.get("warning_marker_percent", 45.0),
            st
        )
        self.vib_foot_lbl.configure(
            text=f"Поріг уваги: {sensor.get('warning_threshold', 4.5)} · Аварія: {sensor.get('critical_threshold', 7.1)} мм/с"
        )
        self.volt_val_lbl.configure(text=f"{sensor.get('voltage', 0.0):.1f} В")
        self.sound_val_lbl.configure(text=f"{sensor.get('sound_level', 0.0):.1f} дБ")

        endpoint = f"{self.app.client.server_url}/api/telemetry/"
        self.cred_lbl.configure(
            text=(
                f"ENDPOINT (POST):  {endpoint}\n"
                f"SERIAL NUMBER:    {sensor.get('serial_number', '')}\n"
                f"API TOKEN:        {sensor.get('api_token', '')}"
            )
        )

        self._render_chart(sensor.get("readings", []))

    def _render_chart(self, readings: list):
        for w in self.chart_holder.winfo_children():
            w.destroy()
        p = self.palette

        if not readings:
            ctk.CTkLabel(
                self.chart_holder,
                text="Ще немає збереженої історії вимірювань. Натисніть кнопки тесту вище або надішліть дані через API.",
                font=ctk.CTkFont(family="Inter", size=12),
                text_color=p["text_secondary"]
            ).pack(pady=36)
            return

        times = [r["time"] for r in readings]
        vibs = [r["vibration"] for r in readings]
        sounds = [r["sound_level"] for r in readings]
        volts = [r["voltage"] for r in readings]

        fig = Figure(figsize=(8, 2.7), dpi=100)
        fig.patch.set_facecolor(p["bg_card"])

        ax1 = fig.add_subplot(111)
        ax1.set_facecolor(p["bg_card"])

        l1 = ax1.plot(times, vibs, color=p["green"], linewidth=2.3, marker="o", markersize=4, label="Вібрація (мм/с)")
        ax1.fill_between(range(len(times)), vibs, color=p["green"], alpha=0.12)
        ax1.set_ylabel("Вібрація (мм/с)", color=p["green"], fontsize=9, fontweight="bold")
        ax1.tick_params(axis="y", colors=p["text_secondary"], labelsize=8)
        ax1.tick_params(axis="x", colors=p["text_muted"], labelsize=8, rotation=20)
        ax1.grid(True, color=p["chart_grid"], linestyle="-", linewidth=0.7)

        ax2 = ax1.twinx()
        l2 = ax2.plot(times, sounds, color="#3B82F6", linewidth=1.8, label="Звук (дБ)")
        l3 = ax2.plot(times, volts, color=p["amber"], linewidth=1.8, linestyle="--", label="Напруга (В)")
        ax2.set_ylabel("Напруга (В) / Звук (дБ)", color=p["text_secondary"], fontsize=9)
        ax2.tick_params(axis="y", colors=p["text_secondary"], labelsize=8)

        for spine in ax1.spines.values():
            spine.set_color(p["border_subtle"])
        for spine in ax2.spines.values():
            spine.set_color(p["border_subtle"])

        lines = l1 + l2 + l3
        labels = [l.get_label() for l in lines]
        leg = ax1.legend(lines, labels, loc="upper left", frameon=True, fontsize=8)
        leg.get_frame().set_facecolor(p["bg_elevated"])
        leg.get_frame().set_edgecolor(p["border_subtle"])
        for text in leg.get_texts():
            text.set_color(p["text_primary"])

        fig.tight_layout()

        canvas = FigureCanvasTkAgg(fig, master=self.chart_holder)
        canvas.draw()
        self.canvas_widget = canvas.get_tk_widget()
        self.canvas_widget.pack(fill="both", expand=True)

    def _simulate(self, mode: str):
        def worker():
            try:
                res = self.app.client.simulate_sensor(self.sensor_id, mode)
                s = res["sensor"]
                if self.winfo_exists():
                    self.after(0, lambda: (
                        self._render_sensor(s),
                        self.app.show_toast(
                            f"Оновлено: вібрація {s['vibration']} мм/с, напруга {s['voltage']} В, звук {s['sound_level']} дБ.",
                            "success"
                        )
                    ))
            except ApiError as exc:
                if self.winfo_exists():
                    self.after(0, lambda: self.app.show_toast(str(exc), "error"))

        threading.Thread(target=worker, daemon=True).start()

    def _copy_token(self):
        if not self.sensor:
            return
        self.clipboard_clear()
        self.clipboard_append(self.sensor.get("api_token", ""))
        self.app.show_toast("API токен датчика скопійовано в буфер обміну.", "info")

    def _confirm_delete(self):
        if not self.sensor:
            return
        ok = messagebox.askyesno(
            "Підтвердження видалення",
            f"Ви дійсно хочете видалити датчик «{self.sensor['name']}» зі спільної бази даних?"
        )
        if not ok:
            return

        def worker():
            try:
                self.app.client.delete_sensor(self.sensor_id)
                if self.winfo_exists():
                    self.after(0, lambda: (
                        self.app.show_toast("Датчик видалено.", "info"),
                        self.app.show_view("dashboard")
                    ))
            except ApiError as exc:
                if self.winfo_exists():
                    self.after(0, lambda: self.app.show_toast(str(exc), "error"))

        threading.Thread(target=worker, daemon=True).start()

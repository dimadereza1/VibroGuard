import customtkinter as ctk
from theme import get_state_colors


class VibrationProgressBar(ctk.CTkCanvas):
    def __init__(self, master, palette: dict, percent: float, warning_percent: float, state_code: str, **kwargs):
        super().__init__(
            master,
            height=14,
            bg=palette["bg_card"],
            highlightthickness=0,
            bd=0,
            **kwargs
        )
        self.palette = palette
        self.percent = max(2.0, min(100.0, float(percent)))
        self.warning_percent = max(5.0, min(95.0, float(warning_percent)))
        self.state_code = state_code
        self.bind("<Configure>", lambda _e: self.redraw())

    def update_data(self, palette: dict, percent: float, warning_percent: float, state_code: str):
        self.palette = palette
        self.percent = max(2.0, min(100.0, float(percent)))
        self.warning_percent = max(5.0, min(95.0, float(warning_percent)))
        self.state_code = state_code
        self.configure(bg=palette["bg_card"])
        self.redraw()

    def redraw(self):
        self.delete("all")
        w = max(self.winfo_width(), 40)
        h = max(self.winfo_height(), 14)
        track_y1 = 4
        track_y2 = h - 4

        # Фон шкали
        self.create_rectangle(0, track_y1, w, track_y2, fill=self.palette["track_bg"], outline="")

        # Кольорове заповнення
        fg_color, _, _ = get_state_colors(self.palette, self.state_code)
        fill_w = max(4, int(w * (self.percent / 100.0)))
        self.create_rectangle(0, track_y1, fill_w, track_y2, fill=fg_color, outline="")

        # Мітка порогу попередження
        tick_x = int(w * (self.warning_percent / 100.0))
        self.create_rectangle(tick_x - 1, 1, tick_x + 1, h - 1, fill=self.palette["tick_color"], outline="")


class StatusPill(ctk.CTkFrame):
    def __init__(self, master, palette: dict, state_code: str, label_text: str):
        fg_color, bg_color, border_color = get_state_colors(palette, state_code)
        super().__init__(
            master,
            fg_color=bg_color,
            border_color=border_color,
            border_width=1,
            corner_radius=999
        )
        self.dot = ctk.CTkLabel(
            self,
            text="●",
            font=ctk.CTkFont(family="Inter", size=10),
            text_color=fg_color
        )
        self.dot.pack(side="left", padx=(10, 4), pady=2)

        self.lbl = ctk.CTkLabel(
            self,
            text=label_text,
            font=ctk.CTkFont(family="Inter", size=12, weight="bold"),
            text_color=fg_color
        )
        self.lbl.pack(side="left", padx=(0, 11), pady=2)


class SparklineCanvas(ctk.CTkCanvas):
    def __init__(self, master, palette: dict, state_code: str):
        super().__init__(
            master,
            width=74,
            height=22,
            bg=palette["bg_card"],
            highlightthickness=0,
            bd=0
        )
        fg_color, bg_tint, _ = get_state_colors(palette, state_code)
        self.create_polygon(
            2, 20, 2, 14, 24, 12, 48, 13, 72, 10, 72, 20,
            fill=bg_tint,
            outline=""
        )
        self.create_line(
            2, 14, 24, 12, 48, 13, 72, 10,
            fill=fg_color,
            width=2.2,
            smooth=True
        )

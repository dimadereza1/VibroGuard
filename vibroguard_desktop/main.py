import customtkinter as ctk
from api_client import VibroGuardClient
from theme import get_palette
from views.add_sensor_view import AddSensorView
from views.auth_views import LoginView, RegisterView, VerifyView
from views.dashboard_view import DashboardView
from views.detail_view import SensorDetailView
from views.landing_view import LandingView


class VibroGuardApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.client = VibroGuardClient()
        ctk.set_appearance_mode(self.client.theme)

        self.title("VibroGuard IoT — Предиктивний моніторинг обладнання")
        self.geometry("1160x760")
        self.minsize(780, 580)

        self.current_view_name = "dashboard" if self.client.is_authenticated else "landing"
        self.current_view_kwargs = {}
        self.active_view = None
        self._toast_after = None

        self._build_layout()
        self.refresh_navbar()
        self.show_view(self.current_view_name)

    def _build_layout(self):
        p = get_palette(self.client.theme)
        self.configure(fg_color=p["bg_main"])

        # Top navigation bar
        self.topbar = ctk.CTkFrame(
            self,
            height=64,
            fg_color=p["bg_topbar"],
            border_color=p["border_subtle"],
            border_width=1,
            corner_radius=0
        )
        self.topbar.pack(fill="x", side="top")
        self.topbar.pack_propagate(False)

        topbar_inner = ctk.CTkFrame(self.topbar, fg_color="transparent")
        topbar_inner.pack(fill="both", expand=True, padx=24)

        # Brand
        brand = ctk.CTkFrame(topbar_inner, fg_color="transparent", cursor="hand2")
        brand.pack(side="left", pady=12)
        brand.bind("<Button-1>", lambda _e: self.show_view("landing"))

        b_icon = ctk.CTkFrame(brand, width=36, height=36, fg_color=p["blue_bg"], corner_radius=9)
        b_icon.pack(side="left", padx=(0, 10))
        b_icon.pack_propagate(False)
        b_icon_lbl = ctk.CTkLabel(b_icon, text="∿", font=ctk.CTkFont(size=20, weight="bold"), text_color=p["blue_text"])
        b_icon_lbl.place(relx=0.5, rely=0.5, anchor="center")
        b_icon.bind("<Button-1>", lambda _e: self.show_view("landing"))
        b_icon_lbl.bind("<Button-1>", lambda _e: self.show_view("landing"))

        b_txt = ctk.CTkFrame(brand, fg_color="transparent")
        b_txt.pack(side="left")
        t1 = ctk.CTkLabel(b_txt, text="VibroGuard", font=ctk.CTkFont(family="Inter", size=15, weight="bold"), text_color=p["text_primary"])
        t1.pack(anchor="w")
        t2 = ctk.CTkLabel(b_txt, text="Industrial IoT Desktop", font=ctk.CTkFont(family="Inter", size=10), text_color=p["text_secondary"])
        t2.pack(anchor="w")
        t1.bind("<Button-1>", lambda _e: self.show_view("landing"))
        t2.bind("<Button-1>", lambda _e: self.show_view("landing"))

        # Nav links container
        self.nav_links_frame = ctk.CTkFrame(topbar_inner, fg_color="transparent")
        self.nav_links_frame.pack(side="left", padx=(28, 0))

        # Right actions container
        self.nav_right_frame = ctk.CTkFrame(topbar_inner, fg_color="transparent")
        self.nav_right_frame.pack(side="right")

        # Toast notification bar (hidden by default)
        self.toast_frame = ctk.CTkFrame(self, corner_radius=10, border_width=1)
        self.toast_label = ctk.CTkLabel(self.toast_frame, text="", font=ctk.CTkFont(family="Inter", size=12, weight="bold"))
        self.toast_label.pack(padx=16, pady=8)

        # Main view host
        self.view_host = ctk.CTkFrame(self, fg_color=p["bg_main"], corner_radius=0)
        self.view_host.pack(fill="both", expand=True)

    def refresh_navbar(self):
        p = get_palette(self.client.theme)

        for w in self.nav_links_frame.winfo_children():
            w.destroy()
        for w in self.nav_right_frame.winfo_children():
            w.destroy()

        self._nav_btn(self.nav_links_frame, "Головна", "landing")
        if self.client.is_authenticated:
            self._nav_btn(self.nav_links_frame, "Мої датчики", "dashboard")
            self._nav_btn(self.nav_links_frame, "+ Додати датчик", "add_sensor")

        # Theme switcher button
        theme_btn_text = "☀ Світла" if self.client.theme == "dark" else "☾ Темна"
        ctk.CTkButton(
            self.nav_right_frame,
            text=theme_btn_text,
            width=92,
            height=32,
            fg_color=p["bg_card"],
            hover_color=p["bg_elevated"],
            text_color=p["text_primary"],
            border_color=p["border_subtle"],
            border_width=1,
            corner_radius=8,
            font=ctk.CTkFont(family="Inter", size=12, weight="bold"),
            command=self.toggle_theme
        ).pack(side="left", padx=(0, 10))

        if self.client.is_authenticated:
            user_name = self.client.user.get("name") or self.client.user.get("email", "")
            pill = ctk.CTkFrame(
                self.nav_right_frame,
                fg_color=p["bg_card"],
                border_color=p["border_subtle"],
                border_width=1,
                corner_radius=999
            )
            pill.pack(side="left", padx=(0, 10))
            ctk.CTkLabel(
                pill,
                text=f"●  {user_name}",
                font=ctk.CTkFont(family="Inter", size=12),
                text_color=p["text_secondary"]
            ).pack(padx=12, pady=4)

            ctk.CTkButton(
                self.nav_right_frame,
                text="Вийти",
                width=70,
                height=32,
                fg_color="transparent",
                hover_color=p["bg_elevated"],
                text_color=p["text_secondary"],
                border_color=p["border_subtle"],
                border_width=1,
                corner_radius=8,
                font=ctk.CTkFont(family="Inter", size=12, weight="bold"),
                command=self._on_logout
            ).pack(side="left")
        else:
            ctk.CTkButton(
                self.nav_right_frame,
                text="Увійти",
                width=76,
                height=32,
                fg_color="transparent",
                hover_color=p["bg_elevated"],
                text_color=p["text_secondary"],
                border_color=p["border_subtle"],
                border_width=1,
                corner_radius=8,
                font=ctk.CTkFont(family="Inter", size=12, weight="bold"),
                command=lambda: self.show_view("login")
            ).pack(side="left", padx=(0, 8))

            ctk.CTkButton(
                self.nav_right_frame,
                text="Реєстрація",
                width=96,
                height=32,
                fg_color=p["blue"],
                hover_color=p["blue_hover"],
                corner_radius=8,
                font=ctk.CTkFont(family="Inter", size=12, weight="bold"),
                command=lambda: self.show_view("register")
            ).pack(side="left")

    def _nav_btn(self, parent, text: str, target_view: str):
        p = get_palette(self.client.theme)
        is_active = self.current_view_name == target_view
        ctk.CTkButton(
            parent,
            text=text,
            height=32,
            width=96,
            fg_color=p["bg_elevated"] if is_active else "transparent",
            hover_color=p["bg_elevated"],
            text_color=p["text_primary"] if is_active else p["text_secondary"],
            corner_radius=8,
            font=ctk.CTkFont(family="Inter", size=13, weight="bold"),
            command=lambda: self.show_view(target_view)
        ).pack(side="left", padx=3)

    def toggle_theme(self):
        next_theme = "light" if self.client.theme == "dark" else "dark"
        self.client.set_theme(next_theme)
        ctk.set_appearance_mode(next_theme)

        # Rebuild chrome & current view with updated palette
        self.topbar.destroy()
        self.toast_frame.destroy()
        self.view_host.destroy()
        self._build_layout()
        self.refresh_navbar()
        self.show_view(self.current_view_name, **self.current_view_kwargs)

    def show_view(self, view_name: str, **kwargs):
        if view_name in ("dashboard", "add_sensor", "detail") and not self.client.is_authenticated:
            view_name = "login"
            kwargs = {}

        self.current_view_name = view_name
        self.current_view_kwargs = kwargs
        self.refresh_navbar()

        if self.active_view is not None:
            self.active_view.destroy()
            self.active_view = None

        if view_name == "landing":
            self.active_view = LandingView(self.view_host, self)
        elif view_name == "register":
            self.active_view = RegisterView(self.view_host, self)
        elif view_name == "login":
            self.active_view = LoginView(self.view_host, self)
        elif view_name == "verify":
            self.active_view = VerifyView(self.view_host, self, kwargs.get("verification_data", {}))
        elif view_name == "dashboard":
            self.active_view = DashboardView(self.view_host, self)
        elif view_name == "add_sensor":
            self.active_view = AddSensorView(self.view_host, self)
        elif view_name == "detail":
            self.active_view = SensorDetailView(self.view_host, self, kwargs["sensor_id"])

        if self.active_view is not None:
            self.active_view.pack(fill="both", expand=True)

    def show_toast(self, message: str, level: str = "info"):
        p = get_palette(self.client.theme)
        colors = {
            "success": (p["green_bg"], p["green_border"], p["green"]),
            "error": (p["red_bg"], p["red_border"], p["red"]),
            "info": (p["blue_bg"], p["blue"], p["blue_text"]),
        }
        bg, border, fg = colors.get(level, colors["info"])
        self.toast_frame.configure(fg_color=bg, border_color=border)
        self.toast_label.configure(text=message, text_color=fg)
        self.toast_frame.pack(fill="x", padx=28, pady=(12, 0), before=self.view_host)

        if self._toast_after:
            try:
                self.after_cancel(self._toast_after)
            except Exception:
                pass
        self._toast_after = self.after(4500, self.toast_frame.pack_forget)

    def _on_logout(self):
        self.client.logout()
        self.refresh_navbar()
        self.show_toast("Ви вийшли з облікового запису.", "info")
        self.show_view("landing")


if __name__ == "__main__":
    app = VibroGuardApp()
    app.mainloop()

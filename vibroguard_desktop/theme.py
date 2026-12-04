PALETTES = {
    "dark": {
        "mode": "dark",
        "bg_main": "#0B111A",
        "bg_topbar": "#0E1622",
        "bg_card": "#131C28",
        "bg_card_hover": "#182434",
        "bg_elevated": "#1A2536",
        "bg_input": "#0B111A",
        "border_subtle": "#202E42",
        "text_primary": "#F8FAFC",
        "text_secondary": "#8B9BB4",
        "text_muted": "#64748B",
        "track_bg": "#1E293B",
        "tick_color": "#94A3B8",

        "green": "#10B981",
        "green_bg": "#102826",
        "green_border": "#195243",

        "amber": "#F59E0B",
        "amber_bg": "#2A2318",
        "amber_border": "#63481A",

        "red": "#EF4444",
        "red_bg": "#2B1820",
        "red_border": "#64242B",

        "blue": "#2563EB",
        "blue_hover": "#1D4ED8",
        "blue_bg": "#13233E",
        "blue_text": "#60A5FA",
        "chart_grid": "#1E293B",
    },
    "light": {
        "mode": "light",
        "bg_main": "#F1F5F9",
        "bg_topbar": "#FFFFFF",
        "bg_card": "#FFFFFF",
        "bg_card_hover": "#F8FAFC",
        "bg_elevated": "#E2E8F0",
        "bg_input": "#F8FAFC",
        "border_subtle": "#CBD5E1",
        "text_primary": "#0F172A",
        "text_secondary": "#475569",
        "text_muted": "#64748B",
        "track_bg": "#E2E8F0",
        "tick_color": "#334155",

        "green": "#059669",
        "green_bg": "#ECFDF5",
        "green_border": "#6EE7B7",

        "amber": "#D97706",
        "amber_bg": "#FFFBEB",
        "amber_border": "#FCD34D",

        "red": "#DC2626",
        "red_bg": "#FEF2F2",
        "red_border": "#FCA5A5",

        "blue": "#2563EB",
        "blue_hover": "#1D4ED8",
        "blue_bg": "#EFF6FF",
        "blue_text": "#1D4ED8",
        "chart_grid": "#E2E8F0",
    },
}


def get_palette(theme_name: str) -> dict:
    return PALETTES.get(theme_name, PALETTES["dark"])


def get_state_colors(palette: dict, state_code: str) -> tuple[str, str, str]:
    if state_code == "critical":
        return palette["red"], palette["red_bg"], palette["red_border"]
    if state_code == "warning":
        return palette["amber"], palette["amber_bg"], palette["amber_border"]
    return palette["green"], palette["green_bg"], palette["green_border"]

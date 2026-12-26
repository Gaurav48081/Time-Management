# ─────────────────────────────────────────────────────────
# config.py — Application-wide configuration
# ─────────────────────────────────────────────────────────

# ── MySQL Database ──────────────────────────────────────
DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "1234567899",
    "database": "time_management_db",
}

# ── SMTP / Email Defaults ──────────────────────────────
SMTP_DEFAULTS = {
    "server": "smtp.gmail.com",
    "port": 465,
    "sender": "",
    "password": "",
    "recipient": "",
}

# ── Task Categories ────────────────────────────────────
CATEGORIES = [
    "Study",
    "Work",
    "Exercise",
    "Social Media",
    "Entertainment",
    "Break",
    "Household",
    "Commute",
    "Other",
]

# Categories that are automatically flagged as *unproductive*
UNPRODUCTIVE_CATEGORIES = {"Social Media", "Entertainment"}

# Categories that are automatically flagged as *productive*
PRODUCTIVE_CATEGORIES = {"Study", "Work", "Exercise"}

# ── Theme Colors ───────────────────────────────────────
COLORS = {
    "bg_dark":       "#0f0f23",
    "bg_sidebar":    "#16213e",
    "bg_card":       "#1a1a3e",
    "bg_input":      "#1e2747",
    "accent":        "#e94560",
    "accent_hover":  "#ff6b81",
    "success":       "#2ecc71",
    "success_dark":  "#27ae60",
    "warning":       "#f39c12",
    "danger":        "#e74c3c",
    "text_primary":  "#ecf0f1",
    "text_secondary":"#8e9aaf",
    "text_muted":    "#5c6b7a",
    "border":        "#2a3a5c",
    "highlight":     "#e945601a",
}

# ── Fonts ──────────────────────────────────────────────
FONTS = {
    "heading":   ("Segoe UI", 22, "bold"),
    "subheading":("Segoe UI", 16, "bold"),
    "body":      ("Segoe UI", 12),
    "body_bold": ("Segoe UI", 12, "bold"),
    "small":     ("Segoe UI", 10),
    "tiny":      ("Segoe UI", 9),
    "mono":      ("Consolas", 11),
}

# ── App Meta ───────────────────────────────────────────
APP_TITLE = "Smart Time Manager"
APP_GEOMETRY = "1200x750"
APP_MIN_SIZE = (1000, 650)

# ── Productivity formula ───────────────────────────────
# Productivity (%) = (Productive Time / Total Time) × 100
# A task is "productive" if its is_productive flag is True.

# ── Time-waste detection threshold (minutes) ───────────
WASTE_THRESHOLD_MINUTES = 120  # flag if unproductive > 2 h/day

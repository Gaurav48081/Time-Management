# ─────────────────────────────────────────────────────────
# views/app.py — Main application window with sidebar nav
# ─────────────────────────────────────────────────────────

import tkinter as tk
from config import COLORS, FONTS, APP_TITLE, APP_GEOMETRY, APP_MIN_SIZE
from views.widgets import SidebarButton
from views.dashboard import DashboardView
from views.task_form import TaskFormView
from views.task_list import TaskListView
from views.goals import GoalsView
from views.reports import ReportsView
from views.settings import SettingsView


class TimeManagementApp:
    """Root application — dark themed window with sidebar navigation."""

    NAV_ITEMS = [
        ("Dashboard",  "📊"),
        ("Add Task",   "➕"),
        ("View Tasks", "📋"),
        ("Goals",      "🎯"),
        ("Reports",    "📈"),
        ("Settings",   "⚙️"),
    ]

    def __init__(self, db_manager):
        self.db = db_manager

        # ── Root window ────────────────────────────────
        self.root = tk.Tk()
        self.root.title(APP_TITLE)
        self.root.geometry(APP_GEOMETRY)
        self.root.minsize(*APP_MIN_SIZE)
        self.root.configure(bg=COLORS["bg_dark"])

        # Try to set icon (ignore if missing)
        try:
            self.root.iconbitmap("assets/icon.ico")
        except Exception:
            pass

        # ── Sidebar ────────────────────────────────────
        self.sidebar = tk.Frame(
            self.root, bg=COLORS["bg_sidebar"], width=220,
        )
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        # Logo / brand
        brand = tk.Frame(self.sidebar, bg=COLORS["bg_sidebar"])
        brand.pack(fill="x", pady=(24, 20), padx=16)
        tk.Label(
            brand, text="⏱", font=("Segoe UI Emoji", 28),
            bg=COLORS["bg_sidebar"], fg=COLORS["accent"],
        ).pack(side="left")
        tk.Label(
            brand, text="TimeTrack", font=FONTS["subheading"],
            bg=COLORS["bg_sidebar"], fg=COLORS["text_primary"],
        ).pack(side="left", padx=(8, 0))

        # Nav buttons
        self.nav_buttons: list[SidebarButton] = []
        for idx, (label, icon) in enumerate(self.NAV_ITEMS):
            btn = SidebarButton(
                self.sidebar, text=label, icon=icon,
                command=lambda i=idx: self._navigate(i),
            )
            btn.pack(fill="x")
            self.nav_buttons.append(btn)

        # ── Content area ───────────────────────────────
        self.content = tk.Frame(self.root, bg=COLORS["bg_dark"])
        self.content.pack(side="left", fill="both", expand=True)

        # ── View instances ─────────────────────────────
        self.views: dict[int, tk.Frame] = {}
        self._current_view = -1

        # Start on Dashboard
        self._navigate(0)

    # ── Navigation ─────────────────────────────────────

    def _navigate(self, index: int):
        if index == self._current_view:
            return
        # Update sidebar active state
        for i, btn in enumerate(self.nav_buttons):
            btn.set_active(i == index)
        self._current_view = index

        # Clear content area
        for w in self.content.winfo_children():
            w.destroy()

        # Build the selected view
        view_builders = [
            self._build_dashboard,
            self._build_task_form,
            self._build_task_list,
            self._build_goals,
            self._build_reports,
            self._build_settings,
        ]
        view_builders[index]()

    def _build_dashboard(self):
        DashboardView(self.content, self.db, navigate_cb=self._navigate).pack(
            fill="both", expand=True
        )

    def _build_task_form(self):
        TaskFormView(self.content, self.db, on_save=lambda: self._navigate(2)).pack(
            fill="both", expand=True
        )

    def _build_task_list(self):
        TaskListView(self.content, self.db).pack(fill="both", expand=True)

    def _build_goals(self):
        GoalsView(self.content, self.db).pack(fill="both", expand=True)

    def _build_reports(self):
        ReportsView(self.content, self.db).pack(fill="both", expand=True)

    def _build_settings(self):
        SettingsView(self.content, self.db).pack(fill="both", expand=True)

    # ── Run ────────────────────────────────────────────

    def run(self):
        self.root.mainloop()

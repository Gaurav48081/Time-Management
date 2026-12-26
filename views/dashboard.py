# ─────────────────────────────────────────────────────────
# views/dashboard.py — Home dashboard with summary cards
# ─────────────────────────────────────────────────────────

import tkinter as tk
from datetime import date
from config import COLORS, FONTS
from views.widgets import Card, StyledButton
from analysis.productivity import (
    tasks_to_dataframe, daily_summary, calculate_productivity,
    detect_time_waste, goal_progress,
)
from analysis.suggestions import generate_suggestions


class DashboardView(tk.Frame):
    """Dashboard showing today's stats, suggestions, and recent activity."""

    def __init__(self, parent, db_manager, navigate_cb=None, **kw):
        super().__init__(parent, bg=COLORS["bg_dark"], **kw)
        self.db = db_manager
        self.navigate = navigate_cb
        self._build()

    def _build(self):
        today = date.today()
        rows = self.db.get_tasks_by_date(today)
        df = tasks_to_dataframe(rows)
        summary = daily_summary(df, today)
        goals = self.db.get_goals(today)
        gp = goal_progress(df, goals, today) if goals else []
        suggestions = generate_suggestions(summary, gp)
        warnings = detect_time_waste(df, today)

        # ── Header ─────────────────────────────────────
        header = tk.Frame(self, bg=COLORS["bg_dark"])
        header.pack(fill="x", padx=30, pady=(24, 0))

        tk.Label(
            header, text=f"Good {'morning' if __import__('datetime').datetime.now().hour < 12 else 'afternoon' if __import__('datetime').datetime.now().hour < 17 else 'evening'}!",
            font=FONTS["heading"], bg=COLORS["bg_dark"],
            fg=COLORS["text_primary"],
        ).pack(side="left")

        tk.Label(
            header, text=today.strftime("%A, %B %d, %Y"),
            font=FONTS["body"], bg=COLORS["bg_dark"],
            fg=COLORS["text_secondary"],
        ).pack(side="right")

        # ── Summary cards ──────────────────────────────
        cards_frame = tk.Frame(self, bg=COLORS["bg_dark"])
        cards_frame.pack(fill="x", padx=30, pady=(20, 0))
        cards_frame.columnconfigure((0, 1, 2, 3), weight=1, uniform="card")

        total_hrs = round(summary["total_minutes"] / 60, 1)
        prod_hrs = round(summary["productive_minutes"] / 60, 1)

        card_data = [
            ("📋", "Tasks Today",        summary["task_count"],       COLORS["accent"]),
            ("⏱",  "Total Hours",         f"{total_hrs}h",             COLORS["warning"]),
            ("✅", "Productive Hours",    f"{prod_hrs}h",              COLORS["success"]),
            ("📊", "Productivity",        f"{summary['productivity_pct']}%", COLORS["accent"]),
        ]
        self._cards = []
        for col, (icon, title, value, accent) in enumerate(card_data):
            c = Card(cards_frame, title=title, value=value, icon=icon, accent=accent)
            c.grid(row=0, column=col, padx=8, sticky="nsew")
            self._cards.append(c)

        # ── Two-column body ────────────────────────────
        body = tk.Frame(self, bg=COLORS["bg_dark"])
        body.pack(fill="both", expand=True, padx=30, pady=(20, 20))
        body.columnconfigure(0, weight=3)
        body.columnconfigure(1, weight=2)

        # Left column — recent activity
        left = tk.Frame(body, bg=COLORS["bg_card"],
                        highlightbackground=COLORS["border"],
                        highlightthickness=1)
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 10))

        tk.Label(
            left, text="  Recent Activity", font=FONTS["subheading"],
            bg=COLORS["bg_card"], fg=COLORS["text_primary"], anchor="w",
        ).pack(fill="x", padx=16, pady=(14, 6))

        if rows:
            for task in rows[:6]:
                self._task_row(left, task)
        else:
            tk.Label(
                left, text="No tasks logged today.\nClick 'Add Task' to start!",
                font=FONTS["body"], bg=COLORS["bg_card"],
                fg=COLORS["text_muted"], justify="center",
            ).pack(expand=True)

        # Quick add button
        btn_frame = tk.Frame(left, bg=COLORS["bg_card"])
        btn_frame.pack(fill="x", padx=16, pady=12)
        StyledButton(
            btn_frame, text="＋ Add Task", width=140, height=36,
            command=lambda: self.navigate(1) if self.navigate else None,
        ).pack(side="left")

        # Right column — suggestions & warnings
        right = tk.Frame(body, bg=COLORS["bg_card"],
                         highlightbackground=COLORS["border"],
                         highlightthickness=1)
        right.grid(row=0, column=1, sticky="nsew")

        tk.Label(
            right, text="💡 Smart Suggestions", font=FONTS["subheading"],
            bg=COLORS["bg_card"], fg=COLORS["text_primary"], anchor="w",
        ).pack(fill="x", padx=16, pady=(14, 6))

        # Warnings first
        for w in warnings:
            tk.Label(
                right, text=w, font=FONTS["small"],
                bg=COLORS["bg_card"], fg=COLORS["warning"],
                anchor="w", wraplength=280, justify="left",
            ).pack(fill="x", padx=16, pady=2)

        # Suggestions
        for tip in suggestions:
            # Strip markdown bold markers for Tkinter
            clean_tip = tip.replace("**", "")
            tk.Label(
                right, text=clean_tip, font=FONTS["small"],
                bg=COLORS["bg_card"], fg=COLORS["text_secondary"],
                anchor="w", wraplength=280, justify="left",
            ).pack(fill="x", padx=16, pady=3)

    def _task_row(self, parent, task):
        """Render a single task row in the recent activity list."""
        row = tk.Frame(parent, bg=COLORS["bg_card"])
        row.pack(fill="x", padx=16, pady=3)

        # Productive indicator dot
        dot_color = COLORS["success"] if task.get("is_productive") else COLORS["danger"]
        tk.Label(
            row, text="●", font=("Segoe UI", 8),
            bg=COLORS["bg_card"], fg=dot_color,
        ).pack(side="left", padx=(0, 8))

        tk.Label(
            row, text=task["name"], font=FONTS["body"],
            bg=COLORS["bg_card"], fg=COLORS["text_primary"], anchor="w",
        ).pack(side="left", fill="x", expand=True)

        tk.Label(
            row, text=f"{task['duration_minutes']} min",
            font=FONTS["small"], bg=COLORS["bg_card"],
            fg=COLORS["text_muted"],
        ).pack(side="right", padx=(8, 0))

        tk.Label(
            row, text=task["category"], font=FONTS["tiny"],
            bg=COLORS["bg_card"], fg=COLORS["accent"],
        ).pack(side="right")

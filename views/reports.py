# ─────────────────────────────────────────────────────────
# views/reports.py — Visualisations (Matplotlib in Tkinter)
# ─────────────────────────────────────────────────────────

import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date, timedelta, datetime as _dt
from config import COLORS, FONTS
from views.widgets import StyledButton
from analysis.productivity import (
    tasks_to_dataframe, category_breakdown, productivity_trend,
)
from analysis.export import export_to_csv

import matplotlib
matplotlib.use("TkAgg")
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib.pyplot as plt


# Chart palette
CHART_COLORS = [
    "#e94560", "#2ecc71", "#3498db", "#f39c12",
    "#9b59b6", "#1abc9c", "#e67e22", "#e74c3c", "#34495e",
]


class ReportsView(tk.Frame):
    def __init__(self, parent, db_manager, **kw):
        super().__init__(parent, bg=COLORS["bg_dark"], **kw)
        self.db = db_manager
        self._build()

    def _build(self):
        tk.Label(self, text="📈  Reports & Visualizations",
                 font=FONTS["heading"], bg=COLORS["bg_dark"],
                 fg=COLORS["text_primary"]).pack(anchor="w", padx=30, pady=(24, 8))

        # Controls bar
        ctrl = tk.Frame(self, bg=COLORS["bg_card"],
                        highlightbackground=COLORS["border"], highlightthickness=1)
        ctrl.pack(fill="x", padx=30, pady=(0, 10))
        inner = tk.Frame(ctrl, bg=COLORS["bg_card"])
        inner.pack(padx=16, pady=10)

        tk.Label(inner, text="From:", font=FONTS["body"], bg=COLORS["bg_card"],
                 fg=COLORS["text_secondary"]).pack(side="left")
        self.from_var = tk.StringVar(value=str(date.today() - timedelta(days=7)))
        tk.Entry(inner, textvariable=self.from_var, width=12, font=FONTS["small"],
                 bg=COLORS["bg_input"], fg=COLORS["text_primary"], relief="flat",
                 highlightbackground=COLORS["border"], highlightthickness=1
                 ).pack(side="left", padx=(4, 12), ipady=3)

        tk.Label(inner, text="To:", font=FONTS["body"], bg=COLORS["bg_card"],
                 fg=COLORS["text_secondary"]).pack(side="left")
        self.to_var = tk.StringVar(value=str(date.today()))
        tk.Entry(inner, textvariable=self.to_var, width=12, font=FONTS["small"],
                 bg=COLORS["bg_input"], fg=COLORS["text_primary"], relief="flat",
                 highlightbackground=COLORS["border"], highlightthickness=1
                 ).pack(side="left", padx=(4, 12), ipady=3)

        StyledButton(inner, text="📊 Generate", width=120, height=34,
                     command=self._generate, bg=COLORS["accent"],
                     hover_bg=COLORS["accent_hover"]).pack(side="left", padx=4)

        StyledButton(inner, text="💾 Export CSV", width=130, height=34,
                     command=self._export, bg=COLORS["success"],
                     hover_bg=COLORS["success_dark"]).pack(side="left", padx=4)

        StyledButton(inner, text="🖼 Save PNG", width=120, height=34,
                     command=self._save_png, bg=COLORS["bg_sidebar"],
                     hover_bg=COLORS["border"]).pack(side="left", padx=4)

        # Notebook for chart tabs
        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill="both", expand=True, padx=30, pady=(0, 20))

        style = ttk.Style()
        style.configure("TNotebook", background=COLORS["bg_dark"])
        style.configure("TNotebook.Tab", background=COLORS["bg_sidebar"],
                        foreground=COLORS["text_primary"], font=FONTS["body"],
                        padding=[12, 6])
        style.map("TNotebook.Tab",
                  background=[("selected", COLORS["bg_card"])],
                  foreground=[("selected", COLORS["accent"])])

        self.pie_frame = tk.Frame(self.notebook, bg=COLORS["bg_card"])
        self.bar_frame = tk.Frame(self.notebook, bg=COLORS["bg_card"])
        self.line_frame = tk.Frame(self.notebook, bg=COLORS["bg_card"])

        self.notebook.add(self.pie_frame, text="  🥧 Pie Chart  ")
        self.notebook.add(self.bar_frame, text="  📊 Bar Graph  ")
        self.notebook.add(self.line_frame, text="  📈 Line Graph  ")

        self._figures = []
        self._generate()

    def _get_dates(self):
        try:
            sd = _dt.strptime(self.from_var.get(), "%Y-%m-%d").date()
            ed = _dt.strptime(self.to_var.get(), "%Y-%m-%d").date()
            return sd, ed
        except ValueError:
            messagebox.showwarning("Date", "Dates must be YYYY-MM-DD.")
            return None, None

    def _generate(self):
        sd, ed = self._get_dates()
        if sd is None:
            return
        rows = self.db.get_all_tasks(start_date=sd, end_date=ed)
        df = tasks_to_dataframe(rows)
        self._rows = rows
        self._figures.clear()

        self._draw_pie(df)
        self._draw_bar(df)
        self._draw_line(df, (ed - sd).days + 1)

    def _embed_figure(self, parent, fig):
        for w in parent.winfo_children():
            w.destroy()
        canvas = FigureCanvasTkAgg(fig, master=parent)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)
        self._figures.append(fig)

    # ── Pie Chart ──────────────────────────────────────
    def _draw_pie(self, df):
        fig = Figure(figsize=(6, 4.5), dpi=100, facecolor=COLORS["bg_card"])
        ax = fig.add_subplot(111)
        ax.set_facecolor(COLORS["bg_card"])

        breakdown = category_breakdown(df)
        if not breakdown:
            ax.text(0.5, 0.5, "No data for this period",
                    ha="center", va="center", fontsize=14,
                    color=COLORS["text_muted"])
        else:
            labels = list(breakdown.keys())
            sizes = list(breakdown.values())
            colors = CHART_COLORS[:len(labels)]
            wedges, texts, autotexts = ax.pie(
                sizes, labels=labels, autopct="%1.1f%%",
                colors=colors, startangle=140,
                textprops={"color": COLORS["text_primary"], "fontsize": 9},
            )
            for at in autotexts:
                at.set_fontsize(8)
                at.set_color("white")
            ax.set_title("Time Distribution by Category",
                         color=COLORS["text_primary"], fontsize=13, pad=12)

        fig.tight_layout()
        self._embed_figure(self.pie_frame, fig)

    # ── Bar Graph ──────────────────────────────────────
    def _draw_bar(self, df):
        fig = Figure(figsize=(6, 4.5), dpi=100, facecolor=COLORS["bg_card"])
        ax = fig.add_subplot(111)
        ax.set_facecolor(COLORS["bg_card"])

        breakdown = category_breakdown(df)
        if not breakdown:
            ax.text(0.5, 0.5, "No data", ha="center", va="center",
                    fontsize=14, color=COLORS["text_muted"])
        else:
            cats = list(breakdown.keys())
            vals = [v / 60 for v in breakdown.values()]
            bars = ax.bar(cats, vals, color=CHART_COLORS[:len(cats)], width=0.6)
            ax.set_ylabel("Hours", color=COLORS["text_primary"], fontsize=11)
            ax.set_title("Category-wise Comparison",
                         color=COLORS["text_primary"], fontsize=13, pad=12)
            ax.tick_params(colors=COLORS["text_secondary"], labelsize=9)
            ax.spines["bottom"].set_color(COLORS["border"])
            ax.spines["left"].set_color(COLORS["border"])
            ax.spines["top"].set_visible(False)
            ax.spines["right"].set_visible(False)
            for bar, val in zip(bars, vals):
                ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.05,
                        f"{val:.1f}h", ha="center", va="bottom",
                        color=COLORS["text_primary"], fontsize=9)

        plt.setp(ax.get_xticklabels(), rotation=30, ha="right")
        fig.tight_layout()
        self._embed_figure(self.bar_frame, fig)

    # ── Line Graph ─────────────────────────────────────
    def _draw_line(self, df, days):
        fig = Figure(figsize=(6, 4.5), dpi=100, facecolor=COLORS["bg_card"])
        ax = fig.add_subplot(111)
        ax.set_facecolor(COLORS["bg_card"])

        dates, pcts = productivity_trend(df, days=days)
        if not any(pcts):
            ax.text(0.5, 0.5, "No data", ha="center", va="center",
                    fontsize=14, color=COLORS["text_muted"])
        else:
            ax.plot(dates, pcts, color=COLORS["accent"], linewidth=2,
                    marker="o", markersize=5, markerfacecolor=COLORS["accent_hover"])
            ax.fill_between(dates, pcts, alpha=0.15, color=COLORS["accent"])
            ax.set_ylabel("Productivity %", color=COLORS["text_primary"], fontsize=11)
            ax.set_title("Productivity Trend",
                         color=COLORS["text_primary"], fontsize=13, pad=12)
            ax.set_ylim(0, 105)
            ax.tick_params(colors=COLORS["text_secondary"], labelsize=9)
            ax.spines["bottom"].set_color(COLORS["border"])
            ax.spines["left"].set_color(COLORS["border"])
            ax.spines["top"].set_visible(False)
            ax.spines["right"].set_visible(False)

        fig.autofmt_xdate(rotation=30)
        fig.tight_layout()
        self._embed_figure(self.line_frame, fig)

    # ── Export / Save ──────────────────────────────────
    def _export(self):
        sd, ed = self._get_dates()
        if sd is None:
            return
        rows = self.db.get_all_tasks(start_date=sd, end_date=ed)
        export_to_csv(rows)

    def _save_png(self):
        from tkinter import filedialog
        if not self._figures:
            messagebox.showinfo("Save", "Generate a report first."); return
        path = filedialog.asksaveasfilename(
            defaultextension=".png",
            filetypes=[("PNG", "*.png")],
            title="Save Chart as PNG",
        )
        if path:
            idx = self.notebook.index(self.notebook.select())
            self._figures[idx].savefig(path, dpi=150,
                                        facecolor=COLORS["bg_card"])
            messagebox.showinfo("Saved", f"Chart saved to:\n{path}")

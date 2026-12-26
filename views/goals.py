# ─────────────────────────────────────────────────────────
# views/goals.py — Goal setting & progress tracking
# ─────────────────────────────────────────────────────────

import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date
from config import COLORS, FONTS, CATEGORIES
from views.widgets import StyledButton, ProgressBar
from analysis.productivity import tasks_to_dataframe, goal_progress


class GoalsView(tk.Frame):
    def __init__(self, parent, db_manager, **kw):
        super().__init__(parent, bg=COLORS["bg_dark"], **kw)
        self.db = db_manager
        self._build()

    def _build(self):
        # ── Scrollable container ───────────────────────
        canvas = tk.Canvas(self, bg=COLORS["bg_dark"], highlightthickness=0)
        scrollbar = ttk.Scrollbar(self, orient="vertical", command=canvas.yview)
        self.scroll_frame = tk.Frame(canvas, bg=COLORS["bg_dark"])

        self.scroll_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        canvas.create_window((0, 0), window=self.scroll_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Bind mousewheel
        canvas.bind_all("<MouseWheel>",
                        lambda e: canvas.yview_scroll(int(-1 * (e.delta / 120)), "units"))

        container = self.scroll_frame

        # ── Header ─────────────────────────────────────
        tk.Label(container, text="🎯  Goals", font=FONTS["heading"],
                 bg=COLORS["bg_dark"], fg=COLORS["text_primary"]
                 ).pack(anchor="w", padx=30, pady=(24, 16))

        # ── Add goal form ──────────────────────────────
        form_card = tk.Frame(container, bg=COLORS["bg_card"],
                             highlightbackground=COLORS["border"], highlightthickness=1)
        form_card.pack(fill="x", padx=30, pady=(0, 16))

        # Row 1: Category + Target
        row1 = tk.Frame(form_card, bg=COLORS["bg_card"])
        row1.pack(fill="x", padx=20, pady=(16, 4))

        tk.Label(row1, text="Category:", font=FONTS["body"],
                 bg=COLORS["bg_card"], fg=COLORS["text_secondary"]).pack(side="left")
        self.cat_var = tk.StringVar(value=CATEGORIES[0])
        ttk.Combobox(row1, textvariable=self.cat_var, values=CATEGORIES,
                     state="readonly", width=14, font=FONTS["small"]
                     ).pack(side="left", padx=(6, 20))

        tk.Label(row1, text="Target (min):", font=FONTS["body"],
                 bg=COLORS["bg_card"], fg=COLORS["text_secondary"]).pack(side="left")
        self.target_var = tk.IntVar(value=60)
        tk.Spinbox(row1, from_=10, to=720, textvariable=self.target_var,
                   width=6, font=FONTS["body"], bg=COLORS["bg_input"],
                   fg=COLORS["text_primary"], relief="flat",
                   highlightbackground=COLORS["border"], highlightthickness=1
                   ).pack(side="left", padx=(6, 0))

        # Row 2: Date + Add button
        row2 = tk.Frame(form_card, bg=COLORS["bg_card"])
        row2.pack(fill="x", padx=20, pady=(4, 16))

        tk.Label(row2, text="Date:", font=FONTS["body"],
                 bg=COLORS["bg_card"], fg=COLORS["text_secondary"]).pack(side="left")
        self.date_var = tk.StringVar(value=str(date.today()))
        tk.Entry(row2, textvariable=self.date_var, width=12, font=FONTS["small"],
                 bg=COLORS["bg_input"], fg=COLORS["text_primary"], relief="flat",
                 highlightbackground=COLORS["border"], highlightthickness=1
                 ).pack(side="left", padx=(6, 20), ipady=3)

        StyledButton(row2, text="＋ Add Goal", width=130, height=34,
                     command=self._add_goal, bg=COLORS["success"],
                     hover_bg=COLORS["success_dark"]).pack(side="left")

        # ── Progress section ───────────────────────────
        tk.Label(container, text="📊  Today's Progress", font=FONTS["subheading"],
                 bg=COLORS["bg_dark"], fg=COLORS["text_primary"]
                 ).pack(anchor="w", padx=30, pady=(8, 8))

        self.progress_frame = tk.Frame(container, bg=COLORS["bg_dark"])
        self.progress_frame.pack(fill="x", padx=30, pady=(0, 16))

        # ── Goal list ──────────────────────────────────
        tk.Label(container, text="📋  All Goals", font=FONTS["subheading"],
                 bg=COLORS["bg_dark"], fg=COLORS["text_primary"]
                 ).pack(anchor="w", padx=30, pady=(4, 6))

        list_frame = tk.Frame(container, bg=COLORS["bg_dark"])
        list_frame.pack(fill="x", padx=30, pady=(0, 10))

        cols = ("ID", "Category", "Target (min)", "Date")
        style = ttk.Style()
        style.configure("Goal.Treeview", background=COLORS["bg_card"],
                        foreground=COLORS["text_primary"], fieldbackground=COLORS["bg_card"],
                        font=FONTS["body"], rowheight=28)
        style.configure("Goal.Treeview.Heading", background=COLORS["bg_sidebar"],
                        foreground=COLORS["text_primary"], font=FONTS["body_bold"])

        self.tree = ttk.Treeview(list_frame, columns=cols, show="headings",
                                 style="Goal.Treeview", height=8)
        for c in cols:
            self.tree.heading(c, text=c)
            self.tree.column(c, width=140, anchor="center")
        self.tree.pack(fill="x")

        btn_f = tk.Frame(container, bg=COLORS["bg_dark"])
        btn_f.pack(padx=30, pady=(8, 24))
        StyledButton(btn_f, text="🗑 Delete Goal", width=140, height=36,
                     command=self._delete_goal, bg=COLORS["danger"]).pack(side="left")

        self._refresh()

    def _refresh(self):
        today = date.today()
        goals = self.db.get_goals(today)
        rows = self.db.get_tasks_by_date(today)
        df = tasks_to_dataframe(rows)
        gp = goal_progress(df, goals, today) if goals else []

        # Update progress cards
        for w in self.progress_frame.winfo_children():
            w.destroy()

        if not gp:
            tk.Label(self.progress_frame, text="No goals set for today. Add one above!",
                     font=FONTS["body"], bg=COLORS["bg_dark"],
                     fg=COLORS["text_muted"]).pack(pady=10)
        else:
            for g in gp:
                card = tk.Frame(self.progress_frame, bg=COLORS["bg_card"],
                                highlightbackground=COLORS["border"], highlightthickness=1)
                card.pack(fill="x", pady=4)
                inner = tk.Frame(card, bg=COLORS["bg_card"])
                inner.pack(fill="x", padx=16, pady=10)
                tk.Label(inner, text=g["category"], font=FONTS["body_bold"],
                         bg=COLORS["bg_card"], fg=COLORS["text_primary"]).pack(side="left")
                tk.Label(inner, text=f"{g['actual_minutes']}/{g['target_minutes']} min  ({g['progress_pct']}%)",
                         font=FONTS["small"], bg=COLORS["bg_card"],
                         fg=COLORS["text_secondary"]).pack(side="right")
                bar_color = COLORS["success"] if g["progress_pct"] >= 100 else COLORS["accent"]
                pb = ProgressBar(card, width=600, height=12, progress=g["progress_pct"],
                                 bar_color=bar_color)
                pb.pack(padx=16, pady=(0, 10))

        # Update tree
        for item in self.tree.get_children():
            self.tree.delete(item)
        all_goals = self.db.get_goals()
        for g in all_goals:
            self.tree.insert("", "end", iid=g["id"],
                             values=(g["id"], g["category"], g["target_minutes"], g["date"]))

    def _add_goal(self):
        try:
            target = self.target_var.get()
            assert target > 0
        except:
            messagebox.showwarning("Validation", "Target must be positive."); return
        try:
            from datetime import datetime as _dt
            gd = _dt.strptime(self.date_var.get().strip(), "%Y-%m-%d").date()
        except ValueError:
            messagebox.showwarning("Validation", "Date must be YYYY-MM-DD."); return
        self.db.add_goal(self.cat_var.get(), target, gd)
        self._refresh()

    def _delete_goal(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showinfo("Select", "Select a goal first."); return
        if messagebox.askyesno("Confirm", "Delete this goal?"):
            self.db.delete_goal(int(sel[0]))
            self._refresh()

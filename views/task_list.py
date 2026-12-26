# ─────────────────────────────────────────────────────────
# views/task_list.py — View, search, edit, delete tasks
# ─────────────────────────────────────────────────────────

import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date, timedelta, datetime as _dt
from config import COLORS, FONTS, CATEGORIES
from views.widgets import StyledButton


class TaskListView(tk.Frame):
    def __init__(self, parent, db_manager, **kw):
        super().__init__(parent, bg=COLORS["bg_dark"], **kw)
        self.db = db_manager
        self._build()

    def _build(self):
        # Header
        tk.Label(self, text="📋  View Tasks", font=FONTS["heading"],
                 bg=COLORS["bg_dark"], fg=COLORS["text_primary"]
                 ).pack(anchor="w", padx=30, pady=(24, 12))

        # Filters bar
        fbar = tk.Frame(self, bg=COLORS["bg_card"],
                        highlightbackground=COLORS["border"], highlightthickness=1)
        fbar.pack(fill="x", padx=30, pady=(0, 10))
        inner = tk.Frame(fbar, bg=COLORS["bg_card"])
        inner.pack(padx=16, pady=10)

        tk.Label(inner, text="Search:", font=FONTS["body"], bg=COLORS["bg_card"],
                 fg=COLORS["text_secondary"]).pack(side="left")
        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", lambda *_: self._refresh())
        tk.Entry(inner, textvariable=self.search_var, width=20, font=FONTS["body"],
                 bg=COLORS["bg_input"], fg=COLORS["text_primary"],
                 insertbackground=COLORS["text_primary"], relief="flat",
                 highlightbackground=COLORS["border"], highlightthickness=1
                 ).pack(side="left", padx=(6, 16), ipady=4)

        tk.Label(inner, text="Category:", font=FONTS["body"], bg=COLORS["bg_card"],
                 fg=COLORS["text_secondary"]).pack(side="left")
        self.cat_var = tk.StringVar(value="All")
        ttk.Combobox(inner, textvariable=self.cat_var, values=["All"] + CATEGORIES,
                     state="readonly", width=14, font=FONTS["small"]
                     ).pack(side="left", padx=(6, 16))
        self.cat_var.trace_add("write", lambda *_: self._refresh())

        tk.Label(inner, text="From:", font=FONTS["body"], bg=COLORS["bg_card"],
                 fg=COLORS["text_secondary"]).pack(side="left")
        self.from_var = tk.StringVar(value=str(date.today() - timedelta(days=30)))
        tk.Entry(inner, textvariable=self.from_var, width=12, font=FONTS["small"],
                 bg=COLORS["bg_input"], fg=COLORS["text_primary"], relief="flat",
                 highlightbackground=COLORS["border"], highlightthickness=1
                 ).pack(side="left", padx=(4, 8), ipady=3)

        tk.Label(inner, text="To:", font=FONTS["body"], bg=COLORS["bg_card"],
                 fg=COLORS["text_secondary"]).pack(side="left")
        self.to_var = tk.StringVar(value=str(date.today()))
        tk.Entry(inner, textvariable=self.to_var, width=12, font=FONTS["small"],
                 bg=COLORS["bg_input"], fg=COLORS["text_primary"], relief="flat",
                 highlightbackground=COLORS["border"], highlightthickness=1
                 ).pack(side="left", padx=(4, 8), ipady=3)

        StyledButton(inner, text="🔍 Filter", width=90, height=32,
                     command=self._refresh, bg=COLORS["accent"],
                     hover_bg=COLORS["accent_hover"]).pack(side="left", padx=4)

        # Treeview
        tree_frame = tk.Frame(self, bg=COLORS["bg_dark"])
        tree_frame.pack(fill="both", expand=True, padx=30, pady=(0, 10))

        cols = ("ID", "Name", "Category", "Duration", "Date", "Productive", "Notes")
        style = ttk.Style()
        style.configure("Task.Treeview", background=COLORS["bg_card"],
                        foreground=COLORS["text_primary"], fieldbackground=COLORS["bg_card"],
                        font=FONTS["body"], rowheight=30)
        style.configure("Task.Treeview.Heading", background=COLORS["bg_sidebar"],
                        foreground=COLORS["text_primary"], font=FONTS["body_bold"])
        style.map("Task.Treeview", background=[("selected", COLORS["accent"])])

        self.tree = ttk.Treeview(tree_frame, columns=cols, show="headings",
                                 style="Task.Treeview", selectmode="browse")
        widths = {"ID": 50, "Name": 180, "Category": 110, "Duration": 80,
                  "Date": 100, "Productive": 90, "Notes": 200}
        for c in cols:
            self.tree.heading(c, text=c)
            self.tree.column(c, width=widths.get(c, 100), anchor="center" if c != "Name" else "w")

        vsb = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=vsb.set)
        self.tree.pack(side="left", fill="both", expand=True)
        vsb.pack(side="right", fill="y")

        # Action buttons
        actions = tk.Frame(self, bg=COLORS["bg_dark"])
        actions.pack(fill="x", padx=30, pady=(0, 20))
        StyledButton(actions, text="✏️ Edit", width=120, height=38,
                     command=self._edit, bg=COLORS["warning"]).pack(side="left", padx=(0, 10))
        StyledButton(actions, text="🗑 Delete", width=120, height=38,
                     command=self._delete, bg=COLORS["danger"]).pack(side="left")

        self._refresh()

    def _refresh(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

        try:
            sd = _dt.strptime(self.from_var.get(), "%Y-%m-%d").date()
            ed = _dt.strptime(self.to_var.get(), "%Y-%m-%d").date()
        except ValueError:
            sd, ed = None, None

        rows = self.db.get_all_tasks(start_date=sd, end_date=ed)
        search = self.search_var.get().lower()
        cat_filter = self.cat_var.get()

        for r in rows:
            if search and search not in r["name"].lower():
                continue
            if cat_filter != "All" and r["category"] != cat_filter:
                continue
            prod = "Yes" if r["is_productive"] else "No"
            notes = (r.get("notes") or "")[:40]
            tag = "prod" if r["is_productive"] else "unprod"
            self.tree.insert("", "end", iid=r["id"],
                             values=(r["id"], r["name"], r["category"],
                                     f"{r['duration_minutes']} min",
                                     r["date"], prod, notes),
                             tags=(tag,))

        self.tree.tag_configure("prod", foreground=COLORS["success"])
        self.tree.tag_configure("unprod", foreground=COLORS["danger"])

    def _get_selected_id(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showinfo("Select", "Please select a task first.")
            return None
        return int(sel[0])

    def _edit(self):
        tid = self._get_selected_id()
        if tid is None:
            return
        task = self.db.get_task_by_id(tid)
        if not task:
            return
        # Open edit form in a top-level window
        win = tk.Toplevel(self)
        win.title("Edit Task")
        win.geometry("600x520")
        win.configure(bg=COLORS["bg_dark"])
        from views.task_form import TaskFormView
        TaskFormView(win, self.db, on_save=lambda: (win.destroy(), self._refresh()),
                     task_data=task).pack(fill="both", expand=True)

    def _delete(self):
        tid = self._get_selected_id()
        if tid is None:
            return
        if messagebox.askyesno("Confirm", f"Delete task #{tid}?"):
            self.db.delete_task(tid)
            self._refresh()

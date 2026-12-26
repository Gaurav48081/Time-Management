# ─────────────────────────────────────────────────────────
# views/task_form.py — Add / Edit task dialog
# ─────────────────────────────────────────────────────────

import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date, datetime as _dt
from config import COLORS, FONTS, CATEGORIES, UNPRODUCTIVE_CATEGORIES, PRODUCTIVE_CATEGORIES


class TaskFormView(tk.Frame):
    def __init__(self, parent, db_manager, on_save=None, task_data=None, **kw):
        super().__init__(parent, bg=COLORS["bg_dark"], **kw)
        self.db = db_manager
        self.on_save = on_save
        self.task_data = task_data
        self._build()

    def _build(self):
        editing = self.task_data is not None
        title = "Edit Task" if editing else "Add New Task"

        tk.Label(self, text=f"{'✏️' if editing else '➕'}  {title}",
                 font=FONTS["heading"], bg=COLORS["bg_dark"],
                 fg=COLORS["text_primary"]).pack(anchor="w", padx=30, pady=(24, 16))

        card = tk.Frame(self, bg=COLORS["bg_card"],
                        highlightbackground=COLORS["border"], highlightthickness=1)
        card.pack(fill="x", padx=30, pady=(0, 20))

        form = tk.Frame(card, bg=COLORS["bg_card"])
        form.pack(padx=30, pady=24)
        form.columnconfigure(1, weight=1, minsize=320)

        e_kw = dict(font=FONTS["body"], bg=COLORS["bg_input"],
                    fg=COLORS["text_primary"], insertbackground=COLORS["text_primary"],
                    relief="flat", highlightbackground=COLORS["border"], highlightthickness=1)

        # Task Name
        self._label(form, "Task Name", 0)
        self.name_var = tk.StringVar(value=self.task_data["name"] if editing else "")
        tk.Entry(form, textvariable=self.name_var, **e_kw).grid(row=0, column=1, sticky="ew", pady=8, ipady=6)

        # Category
        self._label(form, "Category", 1)
        style = ttk.Style(); style.theme_use("clam")
        style.configure("Dark.TCombobox", fieldbackground=COLORS["bg_input"],
                        background=COLORS["bg_input"], foreground=COLORS["text_primary"])
        self.category_var = tk.StringVar(value=self.task_data["category"] if editing else CATEGORIES[0])
        cb = ttk.Combobox(form, textvariable=self.category_var, values=CATEGORIES,
                          state="readonly", font=FONTS["body"], style="Dark.TCombobox")
        cb.grid(row=1, column=1, sticky="ew", pady=8, ipady=4)
        cb.bind("<<ComboboxSelected>>", self._on_cat)

        # Duration
        self._label(form, "Duration (min)", 2)
        self.duration_var = tk.IntVar(value=self.task_data["duration_minutes"] if editing else 30)
        tk.Spinbox(form, from_=1, to=720, textvariable=self.duration_var, font=FONTS["body"],
                   bg=COLORS["bg_input"], fg=COLORS["text_primary"], relief="flat",
                   highlightbackground=COLORS["border"], highlightthickness=1,
                   buttonbackground=COLORS["bg_sidebar"]).grid(row=2, column=1, sticky="ew", pady=8, ipady=4)

        # Date
        self._label(form, "Date (YYYY-MM-DD)", 3)
        self.date_var = tk.StringVar(value=str(self.task_data["date"]) if editing else str(date.today()))
        tk.Entry(form, textvariable=self.date_var, **e_kw).grid(row=3, column=1, sticky="ew", pady=8, ipady=6)

        # Productive
        self.productive_var = tk.BooleanVar(value=self.task_data["is_productive"] if editing else True)
        tk.Checkbutton(form, text="  Productive task", variable=self.productive_var,
                       font=FONTS["body"], bg=COLORS["bg_card"], fg=COLORS["text_primary"],
                       selectcolor=COLORS["bg_input"], activebackground=COLORS["bg_card"]
                       ).grid(row=4, column=1, sticky="w", pady=8)

        # Notes
        self._label(form, "Notes", 5)
        self.notes_text = tk.Text(form, height=3, **e_kw)
        self.notes_text.grid(row=5, column=1, sticky="ew", pady=8)
        if editing and self.task_data.get("notes"):
            self.notes_text.insert("1.0", self.task_data["notes"])

        # Buttons
        from views.widgets import StyledButton
        bf = tk.Frame(form, bg=COLORS["bg_card"])
        bf.grid(row=6, column=0, columnspan=2, pady=(16, 0))
        StyledButton(bf, text="💾  Save", width=160, height=42, command=self._save,
                     bg=COLORS["success"], hover_bg=COLORS["success_dark"]).pack(side="left", padx=(0, 12))
        StyledButton(bf, text="🗑  Clear", width=120, height=42, command=self._clear,
                     bg=COLORS["bg_sidebar"], hover_bg=COLORS["border"]).pack(side="left")

        self._on_cat()

    def _label(self, parent, text, row):
        tk.Label(parent, text=text, font=FONTS["body_bold"], bg=COLORS["bg_card"],
                 fg=COLORS["text_primary"]).grid(row=row, column=0, sticky="w", padx=(0, 20), pady=8)

    def _on_cat(self, event=None):
        cat = self.category_var.get()
        if cat in UNPRODUCTIVE_CATEGORIES:
            self.productive_var.set(False)
        elif cat in PRODUCTIVE_CATEGORIES:
            self.productive_var.set(True)

    def _save(self):
        name = self.name_var.get().strip()
        if not name:
            messagebox.showwarning("Validation", "Task name is required."); return
        try:
            dur = self.duration_var.get()
            assert dur > 0
        except:
            messagebox.showwarning("Validation", "Duration must be positive."); return
        try:
            td = _dt.strptime(self.date_var.get().strip(), "%Y-%m-%d").date()
        except ValueError:
            messagebox.showwarning("Validation", "Date must be YYYY-MM-DD."); return

        notes = self.notes_text.get("1.0", "end-1c").strip()
        if self.task_data:
            self.db.update_task(self.task_data["id"], name=name, category=self.category_var.get(),
                                duration_minutes=dur, date=td, is_productive=self.productive_var.get(), notes=notes)
            messagebox.showinfo("Success", "Task updated!")
        else:
            self.db.add_task(name, self.category_var.get(), dur, td, self.productive_var.get(), notes)
            messagebox.showinfo("Success", "Task added!")
        if self.on_save:
            self.on_save()

    def _clear(self):
        self.name_var.set(""); self.category_var.set(CATEGORIES[0])
        self.duration_var.set(30); self.date_var.set(str(date.today()))
        self.productive_var.set(True); self.notes_text.delete("1.0", "end")

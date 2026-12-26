# ─────────────────────────────────────────────────────────
# views/settings.py — Email & DB config screen
# ─────────────────────────────────────────────────────────

import tkinter as tk
from tkinter import messagebox
from config import COLORS, FONTS
from views.widgets import StyledButton
from email_alerts.alerts import send_alert


class SettingsView(tk.Frame):
    def __init__(self, parent, db_manager, **kw):
        super().__init__(parent, bg=COLORS["bg_dark"], **kw)
        self.db = db_manager
        self._build()

    def _build(self):
        tk.Label(self, text="⚙️  Settings", font=FONTS["heading"],
                 bg=COLORS["bg_dark"], fg=COLORS["text_primary"]
                 ).pack(anchor="w", padx=30, pady=(24, 16))

        # ── DB status ──────────────────────────────────
        status_card = tk.Frame(self, bg=COLORS["bg_card"],
                               highlightbackground=COLORS["border"], highlightthickness=1)
        status_card.pack(fill="x", padx=30, pady=(0, 16))
        sf = tk.Frame(status_card, bg=COLORS["bg_card"])
        sf.pack(padx=20, pady=14)

        try:
            self.db.connect()
            status = "✅  Connected to MySQL"
            color = COLORS["success"]
        except Exception as e:
            status = f"❌  MySQL Error: {e}"
            color = COLORS["danger"]

        tk.Label(sf, text="Database Status:", font=FONTS["body_bold"],
                 bg=COLORS["bg_card"], fg=COLORS["text_primary"]).pack(side="left")
        tk.Label(sf, text=status, font=FONTS["body"],
                 bg=COLORS["bg_card"], fg=color).pack(side="left", padx=(12, 0))

        # ── Email settings ─────────────────────────────
        tk.Label(self, text="📧 Email Alert Configuration", font=FONTS["subheading"],
                 bg=COLORS["bg_dark"], fg=COLORS["text_primary"]
                 ).pack(anchor="w", padx=30, pady=(8, 8))

        email_card = tk.Frame(self, bg=COLORS["bg_card"],
                              highlightbackground=COLORS["border"], highlightthickness=1)
        email_card.pack(fill="x", padx=30, pady=(0, 16))

        ef = tk.Frame(email_card, bg=COLORS["bg_card"])
        ef.pack(padx=30, pady=20)
        ef.columnconfigure(1, weight=1, minsize=320)

        e_kw = dict(font=FONTS["body"], bg=COLORS["bg_input"],
                    fg=COLORS["text_primary"], insertbackground=COLORS["text_primary"],
                    relief="flat", highlightbackground=COLORS["border"], highlightthickness=1)

        settings = self.db.get_settings()

        fields = [
            ("SMTP Server", "smtp_server", settings.get("smtp_server", "smtp.gmail.com")),
            ("SMTP Port", "smtp_port", str(settings.get("smtp_port", 465))),
            ("Sender Email", "email_sender", settings.get("email_sender", "")),
            ("App Password", "email_password", settings.get("email_password", "")),
            ("Recipient Email", "email_recipient", settings.get("email_recipient", "")),
        ]
        self._email_vars = {}
        for i, (label, key, default) in enumerate(fields):
            tk.Label(ef, text=label, font=FONTS["body_bold"],
                     bg=COLORS["bg_card"], fg=COLORS["text_primary"]
                     ).grid(row=i, column=0, sticky="w", padx=(0, 20), pady=6)
            var = tk.StringVar(value=default)
            show = "*" if "password" in key.lower() else ""
            tk.Entry(ef, textvariable=var, show=show, **e_kw
                     ).grid(row=i, column=1, sticky="ew", pady=6, ipady=5)
            self._email_vars[key] = var

        # Buttons
        btn_f = tk.Frame(ef, bg=COLORS["bg_card"])
        btn_f.grid(row=len(fields), column=0, columnspan=2, pady=(16, 0))

        StyledButton(btn_f, text="💾 Save Settings", width=160, height=40,
                     command=self._save, bg=COLORS["success"],
                     hover_bg=COLORS["success_dark"]).pack(side="left", padx=(0, 12))

        StyledButton(btn_f, text="📨 Test Email", width=140, height=40,
                     command=self._test_email, bg=COLORS["accent"],
                     hover_bg=COLORS["accent_hover"]).pack(side="left")

    def _save(self):
        data = {}
        for key, var in self._email_vars.items():
            val = var.get().strip()
            if key == "smtp_port":
                try:
                    val = int(val)
                except ValueError:
                    messagebox.showwarning("Validation", "Port must be a number.")
                    return
            data[key] = val
        self.db.save_settings(**data)
        messagebox.showinfo("Settings", "Settings saved successfully!")

    def _test_email(self):
        settings = {k: v.get().strip() for k, v in self._email_vars.items()}
        err = send_alert(
            subject="🧪 Test — Smart Time Manager",
            body="This is a test email from Smart Time Manager.\n\nIf you received this, email alerts are configured correctly!",
            settings=settings,
        )
        if err:
            messagebox.showerror("Email Error", err)
        else:
            messagebox.showinfo("Email", "Test email sent successfully!")

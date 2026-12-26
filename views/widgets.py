# ─────────────────────────────────────────────────────────
# views/widgets.py — Reusable styled Tkinter widgets
# ─────────────────────────────────────────────────────────

import tkinter as tk
from config import COLORS, FONTS


class StyledButton(tk.Frame):
    """A modern button with hover effect."""

    def __init__(self, parent, text, command=None, width=160, height=40,
                 bg=None, fg=None, hover_bg=None, font=None, **kw):
        self._bg = bg or COLORS["accent"]
        self._fg = fg or COLORS["text_primary"]
        self._hover_bg = hover_bg or COLORS["accent_hover"]
        self._font = font or FONTS["body_bold"]
        self._command = command

        try:
            parent_bg = parent.cget("bg")
        except Exception:
            parent_bg = COLORS["bg_dark"]

        super().__init__(parent, bg=parent_bg, **kw)

        self._label = tk.Label(
            self, text=text, font=self._font,
            bg=self._bg, fg=self._fg,
            padx=16, pady=6, cursor="hand2",
        )
        self._label.pack(fill="both", expand=True)

        self._label.bind("<Enter>", lambda e: self._label.configure(bg=self._hover_bg))
        self._label.bind("<Leave>", lambda e: self._label.configure(bg=self._bg))
        self._label.bind("<ButtonRelease-1>", lambda e: self._on_click())

    def _on_click(self):
        if self._command:
            self._command()


class Card(tk.Frame):
    """Summary card with icon, title, and value."""

    def __init__(self, parent, title="", value="", icon="", accent=None, **kw):
        super().__init__(parent, bg=COLORS["bg_card"], **kw)
        self.configure(
            highlightbackground=COLORS["border"],
            highlightthickness=1,
            padx=18, pady=14,
        )
        accent = accent or COLORS["accent"]

        # Icon / emoji
        if icon:
            tk.Label(
                self, text=icon, font=("Segoe UI Emoji", 22),
                bg=COLORS["bg_card"], fg=accent,
            ).pack(anchor="w")

        # Value (large)
        self._val_label = tk.Label(
            self, text=str(value), font=FONTS["heading"],
            bg=COLORS["bg_card"], fg=COLORS["text_primary"],
        )
        self._val_label.pack(anchor="w", pady=(4, 0))

        # Title (small)
        tk.Label(
            self, text=title, font=FONTS["small"],
            bg=COLORS["bg_card"], fg=COLORS["text_secondary"],
        ).pack(anchor="w")

    def update_value(self, value):
        self._val_label.configure(text=str(value))


class SidebarButton(tk.Frame):
    """Navigation button with active indicator."""

    def __init__(self, parent, text, icon="", command=None, **kw):
        super().__init__(parent, bg=COLORS["bg_sidebar"], cursor="hand2", **kw)
        self._command = command
        self._active = False

        self._indicator = tk.Frame(self, width=4, bg=COLORS["bg_sidebar"])
        self._indicator.pack(side="left", fill="y")

        inner = tk.Frame(self, bg=COLORS["bg_sidebar"])
        inner.pack(side="left", fill="both", expand=True, padx=(8, 12), pady=8)

        label_text = f"{icon}  {text}" if icon else text
        self._label = tk.Label(
            inner, text=label_text, font=FONTS["body"],
            bg=COLORS["bg_sidebar"], fg=COLORS["text_secondary"],
            anchor="w",
        )
        self._label.pack(fill="x")

        # Bind click to entire frame hierarchy
        for widget in (self, inner, self._label, self._indicator):
            widget.bind("<Button-1>", lambda e: self._on_click())
            widget.bind("<Enter>", lambda e: self._on_enter())
            widget.bind("<Leave>", lambda e: self._on_leave())

    def _on_click(self):
        if self._command:
            self._command()

    def _on_enter(self):
        if not self._active:
            self._label.configure(fg=COLORS["text_primary"])

    def _on_leave(self):
        if not self._active:
            self._label.configure(fg=COLORS["text_secondary"])

    def set_active(self, active: bool):
        self._active = active
        if active:
            self._indicator.configure(bg=COLORS["accent"])
            self._label.configure(fg=COLORS["text_primary"])
            self.configure(bg=COLORS["bg_dark"])
            self._label.configure(bg=COLORS["bg_dark"])
            self._label.master.configure(bg=COLORS["bg_dark"])
        else:
            self._indicator.configure(bg=COLORS["bg_sidebar"])
            self._label.configure(fg=COLORS["text_secondary"])
            self.configure(bg=COLORS["bg_sidebar"])
            self._label.configure(bg=COLORS["bg_sidebar"])
            self._label.master.configure(bg=COLORS["bg_sidebar"])


class ProgressBar(tk.Canvas):
    """Custom horizontal progress bar."""

    def __init__(self, parent, width=200, height=14, progress=0,
                 bar_color=None, track_color=None, **kw):
        super().__init__(
            parent, width=width, height=height,
            bg=parent.cget("bg"), highlightthickness=0, **kw,
        )
        self._w = width
        self._h = height
        self._bar_color = bar_color or COLORS["accent"]
        self._track_color = track_color or COLORS["bg_input"]
        self.set_progress(progress)

    def set_progress(self, pct: float):
        """Update the bar. pct should be 0–100."""
        self.delete("all")
        r = self._h // 2
        # Track
        self.create_rectangle(
            0, 0, self._w, self._h,
            fill=self._track_color, outline="",
        )
        # Fill
        fill_w = max(int(self._w * min(pct, 100) / 100), 0)
        if fill_w > 0:
            self.create_rectangle(
                0, 0, fill_w, self._h,
                fill=self._bar_color, outline="",
            )

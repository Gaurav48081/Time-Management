# ─────────────────────────────────────────────────────────
# analysis/export.py — CSV export utility
# ─────────────────────────────────────────────────────────

import pandas as pd
from tkinter import filedialog, messagebox


def export_to_csv(task_rows: list):
    """Open a Save-As dialog and write task data to a CSV file.

    Parameters
    ----------
    task_rows : list[dict]
        Rows returned by ``DatabaseManager.get_all_tasks()``.
    """
    if not task_rows:
        messagebox.showinfo("Export", "No data to export.")
        return

    filepath = filedialog.asksaveasfilename(
        defaultextension=".csv",
        filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
        title="Export Tasks to CSV",
    )
    if not filepath:
        return  # user cancelled

    df = pd.DataFrame(task_rows)
    # Ensure clean column order
    cols = [
        "id", "name", "category", "duration_minutes",
        "date", "is_productive", "notes", "created_at",
    ]
    cols = [c for c in cols if c in df.columns]
    df = df[cols]
    df.to_csv(filepath, index=False)
    messagebox.showinfo("Export", f"Data exported successfully!\n{filepath}")

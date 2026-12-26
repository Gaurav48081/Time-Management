# ─────────────────────────────────────────────────────────
# analysis/productivity.py — Pandas + NumPy analytics
# ─────────────────────────────────────────────────────────

import pandas as pd
import numpy as np
from datetime import date, timedelta
from config import WASTE_THRESHOLD_MINUTES


def tasks_to_dataframe(task_rows: list) -> pd.DataFrame:
    """Convert a list of task dicts (from DB) into a DataFrame."""
    if not task_rows:
        return pd.DataFrame(columns=[
            "id", "name", "category", "duration_minutes",
            "date", "is_productive", "notes",
        ])
    df = pd.DataFrame(task_rows)
    df["date"] = pd.to_datetime(df["date"]).dt.date
    df["is_productive"] = df["is_productive"].astype(bool)
    return df


# ── Core Productivity ─────────────────────────────────

def calculate_productivity(df: pd.DataFrame) -> float:
    """Productivity (%) = (Productive Time / Total Time) × 100."""
    if df.empty:
        return 0.0
    total = df["duration_minutes"].sum()
    if total == 0:
        return 0.0
    productive = df.loc[df["is_productive"], "duration_minutes"].sum()
    return round(float(productive / total * 100), 1)


# ── Daily Summary ─────────────────────────────────────

def daily_summary(df: pd.DataFrame, target_date: date = None):
    """Return a summary dict for a single day."""
    if target_date is None:
        target_date = date.today()
    day_df = df[df["date"] == target_date]
    total = int(day_df["duration_minutes"].sum())
    productive = int(
        day_df.loc[day_df["is_productive"], "duration_minutes"].sum()
    )
    unproductive = total - productive
    productivity_pct = calculate_productivity(day_df)
    category_breakdown = (
        day_df.groupby("category")["duration_minutes"]
        .sum()
        .sort_values(ascending=False)
        .to_dict()
    )
    return {
        "date": target_date,
        "total_minutes": total,
        "productive_minutes": productive,
        "unproductive_minutes": unproductive,
        "productivity_pct": productivity_pct,
        "task_count": len(day_df),
        "category_breakdown": category_breakdown,
    }


# ── Weekly Summary ────────────────────────────────────

def weekly_summary(df: pd.DataFrame, start_date: date = None):
    """Return a list of 7 daily summaries starting from start_date."""
    if start_date is None:
        start_date = date.today() - timedelta(days=6)
    summaries = []
    for i in range(7):
        d = start_date + timedelta(days=i)
        summaries.append(daily_summary(df, d))
    return summaries


# ── Productivity Trend ────────────────────────────────

def productivity_trend(df: pd.DataFrame, days: int = 30):
    """Return (dates, productivity_pcts) for the last N days."""
    today = date.today()
    dates = [today - timedelta(days=i) for i in range(days - 1, -1, -1)]
    pcts = []
    for d in dates:
        day_df = df[df["date"] == d]
        pcts.append(calculate_productivity(day_df))
    return dates, pcts


# ── Category Breakdown ────────────────────────────────

def category_breakdown(df: pd.DataFrame):
    """Return {category: total_minutes} sorted descending."""
    if df.empty:
        return {}
    return (
        df.groupby("category")["duration_minutes"]
        .sum()
        .sort_values(ascending=False)
        .to_dict()
    )


# ── Time-Waste Detection ─────────────────────────────

def detect_time_waste(df: pd.DataFrame, target_date: date = None,
                      threshold: int = WASTE_THRESHOLD_MINUTES):
    """Return list of waste warnings for a given day."""
    if target_date is None:
        target_date = date.today()
    day_df = df[(df["date"] == target_date) & (~df["is_productive"])]
    warnings = []
    total_unproductive = int(day_df["duration_minutes"].sum())
    if total_unproductive > threshold:
        warnings.append(
            f"⚠ Total unproductive time today: {total_unproductive} min "
            f"(threshold: {threshold} min)"
        )
    # Per-category waste
    cat_waste = (
        day_df.groupby("category")["duration_minutes"]
        .sum()
        .sort_values(ascending=False)
    )
    for cat, mins in cat_waste.items():
        if mins > 60:
            warnings.append(
                f"⚠ {cat}: {mins} min — consider reducing this."
            )
    return warnings


# ── Goal Progress ─────────────────────────────────────

def goal_progress(df: pd.DataFrame, goals: list, target_date: date = None):
    """Compare actual time vs goal targets.

    Returns a list of dicts:
      {category, target_minutes, actual_minutes, progress_pct}
    """
    if target_date is None:
        target_date = date.today()
    day_df = df[df["date"] == target_date]
    actual = (
        day_df.groupby("category")["duration_minutes"].sum().to_dict()
    )
    results = []
    for g in goals:
        cat = g["category"]
        target = g["target_minutes"]
        done = actual.get(cat, 0)
        pct = round(done / target * 100, 1) if target > 0 else 0.0
        results.append({
            "goal_id": g["id"],
            "category": cat,
            "target_minutes": target,
            "actual_minutes": int(done),
            "progress_pct": min(pct, 100.0),
        })
    return results

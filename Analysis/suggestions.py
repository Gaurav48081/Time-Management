# ─────────────────────────────────────────────────────────
# analysis/suggestions.py — Smart suggestion engine
# ─────────────────────────────────────────────────────────

from datetime import date


def generate_suggestions(summary: dict, goal_results: list = None) -> list:
    """Return a list of personalised suggestion strings.

    Parameters
    ----------
    summary : dict
        Output of ``productivity.daily_summary()``.
    goal_results : list, optional
        Output of ``productivity.goal_progress()``.
    """
    tips = []
    pct = summary.get("productivity_pct", 0)
    total = summary.get("total_minutes", 0)
    cats = summary.get("category_breakdown", {})

    # ── Productivity-based tips ────────────────────────
    if total == 0:
        tips.append(
            "📝 No activities logged today — start tracking to gain insights!"
        )
        return tips

    if pct >= 80:
        tips.append("🏆 Outstanding productivity! Keep up the great work.")
    elif pct >= 60:
        tips.append(
            "👍 Good productivity. Try to cut 30 min of unproductive time "
            "to push above 80%."
        )
    elif pct >= 40:
        tips.append(
            "💡 Try the **Pomodoro Technique** — 25 min work, 5 min break — "
            "to boost focus."
        )
    else:
        tips.append(
            "🔴 Productivity is below 40%. Identify your top distraction "
            "and remove it for one hour to build momentum."
        )

    # ── Category-specific tips ─────────────────────────
    social = cats.get("Social Media", 0)
    entertainment = cats.get("Entertainment", 0)
    study = cats.get("Study", 0)
    work = cats.get("Work", 0)
    breaks = cats.get("Break", 0)

    if social > 120:
        tips.append(
            "📱 Over 2 hours on social media today. Consider using an "
            "app blocker during study/work hours."
        )
    elif social > 60:
        tips.append(
            "📱 1+ hour on social media. Try limiting it to fixed "
            "15-min slots after productive sessions."
        )

    if entertainment > 120:
        tips.append(
            "🎮 Entertainment exceeded 2 hours. Reward yourself with "
            "entertainment only after completing study goals."
        )

    if breaks == 0 and total > 120:
        tips.append(
            "☕ You haven't logged any breaks! Taking regular 5–10 min "
            "breaks prevents burnout and improves retention."
        )
    elif breaks > 180:
        tips.append(
            "⏸ Over 3 hours of breaks — are some being mis-categorised? "
            "Keep breaks under 10 min each."
        )

    if study == 0 and work == 0:
        tips.append(
            "📚 No study or work logged yet today. Even 25 focused "
            "minutes can make a big difference."
        )

    # ── Goal-based tips ────────────────────────────────
    if goal_results:
        for gr in goal_results:
            if gr["progress_pct"] < 50:
                tips.append(
                    f"🎯 Goal for **{gr['category']}**: only "
                    f"{gr['actual_minutes']} / {gr['target_minutes']} min "
                    f"done ({gr['progress_pct']}%). Pick this up next!"
                )
            elif gr["progress_pct"] >= 100:
                tips.append(
                    f"✅ Goal for **{gr['category']}** complete — great job!"
                )

    return tips

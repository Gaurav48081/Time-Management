# ─────────────────────────────────────────────────────────
# email_alerts/alerts.py — SMTP email alert sender
# ─────────────────────────────────────────────────────────

import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import date, datetime


def send_alert(subject: str, body: str, settings: dict) -> str:
    """Send an email alert using saved SMTP settings.

    Parameters
    ----------
    subject : str
        Email subject line.
    body : str
        Plain-text email body.
    settings : dict
        Must contain: email_sender, email_password,
        smtp_server, smtp_port, email_recipient.

    Returns
    -------
    str
        "" on success, error message on failure.
    """
    sender = settings.get("email_sender", "")
    password = settings.get("email_password", "")
    recipient = settings.get("email_recipient", "")
    server = settings.get("smtp_server", "smtp.gmail.com")
    port = int(settings.get("smtp_port", 465))

    if not all([sender, password, recipient]):
        return "Email settings incomplete — configure in Settings."

    msg = MIMEMultipart()
    msg["From"] = sender
    msg["To"] = recipient
    msg["Subject"] = subject
    msg.attach(MIMEText(body, "plain"))

    try:
        with smtplib.SMTP_SSL(server, port) as smtp:
            smtp.login(sender, password)
            smtp.send_message(msg)
        return ""
    except Exception as e:
        return f"Email error: {e}"


def check_timetable_compliance(db_manager) -> list:
    """Compare current time against the timetable.

    Returns a list of warning strings for scheduled tasks
    that have no matching logged entry today.
    """
    today = date.today()
    now = datetime.now().time()
    day_name = today.strftime("%A")  # e.g. "Monday"

    schedule = db_manager.get_timetable(day_of_week=day_name)
    logged = db_manager.get_tasks_by_date(today)
    logged_names = {t["name"].lower() for t in logged}

    warnings = []
    for entry in schedule:
        # Only check entries whose end_time has passed
        if entry["end_time"] <= now:
            if entry["task_name"].lower() not in logged_names:
                warnings.append(
                    f"⏰ Missed: '{entry['task_name']}' was scheduled "
                    f"{entry['start_time']}–{entry['end_time']} but not logged."
                )
    return warnings


def build_compliance_email(warnings: list) -> tuple:
    """Build subject + body for a timetable compliance alert."""
    subject = f"⏰ Timetable Alert — {date.today().strftime('%b %d, %Y')}"
    body = (
        "The following scheduled tasks were NOT logged today:\n\n"
        + "\n".join(f"  • {w}" for w in warnings)
        + "\n\nPlease update your time tracker!"
    )
    return subject, body

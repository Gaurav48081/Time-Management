# ─────────────────────────────────────────────────────────
# setup_db.py — Create the database and all required tables
# ─────────────────────────────────────────────────────────

import mysql.connector
from config import DB_CONFIG


def setup_database():
    """Create the database and tables if they don't already exist."""

    # Connect WITHOUT specifying a database first
    conn = mysql.connector.connect(
        host=DB_CONFIG["host"],
        user=DB_CONFIG["user"],
        password=DB_CONFIG["password"],
    )
    cursor = conn.cursor()

    db_name = DB_CONFIG["database"]

    # ── Create database ────────────────────────────────
    cursor.execute(f"CREATE DATABASE IF NOT EXISTS `{db_name}`")
    cursor.execute(f"USE `{db_name}`")
    print(f"[OK] Database '{db_name}' ready.")

    # ── Tasks table ────────────────────────────────────
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
            id              INT AUTO_INCREMENT PRIMARY KEY,
            name            VARCHAR(255)  NOT NULL,
            category        VARCHAR(100)  NOT NULL,
            duration_minutes INT           NOT NULL,
            date            DATE          NOT NULL,
            is_productive   BOOLEAN       NOT NULL DEFAULT TRUE,
            notes           TEXT,
            created_at      TIMESTAMP     DEFAULT CURRENT_TIMESTAMP
        )
    """)
    print("[OK] Table 'tasks' ready.")

    # ── Goals table ────────────────────────────────────
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS goals (
            id              INT AUTO_INCREMENT PRIMARY KEY,
            category        VARCHAR(100)  NOT NULL,
            target_minutes  INT           NOT NULL,
            date            DATE          NOT NULL,
            created_at      TIMESTAMP     DEFAULT CURRENT_TIMESTAMP
        )
    """)
    print("[OK] Table 'goals' ready.")

    # ── Timetable table ────────────────────────────────
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS timetable (
            id              INT AUTO_INCREMENT PRIMARY KEY,
            day_of_week     VARCHAR(20)   NOT NULL,
            start_time      TIME          NOT NULL,
            end_time        TIME          NOT NULL,
            task_name       VARCHAR(255)  NOT NULL,
            category        VARCHAR(100)  NOT NULL
        )
    """)
    print("[OK] Table 'timetable' ready.")

    # ── Settings table (single-row) ────────────────────
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS settings (
            id              INT PRIMARY KEY DEFAULT 1,
            email_recipient VARCHAR(255)  DEFAULT '',
            email_sender    VARCHAR(255)  DEFAULT '',
            email_password  VARCHAR(255)  DEFAULT '',
            smtp_server     VARCHAR(255)  DEFAULT 'smtp.gmail.com',
            smtp_port       INT           DEFAULT 465
        )
    """)
    # Ensure the single settings row exists
    cursor.execute("SELECT COUNT(*) FROM settings")
    if cursor.fetchone()[0] == 0:
        cursor.execute(
            "INSERT INTO settings (id) VALUES (1)"
        )
    print("[OK] Table 'settings' ready.")

    conn.commit()
    cursor.close()
    conn.close()
    print("\n[OK] Database setup complete!")


if __name__ == "__main__":
    setup_database()

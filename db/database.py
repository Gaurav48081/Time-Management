# ─────────────────────────────────────────────────────────
# db/database.py — MySQL CRUD operations
# ─────────────────────────────────────────────────────────

import mysql.connector
from datetime import date, timedelta
from config import DB_CONFIG


class DatabaseManager:
    """Handles all MySQL interactions for the Time Management app."""

    def __init__(self):
        self._conn = None

    # ── Connection ─────────────────────────────────────
    def connect(self):
        """Open a connection to the MySQL database."""
        if self._conn is None or not self._conn.is_connected():
            self._conn = mysql.connector.connect(**DB_CONFIG)
        return self._conn

    def disconnect(self):
        """Close the active connection."""
        if self._conn and self._conn.is_connected():
            self._conn.close()
            self._conn = None

    def _cursor(self):
        conn = self.connect()
        return conn, conn.cursor(dictionary=True)

    # ── TASK CRUD ──────────────────────────────────────

    def add_task(self, name, category, duration_minutes, task_date,
                 is_productive=True, notes=""):
        conn, cur = self._cursor()
        cur.execute(
            """INSERT INTO tasks
               (name, category, duration_minutes, date, is_productive, notes)
               VALUES (%s, %s, %s, %s, %s, %s)""",
            (name, category, duration_minutes, task_date,
             is_productive, notes),
        )
        conn.commit()
        return cur.lastrowid

    def update_task(self, task_id, **fields):
        if not fields:
            return
        set_clause = ", ".join(f"{k} = %s" for k in fields)
        values = list(fields.values()) + [task_id]
        conn, cur = self._cursor()
        cur.execute(
            f"UPDATE tasks SET {set_clause} WHERE id = %s", values
        )
        conn.commit()

    def delete_task(self, task_id):
        conn, cur = self._cursor()
        cur.execute("DELETE FROM tasks WHERE id = %s", (task_id,))
        conn.commit()

    def get_all_tasks(self, start_date=None, end_date=None):
        conn, cur = self._cursor()
        query = "SELECT * FROM tasks"
        params = []
        conditions = []
        if start_date:
            conditions.append("date >= %s")
            params.append(start_date)
        if end_date:
            conditions.append("date <= %s")
            params.append(end_date)
        if conditions:
            query += " WHERE " + " AND ".join(conditions)
        query += " ORDER BY date DESC, id DESC"
        cur.execute(query, params)
        return cur.fetchall()

    def get_tasks_by_date(self, task_date):
        conn, cur = self._cursor()
        cur.execute(
            "SELECT * FROM tasks WHERE date = %s ORDER BY id DESC",
            (task_date,),
        )
        return cur.fetchall()

    def get_tasks_by_category(self, category):
        conn, cur = self._cursor()
        cur.execute(
            "SELECT * FROM tasks WHERE category = %s ORDER BY date DESC",
            (category,),
        )
        return cur.fetchall()

    def get_task_by_id(self, task_id):
        conn, cur = self._cursor()
        cur.execute("SELECT * FROM tasks WHERE id = %s", (task_id,))
        return cur.fetchone()

    # ── GOALS CRUD ─────────────────────────────────────

    def add_goal(self, category, target_minutes, goal_date):
        conn, cur = self._cursor()
        cur.execute(
            """INSERT INTO goals (category, target_minutes, date)
               VALUES (%s, %s, %s)""",
            (category, target_minutes, goal_date),
        )
        conn.commit()
        return cur.lastrowid

    def update_goal(self, goal_id, **fields):
        if not fields:
            return
        set_clause = ", ".join(f"{k} = %s" for k in fields)
        values = list(fields.values()) + [goal_id]
        conn, cur = self._cursor()
        cur.execute(
            f"UPDATE goals SET {set_clause} WHERE id = %s", values
        )
        conn.commit()

    def delete_goal(self, goal_id):
        conn, cur = self._cursor()
        cur.execute("DELETE FROM goals WHERE id = %s", (goal_id,))
        conn.commit()

    def get_goals(self, goal_date=None):
        conn, cur = self._cursor()
        if goal_date:
            cur.execute(
                "SELECT * FROM goals WHERE date = %s ORDER BY id DESC",
                (goal_date,),
            )
        else:
            cur.execute("SELECT * FROM goals ORDER BY date DESC, id DESC")
        return cur.fetchall()

    # ── TIMETABLE CRUD ─────────────────────────────────

    def add_timetable_entry(self, day_of_week, start_time, end_time,
                            task_name, category):
        conn, cur = self._cursor()
        cur.execute(
            """INSERT INTO timetable
               (day_of_week, start_time, end_time, task_name, category)
               VALUES (%s, %s, %s, %s, %s)""",
            (day_of_week, start_time, end_time, task_name, category),
        )
        conn.commit()
        return cur.lastrowid

    def delete_timetable_entry(self, entry_id):
        conn, cur = self._cursor()
        cur.execute("DELETE FROM timetable WHERE id = %s", (entry_id,))
        conn.commit()

    def get_timetable(self, day_of_week=None):
        conn, cur = self._cursor()
        if day_of_week:
            cur.execute(
                "SELECT * FROM timetable WHERE day_of_week = %s ORDER BY start_time",
                (day_of_week,),
            )
        else:
            cur.execute("SELECT * FROM timetable ORDER BY FIELD(day_of_week, 'Monday','Tuesday','Wednesday','Thursday','Friday','Saturday','Sunday'), start_time")
        return cur.fetchall()

    # ── SETTINGS CRUD ──────────────────────────────────

    def get_settings(self):
        conn, cur = self._cursor()
        cur.execute("SELECT * FROM settings WHERE id = 1")
        row = cur.fetchone()
        return row or {}

    def save_settings(self, **fields):
        if not fields:
            return
        set_clause = ", ".join(f"{k} = %s" for k in fields)
        values = list(fields.values())
        conn, cur = self._cursor()
        cur.execute(
            f"UPDATE settings SET {set_clause} WHERE id = 1", values
        )
        conn.commit()

    # ── Utility ────────────────────────────────────────

    def get_date_range_tasks(self, days=7):
        """Return tasks from the last N days."""
        end = date.today()
        start = end - timedelta(days=days - 1)
        return self.get_all_tasks(start_date=start, end_date=end)

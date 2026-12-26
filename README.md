# Smart Time Manager

A dark-themed desktop time-tracking and productivity analytics application built with **Python**, **Tkinter**, **MySQL**, **Pandas**, **NumPy**, and **Matplotlib**.

---

## Features

- **Dashboard**: Time-of-day greeting, daily summary cards (Tasks Today, Total Hours, Productive Hours, Productivity %), recent activity list with productive/unproductive indicators, time-waste warnings, and personalized smart suggestions.
- **Task Management**:
  - Add, edit, and delete time-tracking entries with name, category, duration (minutes), date, productivity flag, and notes.
  - Automatic productivity classification based on category (`Study`, `Work`, `Exercise` → productive; `Social Media`, `Entertainment` → unproductive), which can be toggled manually.
  - Filter and search logged tasks by keyword, category, and date range.
- **Goals & Progress Tracking**: Set daily target minutes per category, monitor real-time completion with progress bars, and view or delete saved goals.
- **Reports & Visualizations**:
  - Date-range reports with embedded Matplotlib charts: **Pie Chart** (time distribution by category), **Bar Graph** (category-wise hours comparison), and **Line Graph** (daily productivity trend).
  - Export filtered task data to **CSV**.
  - Save the active chart as a **PNG** image.
- **Settings & Email Alerts**:
  - Live MySQL connection status indicator.
  - Configure and persist SMTP settings (server, port, sender, app password, recipient) and send a test email directly from the app.
- **Smart Suggestion Engine & Waste Detection**:
  - Flags days where total unproductive time exceeds `WASTE_THRESHOLD_MINUTES` (default: 120 min) or any single unproductive category exceeds 60 min.
  - Generates actionable tips based on productivity score, category balance (social media, entertainment, breaks, study/work), and daily goal progress.

---

## Tech Stack

- **GUI**: Tkinter (`ttk`, custom dark-themed widgets)
- **Database**: MySQL via `mysql-connector-python`
- **Data Analysis**: `pandas`, `numpy`
- **Visualization**: `matplotlib` (`TkAgg` backend)
- **Notifications**: `smtplib` (SSL) & `email.mime` (Python standard library)

---

## Project Structure

```text
timemanagement/
├── main.py                  # Application entry point (initializes DB & launches GUI)
├── config.py                # DB config, categories, theme colors, fonts, thresholds
├── setup_db.py              # Creates the MySQL database and required tables
├── requirements.txt         # Python dependencies
├── models/
│   └── task.py              # Task dataclass model
├── db/
│   └── database.py          # MySQL CRUD operations (tasks, goals, timetable, settings)
├── analysis/
│   ├── productivity.py      # Pandas/NumPy metrics, summaries, trends, waste & goals
│   ├── suggestions.py       # Personalized productivity suggestion engine
│   └── export.py            # CSV export dialog using Pandas
├── email_alerts/
│   └── alerts.py            # SMTP SSL email sender & timetable compliance helpers
└── views/
    ├── app.py               # Root window and sidebar navigation
    ├── dashboard.py         # Home dashboard view
    ├── task_form.py         # Add / Edit task form view
    ├── task_list.py         # Searchable, filterable task list view
    ├── goals.py             # Goal setting and progress bars view
    ├── reports.py           # Matplotlib charts, PNG export, and CSV export view
    ├── settings.py          # DB status & SMTP email configuration view
    └── widgets.py           # Reusable dark-theme Tkinter widgets
```

---

## Prerequisites

- **Python 3.10+** (with `tkinter` installed)
- **MySQL Server** running locally (or remotely accessible)

---

## Setup & Installation

1. **Install Python dependencies**

   ```bash
   pip install -r requirements.txt
   ```

2. **Configure MySQL credentials**

   Update `DB_CONFIG` in [config.py](config.py) to match your MySQL instance:

   ```python
   DB_CONFIG = {
       "host": "localhost",
       "user": "root",
       "password": "your_mysql_password",
       "database": "time_management_db",
   }
   ```

   > **Note:** `config.py` is committed locally with credentials—avoid committing real database passwords to a public repository.

3. **Initialize the database** *(optional)*

   Running `main.py` automatically calls `setup_database()`, which creates the database and tables (`tasks`, `goals`, `timetable`, `settings`) if they do not exist. You can also run it standalone:

   ```bash
   python setup_db.py
   ```

4. **Run the application**

   ```bash
   python main.py
   ```

---

## Configuration Reference

Key settings in [config.py](config.py):

| Setting | Default | Description |
| --- | --- | --- |
| `DB_CONFIG` | `localhost` / `time_management_db` | MySQL connection parameters |
| `SMTP_DEFAULTS` | `smtp.gmail.com:465` | Default SMTP server settings (overridable in-app) |
| `CATEGORIES` | 9 built-in categories | `Study`, `Work`, `Exercise`, `Social Media`, `Entertainment`, `Break`, `Household`, `Commute`, `Other` |
| `PRODUCTIVE_CATEGORIES` | `Study`, `Work`, `Exercise` | Auto-marked as productive in the task form |
| `UNPRODUCTIVE_CATEGORIES` | `Social Media`, `Entertainment` | Auto-marked as unproductive in the task form |
| `WASTE_THRESHOLD_MINUTES` | `120` | Daily unproductive time threshold (in minutes) before warnings trigger |

### Productivity Formula

```text
Productivity (%) = (Productive Time / Total Time) × 100
```

### Email Alerts

Open **Settings** in the sidebar to enter your SMTP server, port (default `465` for SSL), sender email, app password, and recipient email. Click **Save Settings** to store them in the MySQL `settings` table, then click **Test Email** to verify delivery. (For Gmail, use a Google App Password rather than your account password.)

---

## Database Schema

Created automatically by [setup_db.py](setup_db.py):

- **`tasks`**: `id`, `name`, `category`, `duration_minutes`, `date`, `is_productive`, `notes`, `created_at`
- **`goals`**: `id`, `category`, `target_minutes`, `date`, `created_at`
- **`timetable`**: `id`, `day_of_week`, `start_time`, `end_time`, `task_name`, `category`
- **`settings`**: single-row table (`id = 1`) storing `email_recipient`, `email_sender`, `email_password`, `smtp_server`, `smtp_port`

> **Note:** Database CRUD methods for `timetable` ([db/database.py](db/database.py)) and compliance-check email helpers ([email_alerts/alerts.py](email_alerts/alerts.py)) are already implemented in the backend, though a dedicated timetable management view is not yet wired into the sidebar UI.

---

## License
No license file is currently included in this repository.
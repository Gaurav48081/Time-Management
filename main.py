# ─────────────────────────────────────────────────────────
# main.py — Application entry point
# ─────────────────────────────────────────────────────────

import sys
import os

# Ensure project root is on the path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from setup_db import setup_database
from db.database import DatabaseManager
from views.app import TimeManagementApp


def main():
    # 1. Ensure database and tables exist
    print("Setting up database...")
    try:
        setup_database()
    except Exception as e:
        print(f"[!] Database setup failed: {e}")
        print("    Make sure MySQL is running and credentials in config.py are correct.")
        sys.exit(1)

    # 2. Create database manager
    db = DatabaseManager()

    # 3. Launch GUI
    app = TimeManagementApp(db)
    app.run()

    # 4. Cleanup
    db.disconnect()


if __name__ == "__main__":
    main()

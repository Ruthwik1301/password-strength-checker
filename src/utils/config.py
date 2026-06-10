from pathlib import Path

# Base directory for the project
BASE_DIR = Path(__file__).resolve().parents[3]

# Expected SQL schema location (matches existing repo asset)
DATABASE_PATH = BASE_DIR / "SQL_SCHEMA.sql"

# Output directories
REPORTS_DIR = BASE_DIR / "reports"
LOGS_DIR = BASE_DIR / "logs"

# Common password blacklist file
BLACKLIST_FILE = BASE_DIR / "data" / "common_passwords.txt"


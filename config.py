import os
from pathlib import Path

# Base Directory of the Project
BASE_DIR = Path(__file__).resolve().parent

# Government HTML Form URL (local path)
FORM_URL = "file:///" + str((BASE_DIR / "land_ownership_government_form.html").as_posix())

# Playwright Configuration
HEADLESS = False  # Set to True to run browser in background
TIMEOUT = 10000   # Timeout in milliseconds (10 seconds, faster for local files)

# Directory Paths
DATA_DIR = BASE_DIR / "data"
AUTH_DIR = BASE_DIR / "auth"
SCREENSHOT_DIR = BASE_DIR / "screenshots"
LOG_DIR = BASE_DIR / "logs"
UPLOADS_DIR = BASE_DIR / "uploads"

# File Paths
EXCEL_FILE = DATA_DIR / "clients.xlsx"
STATE_FILE = AUTH_DIR / "state.json"
LOG_FILE = LOG_DIR / "automation.log"

# Ensure all directories exist
for directory in [DATA_DIR, AUTH_DIR, SCREENSHOT_DIR, LOG_DIR, UPLOADS_DIR]:
    directory.mkdir(parents=True, exist_ok=True)

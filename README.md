# Google Form Automation using Python & Playwright

This project automates the process of filling and submitting a Google Form dynamically using Python, Playwright, and Pandas. It reads inputs from an Excel sheet, handles Google authentication caching, uploads attachments via Google Picker, takes screenshots, logs runs, and handles errors gracefully without stopping the script.

## Project Structure

```
GoogleFormAutomation/
│
├── main.py                 # Main automation runner
├── login.py                # Google session authentication recorder
├── config.py               # Centralized configuration file (URL, paths, settings)
├── create_dummy_data.py    # Setup script to generate client.xlsx and sample uploads
│
├── data/
│   └── clients.xlsx        # Excel file containing client data records
│
├── uploads/
│   ├── file1.pdf           # Sample PDF for upload
│   └── file2.pdf           # Sample PDF for upload
│
├── auth/
│   └── state.json          # Cached Google session state (after running login.py)
│
├── screenshots/            # Directory where form submission screenshots are stored
│
├── logs/
│   └── automation.log      # Action and success/failure logs
│
├── requirements.txt        # Project dependencies
└── README.md               # Setup and instruction manual (this file)
```

---

## Setup & Installation

### 1. Create a Virtual Environment (Recommended)

To isolate project dependencies, create and activate a Python virtual environment:

**Windows (PowerShell):**
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

**macOS / Linux:**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 2. Install Dependencies

Install the required packages using pip:

```bash
pip install -r requirements.txt
```

### 3. Install Playwright Browsers

Playwright requires its own browser binaries to run. Download them with:

```bash
playwright install
```

---

## How to Use

### Step 1: Save Google Login Session (Do Once)

Because Google Forms with file uploads require a Google account login, you must authenticate once manually.

1. Run the login script:
   ```bash
   python login.py
   ```
2. A headed Chrome browser window will open. Complete the Google login process manually.
3. Once logged in, go back to the terminal and press **[ENTER]**.
4. The script will save your cookies and authentication tokens to `auth/state.json` and close the browser.

### Step 2: Prepare Form Data

Ensure your spreadsheet `data/clients.xlsx` is filled with client details. Each row represents a submission.

To generate a sample database along with dummy PDF attachments for testing, run:
```bash
python create_dummy_data.py
```

> **Note on column matching:**
> The automation engine dynamically matches Excel column names to question titles on the Google Form. For instance, if the column header is `Client Name`, the script searches the form for a question titled `Client Name` and fills it. Ensure columns match the form question labels.

### Step 3: Run the Automation

Launch the main automation runner:
```bash
python main.py
```

The script will:
1. Read the Excel sheet (`data/clients.xlsx`).
2. Reuse the saved Google login state (`auth/state.json`).
3. For each client record:
   * Open the Google Form.
   * Fill text, select dropdowns, toggle checkboxes/radios.
   * Upload the matching file from the spreadsheet path.
   * Take screenshots before and after submissions.
   * Submit and verify completion.
4. If a submission fails, it logs the error, takes a failure screenshot, and continues to the next record.
5. Exit once all records are processed.

---

## Troubleshooting Common Issues

### 1. "Session Expired" Errors
If Google logs you out or asks you to sign in during the `main.py` run, the cached authentication session has expired.
* **Fix:** Re-run `python login.py` to record a fresh session.

### 2. File Upload Button Not Found
If the Google Picker iframe doesn't open or the file upload fails:
* **Fix:** Ensure the Google account you logged into has permission to upload files. Check that the file paths in the Excel file exist in the directory relative to the script.

### 3. Locator Errors / Option Not Found
If the script fails to locate options:
* **Fix:** Check that text options (like checkbox values or dropdown values) match exactly (case-sensitive) with the values inside your Excel sheet.

import sys
from playwright.sync_api import sync_playwright
import config

def record_login():
    print("==================================================")
    print("          GOOGLE FORM AUTOMATION LOGIN            ")
    print("==================================================")
    print("This script will open a browser window for you to log in.")
    print("Once you log in, your session state will be saved to:")
    print(f"  {config.STATE_FILE}\n")
    print("Please do not close the browser window manually.")
    print("--------------------------------------------------")

    with sync_playwright() as p:
        # Launch headed Chrome browser to bypass Google's automation blocks
        browser = p.chromium.launch(
            headless=False,
            channel="chrome",
            args=["--disable-blink-features=AutomationControlled"]
        )
        context = browser.new_context(
            viewport={"width": 1280, "height": 800},
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        )
        page = context.new_page()
        
        # Navigate to Google Login page
        print("Navigating to Google Sign-In...")
        page.goto("https://accounts.google.com/ServiceLogin")
        
        print("\nACTION REQUIRED:")
        print("1. Complete the Google login process in the opened browser window.")
        print("2. Once you have successfully logged in (e.g., you see your Google Account homepage),")
        print("   return to this terminal and press [ENTER].")
        
        input("\nPress [ENTER] here when login is complete...")
        
        # Save storage state
        print(f"\nSaving login session to {config.STATE_FILE}...")
        context.storage_state(path=str(config.STATE_FILE))
        print("Login session saved successfully! You can now close the browser if it is still open.")
        
        browser.close()

if __name__ == "__main__":
    try:
        record_login()
    except Exception as e:
        print(f"\nAn error occurred: {e}", file=sys.stderr)
        sys.exit(1)

import os
import sys
import logging
from datetime import datetime
from pathlib import Path
import pandas as pd
from playwright.sync_api import sync_playwright, TimeoutError
import config

# Setup Logging
def setup_logging():
    config.LOG_DIR.mkdir(parents=True, exist_ok=True)
    logger = logging.getLogger("FormAutomation")
    logger.setLevel(logging.INFO)
    
    if not logger.handlers:
        formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
        
        # Console handler
        ch = logging.StreamHandler(sys.stdout)
        ch.setLevel(logging.INFO)
        ch.setFormatter(formatter)
        logger.addHandler(ch)
        
        # File handler
        fh = logging.FileHandler(config.LOG_FILE, encoding='utf-8')
        fh.setLevel(logging.INFO)
        fh.setFormatter(formatter)
        logger.addHandler(fh)
        
    return logger

logger = setup_logging()

def check_requirements():
    """Verify that configuration and Excel data exist."""
    if not config.EXCEL_FILE.exists():
        logger.error(f"Data Excel file not found at: {config.EXCEL_FILE}")
        logger.error("Please run create_dummy_data.py first to generate the spreadsheet.")
        sys.exit(1)

def read_excel(file_path):
    """Read data from Excel file."""
    try:
        df = pd.read_excel(file_path)
        logger.info(f"Successfully loaded {len(df)} records from {file_path}")
        return df
    except Exception as e:
        logger.error(f"Failed to read Excel file: {e}")
        raise

def take_screenshot(page, prefix, index, status, full_page=False):
    """Capture page screenshot and save to screenshot directory."""
    try:
        config.SCREENSHOT_DIR.mkdir(parents=True, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{prefix}_record_{index}_{status}_{timestamp}.png"
        filepath = config.SCREENSHOT_DIR / filename
        page.screenshot(path=str(filepath), full_page=full_page)
        logger.info(f"Screenshot captured: {filename}")
        return filepath
    except Exception as e:
        logger.error(f"Failed to capture screenshot: {e}")
        return None

def fill_form_field(page, field_id, value):
    """Fill HTML form field by target element ID or marital status radio name."""
    if pd.isna(value) or value is None or str(value).strip() == "":
        logger.info(f"Field '{field_id}' is empty. Skipping.")
        return True
        
    value_str = str(value).strip()
    
    # 1. Radio Button Group Handling (e.g. marital status)
    if field_id == "marital":
        logger.info(f"Selecting marital status: {value_str}")
        # Target by radio value or ID
        radio = page.locator(f"input[name='marital'][value='{value_str}']").first
        if radio.count() == 0:
            radio = page.locator(f"#{value_str.lower()}").first
        if radio.count() > 0:
            radio.check()
            return True
        raise ValueError(f"Marital status option '{value_str}' not found.")

    # 2. General Input/Select/Textarea Element Targeting by ID
    el = page.locator(f"#{field_id}").first
    if el.count() > 0:
        tag_name = el.evaluate("el => el.tagName.toLowerCase()")
        
        # Select Dropdown
        if tag_name == "select":
            logger.info(f"Selecting dropdown option '{value_str}' for '{field_id}'")
            el.select_option(value_str)
            return True
            
        # File Input
        elif tag_name == "input" and el.get_attribute("type") == "file":
            resolved_path = Path(value_str)
            if not resolved_path.is_absolute():
                resolved_path = config.BASE_DIR / resolved_path
            if not resolved_path.exists():
                raise FileNotFoundError(f"Upload file not found: {resolved_path}")
            logger.info(f"Uploading file '{resolved_path.name}' for field '{field_id}'")
            el.set_input_files(str(resolved_path))
            return True
            
        # Checkbox
        elif tag_name == "input" and el.get_attribute("type") == "checkbox":
            if value_str.lower() in ["true", "yes", "check", "1", "on"]:
                logger.info(f"Checking checkbox '{field_id}'")
                el.check()
            return True
            
        # Regular text / number / date / textarea
        else:
            logger.info(f"Filling input '{field_id}' with value: {value_str}")
            el.fill(value_str)
            return True
            
    raise ValueError(f"Form element with id '#{field_id}' not found.")

def automate_forms():
    check_requirements()
    df = read_excel(config.EXCEL_FILE)
    
    start_time = datetime.now()
    logger.info("==================================================")
    logger.info(f"Starting Government Form Automation Run at: {start_time}")
    logger.info("==================================================")
    
    success_count = 0
    failure_count = 0
    
    with sync_playwright() as p:
        logger.info("Launching Chrome browser...")
        browser = p.chromium.launch(
            headless=config.HEADLESS,
            channel="chrome",
            args=["--disable-blink-features=AutomationControlled"]
        )
        
        ctx_opts = {
            "viewport": {"width": 1280, "height": 800},
            "user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        }
        
        # Load authentication only if state.json exists (optional for local files)
        if config.STATE_FILE.exists():
            ctx_opts["storage_state"] = str(config.STATE_FILE)
            logger.info("Loading saved session state...")
            
        context = browser.new_context(**ctx_opts)
        context.set_default_timeout(config.TIMEOUT)
        
        for index, row in df.iterrows():
            record_id = index + 1
            logger.info(f"\nProcessing Record #{record_id} of {len(df)}...")
            page = context.new_page()
            
            try:
                logger.info(f"Opening local form: {config.FORM_URL}")
                page.goto(config.FORM_URL, wait_until="domcontentloaded")
                
                # Fill each field based on columns in Excel
                for col in df.columns:
                    fill_form_field(page, col, row[col])
                
                # Always accept the required Declaration checkbox
                decl = page.locator("#declaration").first
                if decl.count() > 0 and not decl.is_checked():
                    logger.info("Accepting required declaration checkbox.")
                    decl.check()
                
                # Take screenshot before submit (capture full filled form)
                take_screenshot(page, "before_submit", record_id, "filled", full_page=True)
                
                # Click Submit
                logger.info("Clicking 'Submit Application' button...")
                page.locator(".btn-submit").click()
                
                # Wait for centered demo modal to appear
                demo_modal = page.locator("#demoModal")
                demo_modal.wait_for(state="visible", timeout=5000)
                
                # Extract Reference No
                ref_no = page.locator("#refNo").text_content()
                logger.info(f"Record #{record_id} submitted successfully! Reference No: {ref_no}")
                
                # Take success screenshot showing the modal popup summary (viewport only)
                take_screenshot(page, "after_submit", record_id, f"success_{ref_no}", full_page=False)
                
                # Visual delay for client demo onboarding (3 seconds to read the popup)
                logger.info("Pausing for 3 seconds to show submission summary popup to client...")
                page.wait_for_timeout(3000)
                
                # Click Close & Continue in the modal (using evaluate to bypass animation race conditions)
                logger.info("Clicking 'Close & Continue' to dismiss modal...")
                page.locator("button:has-text('Close & Continue')").evaluate("el => el.click()")
                page.wait_for_timeout(1000)
                
                success_count += 1
                
            except Exception as e:
                logger.error(f"Error processing Record #{record_id}: {e}")
                take_screenshot(page, "error", record_id, "failed", full_page=False)
                failure_count += 1
                
            finally:
                page.close()
                
        browser.close()
        
    end_time = datetime.now()
    duration = end_time - start_time
    logger.info("\n==================================================")
    logger.info("              AUTOMATION RUN SUMMARY              ")
    logger.info("==================================================")
    logger.info(f"Start Time:  {start_time}")
    logger.info(f"End Time:    {end_time}")
    logger.info(f"Duration:    {duration}")
    logger.info(f"Total:       {len(df)}")
    logger.info(f"Successful:  {success_count}")
    logger.info(f"Failed:      {failure_count}")
    logger.info("==================================================")

if __name__ == "__main__":
    try:
        automate_forms()
    except Exception as e:
        logger.critical(f"Fatal execution error: {e}", exc_info=True)
        sys.exit(1)

import time
import pandas as pd
import os
import shutil
from selenium import webdriver  # type: ignore
from selenium.webdriver.common.by import By  # type: ignore
from selenium.webdriver.support.ui import WebDriverWait  # type: ignore
from selenium.webdriver.support import expected_conditions as EC  # type: ignore

# ---- USER SETTINGS ----
USERNAME = 'cherukuh@gmail.com'
PASSWORD = 'Manipal2024!'
SCAN_NAME = 'HighestX'            # e.g. "Large Cap Stocks"
EXCEL_FILE = 'download_csv.xlsx'
TARGET_FOLDER = r'C:\Users\vamsh\OneDrive\Desktop\stockprojectexcel'


def chartink_to_excel():
    # --- Setup driver ---
    options = webdriver.ChromeOptions()
    options.add_argument('--start-maximized')
    # Use the newer Selenium approach that automatically downloads chromedriver
    from selenium.webdriver.chrome.service import Service  # type: ignore
    from webdriver_manager.chrome import ChromeDriverManager  # type: ignore
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=options)
    driver.get('https://chartink.com/login')

    # --- Login ---
    print("Waiting for login page to load...")
    try:
        time.sleep(10)  # Increased wait time
        print(f"Current URL: {driver.current_url}")
        WebDriverWait(driver, 20).until(
            lambda driver: driver.execute_script("return document.readyState") == "complete"
        )
        print("Page fully loaded")

        email_field = None
        selectors_to_try = [
            (By.ID, 'email'),
            (By.NAME, 'email'),
            (By.CSS_SELECTOR, 'input[type="email"]'),
            (By.XPATH, "//input[@type='email']"),
            (By.XPATH, "//input[contains(@placeholder, 'email') or contains(@placeholder, 'Email')]")
        ]
        for selector_type, selector_value in selectors_to_try:
            try:
                email_field = WebDriverWait(driver, 5).until(
                    EC.presence_of_element_located((selector_type, selector_value))
                )
                print(f"Found email field using: {selector_type} = {selector_value}")
                break
            except:
                continue
        if email_field is None:
            print("Could not find email field. Page source preview:")
            print(driver.page_source[:1000])
            raise Exception("Email field not found")

        email_field.send_keys(USERNAME)

        password_field = None
        password_selectors = [
            (By.ID, 'password'),
            (By.NAME, 'password'),
            (By.CSS_SELECTOR, 'input[type="password"]'),
            (By.XPATH, "//input[@type='password']"),
            (By.XPATH, "//input[contains(@placeholder, 'password') or contains(@placeholder, 'Password')]")
        ]
        for selector_type, selector_value in password_selectors:
            try:
                password_field = driver.find_element(selector_type, selector_value)
                print(f"Found password field using: {selector_type} = {selector_value}")
                break
            except:
                continue
        if password_field is None:
            print("Could not find password field")
            raise Exception("Password field not found")

        password_field.send_keys(PASSWORD)

        submit_button = None
        submit_selectors = [
            (By.XPATH, "//button[@type='submit']"),
            (By.XPATH, "//button[contains(text(), 'Login') or contains(text(), 'Sign In') or contains(text(), 'Submit')]")
            ,
            (By.CSS_SELECTOR, "button[type='submit']"),
            (By.CSS_SELECTOR, "input[type='submit']"),
            (By.XPATH, "//input[@type='submit']"),
            (By.XPATH, "//button[contains(@class, 'login') or contains(@class, 'submit')]")
            ,
            (By.XPATH, "//button"),
            (By.XPATH, "//input[@type='button']"),
            (By.CSS_SELECTOR, "button"),
            (By.CSS_SELECTOR, "input[type='button']")
        ]
        for selector_type, selector_value in submit_selectors:
            try:
                submit_button = driver.find_element(selector_type, selector_value)
                print(f"Found submit button using: {selector_type} = {selector_value}")
                break
            except:
                continue
        if submit_button is None:
            print("Could not find submit button")
            raise Exception("Submit button not found")

        submit_button.click()
        time.sleep(4)

        print("Checking login status...")
        time.sleep(5)
        print(f"Current URL after login: {driver.current_url}")
        if "login" in driver.current_url.lower():
            print("Still on login page - login might have failed")
            print("Page source preview after login attempt:")
            print(driver.page_source[:1000])
            driver.quit()
            raise Exception("Login failed - still on login page")

    except Exception as e:
        print(f"Login error: {e}")
        print("Page source preview:")
        print(driver.page_source[:1000])
        driver.quit()
        raise

    # --- Navigation to Premium > Scans ---
    print("Navigating to Premium > Scans...")
    try:
        premium_selectors = [
            (By.LINK_TEXT, 'Premium'),
            (By.PARTIAL_LINK_TEXT, 'Premium'),
            (By.XPATH, "//a[contains(text(), 'Premium')]"),
            (By.XPATH, "//li/a[contains(text(), 'Premium')]")
            ,
            (By.CSS_SELECTOR, "a[href*='premium']")
        ]
        premium_link = None
        for selector_type, selector_value in premium_selectors:
            try:
                premium_link = WebDriverWait(driver, 5).until(
                    EC.element_to_be_clickable((selector_type, selector_value))
                )
                print(f"Found Premium link using: {selector_type} = {selector_value}")
                break
            except:
                continue
        if premium_link is None:
            print("Could not find Premium link. Available links:")
            links = driver.find_elements(By.TAG_NAME, "a")
            for link in links[:10]:
                try:
                    print(f"Link text: '{link.text}' href: '{link.get_attribute('href')}'")
                except:
                    pass
            raise Exception("Premium link not found")
        premium_link.click()
        time.sleep(3)

        scans_selectors = [
            (By.LINK_TEXT, 'Scans'),
            (By.PARTIAL_LINK_TEXT, 'Scans'),
            (By.XPATH, "//a[contains(text(), 'Scans')]"),
            (By.XPATH, "//li/a[contains(text(), 'Scans')]")
        ]
        scans_link = None
        for selector_type, selector_value in scans_selectors:
            try:
                scans_link = WebDriverWait(driver, 5).until(
                    EC.element_to_be_clickable((selector_type, selector_value))
                )
                print(f"Found Scans link using: {selector_type} = {selector_value}")
                break
            except:
                continue
        if scans_link is None:
            print("Could not find Scans link")
            raise Exception("Scans link not found")

        try:
            onesignal_close = driver.find_element(By.CSS_SELECTOR, "#onesignal-slidedown-container .onesignal-slidedown-dialog-close")
            onesignal_close.click()
            time.sleep(1)
        except:
            pass

        try:
            scans_link.click()
        except:
            print("Regular click failed, trying JavaScript click...")
            driver.execute_script("arguments[0].click();", scans_link)

        time.sleep(3)

    except Exception as e:
        print(f"Navigation error: {e}")
        print(f"Current URL: {driver.current_url}")
        driver.quit()
        raise

    # --- Look for SCAN_NAME scan ---
    print(f"Looking for {SCAN_NAME} scan in the table...")
    print(f"Current URL: {driver.current_url}")
    time.sleep(5)
    scan_name_selectors = [
        (By.XPATH, f"//*[contains(text(), '{SCAN_NAME}')]"),
        (By.XPATH, f"//a[contains(text(), '{SCAN_NAME}')]"),
        (By.XPATH, f"//td[contains(text(), '{SCAN_NAME}')]"),
        (By.XPATH, f"//span[contains(text(), '{SCAN_NAME}')]"),
        (By.XPATH, f"//div[contains(text(), '{SCAN_NAME}')]")
    ]
    scan_name_element = None
    for selector_type, selector_value in scan_name_selectors:
        try:
            scan_name_element = WebDriverWait(driver, 10).until(
                EC.element_to_be_clickable((selector_type, selector_value))
            )
            print(f"Found {SCAN_NAME} scan using: {selector_type} = {selector_value}")
            break
        except:
            continue
    if scan_name_element is None:
        print(f"Could not find {SCAN_NAME} scan. Looking for all scan names in table...")
        all_scan_elements = driver.find_elements(By.XPATH, "//[contains(@class, 'table') or contains(@class, 'row') or contains(@class, 'cell')]//[text()]")
        scan_names_found = []
        for elem in all_scan_elements:
            try:
                text = elem.text.strip()
                if text and len(text) > 2 and len(text) < 50:
                    scan_names_found.append(text)
            except:
                pass
        print(f"Found potential scan names: {scan_names_found[:10]}")
        driver.quit()
        raise Exception(f"Scan '{SCAN_NAME}' not found in the table")

    print(f"Clicking on {SCAN_NAME} scan...")
    try:
        scan_name_element.click()
    except:
        print("Regular click failed, trying JavaScript click...")
        driver.execute_script("arguments[0].click();", scan_name_element)
    time.sleep(5)

    # Run Query
    print("Looking for Run Query button...")
    print(f"Current URL after clicking scan: {driver.current_url}")
    time.sleep(5)

    run_query_selectors = [
        (By.XPATH, "//button[contains(text(),'Run Query')]")
        ,
        (By.XPATH, "//button[contains(text(),'Run')]")
        ,
        (By.XPATH, "//button[contains(text(),'Execute')]")
        ,
        (By.XPATH, "//button[contains(text(),'Start')]")
        ,
        (By.XPATH, "//button[contains(text(),'Query')]")
        ,
        (By.CSS_SELECTOR, "button[class*='run'], button[class*='query'], button[class*='execute']")
        ,
        (By.XPATH, "//input[@type='button' and contains(@value,'Run')]")
        ,
        (By.XPATH, "//input[@type='submit' and contains(@value,'Run')]")
    ]

    run_query_button = None
    for selector_type, selector_value in run_query_selectors:
        try:
            run_query_button = WebDriverWait(driver, 5).until(
                EC.element_to_be_clickable((selector_type, selector_value))
            )
            print(f"Found Run Query button using: {selector_type} = {selector_value}")
            break
        except:
            continue
    if run_query_button is None:
        print("Could not find Run Query button. Looking for all buttons on page...")
        buttons = driver.find_elements(By.TAG_NAME, "button")
        button_texts = []
        for button in buttons[:10]:
            try:
                text = button.text.strip()
                if text:
                    button_texts.append(text)
            except:
                pass
        print(f"Available button texts: {button_texts}")
        clickable_elements = driver.find_elements(By.XPATH, "//*[@onclick or @role='button' or contains(@class, 'btn')]")
        clickable_texts = []
        for elem in clickable_elements[:10]:
            try:
                text = elem.text.strip()
                if text:
                    clickable_texts.append(text)
            except:
                pass
        print(f"Available clickable elements: {clickable_texts}")
        driver.quit()
        raise Exception("Run Query button not found")

    print("Clicking Run Query button...")
    try:
        run_query_button.click()
    except:
        print("Regular click failed, trying JavaScript click...")
        driver.execute_script("arguments[0].click();", run_query_button)
    time.sleep(10)

    # --- Set backtest limit to 1 day ---
    print("Setting backtest limit to 1 day...")
    time.sleep(5)

    limit_select = None
    limit_selectors = [
        (By.XPATH, "//*[contains(text(), 'Limit:')]/following-sibling::select"),
        (By.XPATH, "//*[contains(text(), 'Limit:')]/../select"),
        (By.XPATH, "//*[contains(text(), 'Limit:')]/..//select"),
        (By.CSS_SELECTOR, "select[style*='font-size: 18px'][style*='background: rgb(59, 159, 183)']"),
        (By.CSS_SELECTOR, "select[style*='font-size: 18px']"),
        (By.CSS_SELECTOR, "select[style*='background: rgb(59, 159, 183)']"),
        (By.XPATH, "//select[contains(@style, 'font-size: 18px') and contains(@style, 'background')]")
        ,
        (By.XPATH, "//select[.//option[contains(text(), 'hour') or contains(text(), 'day')]]"),
        (By.TAG_NAME, "select")
    ]

    for selector_type, selector_value in limit_selectors:
        try:
            limit_select = WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((selector_type, selector_value))
            )
            print(f"Found limit select using: {selector_type} = {selector_value}")
            break
        except:
            continue

    if limit_select is None:
        print("Could not find limit select. Looking for all select elements...")
        selects = driver.find_elements(By.TAG_NAME, "select")
        print(f"Found {len(selects)} select elements on the page:")
        for i, select in enumerate(selects):
            try:
                print(f"Select {i+1}: {select.get_attribute('outerHTML')[:300]}")
                options = select.find_elements(By.TAG_NAME, "option")
                for option in options:
                    try:
                        value = option.get_attribute('value')
                        text = option.text.strip()
                        print(f"  Option: Value='{value}', Text='{text}'")
                    except:
                        pass
            except:
                pass
        limit_elements = driver.find_elements(By.XPATH, "//*[contains(text(), 'Limit:')]")
        print(f"Found {len(limit_elements)} elements containing 'Limit:' text:")
        for elem in limit_elements:
            try:
                print(f"  Element: {elem.tag_name} - {elem.text}")
            except:
                pass
        driver.quit()
        raise Exception("Limit select not found")

    print("Available options in the limit select:")
    options = limit_select.find_elements(By.TAG_NAME, "option")
    for option in options:
        try:
            value = option.get_attribute('value')
            text = option.text.strip()
            print(f"  Value: '{value}', Text: '{text}'")
        except:
            pass

    try:
        from selenium.webdriver.support.ui import Select  # type: ignore
        select_element = Select(limit_select)
        try:
            select_element.select_by_value("4")  # "1 day" has value="4"
            print("Selected 1 day limit using value='4'")
        except:
            try:
                select_element.select_by_visible_text("1 day")
                print("Selected 1 day limit using visible text")
            except:
                for option in options:
                    try:
                        if "1 day" in option.text.lower():
                            option.click()
                            print(f"Selected 1 day limit by clicking option: {option.text}")
                            break
                    except:
                        continue
        time.sleep(3)
        selected_option = select_element.first_selected_option
        print(f"Currently selected: {selected_option.text}")
    except Exception as e:
        print(f"Error selecting 1 day: {e}")
        print("Proceeding with default limit...")

    # --- Download CSV ---
    print("Looking for Download CSV button...")
    print(f"Current URL: {driver.current_url}")
    time.sleep(5)

    download_csv_selectors = [
        (By.XPATH, "//button[contains(text(),'Download csv')]")
        ,
        (By.XPATH, "//button[contains(text(),'Download CSV')]")
        ,
        (By.XPATH, "//button[contains(text(),'Download')]")
        ,
        (By.XPATH, "//a[contains(text(),'Download csv')]")
        ,
        (By.XPATH, "//a[contains(text(),'Download CSV')]")
        ,
        (By.XPATH, "//a[contains(text(),'Download')]")
        ,
        (By.CSS_SELECTOR, "button[class*='download']")
        ,
        (By.CSS_SELECTOR, "a[class*='download']")
        ,
        (By.XPATH, "//*[contains(@class, 'download') and contains(text(), 'csv')]")
        ,
        (By.XPATH, "//*[contains(@class, 'download') and contains(text(), 'CSV')]")
    ]

    download_button = None
    for selector_type, selector_value in download_csv_selectors:
        try:
            download_button = WebDriverWait(driver, 10).until(
                EC.element_to_be_clickable((selector_type, selector_value))
            )
            print(f"Found Download CSV button using: {selector_type} = {selector_value}")
            break
        except:
            continue
    if download_button is None:
        print("Could not find Download CSV button. Looking for all buttons on page...")
        buttons = driver.find_elements(By.TAG_NAME, "button")
        button_texts = []
        for button in buttons:
            try:
                text = button.text.strip()
                if text:
                    button_texts.append(text)
            except:
                pass
        print(f"Available button texts: {button_texts}")
        links = driver.find_elements(By.TAG_NAME, "a")
        link_texts = []
        for link in links:
            try:
                text = link.text.strip()
                if text:
                    link_texts.append(text)
            except:
                pass
        print(f"Available link texts: {link_texts}")
        driver.quit()
        raise Exception("Download CSV button not found")

    print("Clicking Download CSV button...")
    try:
        download_button.click()
    except:
        print("Regular click failed, trying JavaScript click...")
        driver.execute_script("arguments[0].click();", download_button)

    print("Waiting for CSV download to complete...")
    time.sleep(10)

    downloads_path = os.path.expanduser("~/Downloads")
    csv_files = [f for f in os.listdir(downloads_path) if f.endswith('.csv')]

    if csv_files:
        latest_csv = max(csv_files, key=lambda f: os.path.getctime(os.path.join(downloads_path, f)))
        print(f"CSV file downloaded: {latest_csv}")

        # Copy to your target folder
        os.makedirs(TARGET_FOLDER, exist_ok=True)
        source_path = os.path.join(downloads_path, latest_csv)
        target_path_csv = os.path.join(TARGET_FOLDER, EXCEL_FILE.replace('.xlsx', '.csv'))
        shutil.copy2(source_path, target_path_csv)
        print(f"CSV file copied to: {target_path_csv}")

        # Convert CSV to Excel in the target folder
        df = pd.read_csv(target_path_csv)
        target_path_excel = os.path.join(TARGET_FOLDER, EXCEL_FILE)
        df.to_excel(target_path_excel, index=False)
        print(f"Excel file saved to: {target_path_excel}")

        # --- CREATE PIVOT TABLE ---
        print("Creating pivot table...")

        # Handle both uppercase and lowercase column names
        date_col = None
        symbol_col = None

        # Check for date column (try different variations)
        for col in df.columns:
            if col.lower() in ['date', 'datetime', 'time']:
                date_col = col
                break

        # Check for symbol column (try different variations)
        for col in df.columns:
            if col.lower() in ['symbol', 'ticker', 'stock', 'code']:
                symbol_col = col
                break

        if date_col and symbol_col:
            print(f"Using columns: '{date_col}' for dates and '{symbol_col}' for symbols")

            # Convert Date column to datetime if it's not already
            try:
                df[date_col] = pd.to_datetime(df[date_col], errors='coerce')
                # Remove rows where date parsing failed
                df = df.dropna(subset=[date_col])
                print(f"Successfully parsed dates. Data shape after cleaning: {df.shape}")
            except Exception as e:
                print(f"Warning: Date parsing issue: {e}")
                print("Proceeding with original data...")

            # Create a simplified pivot table: Date in rows, Symbol in columns, Count in values
            try:
                # First, create a clean date column for grouping
                df['date_group'] = df[date_col].dt.date

                pivot_table = pd.pivot_table(
                    df,
                    values=date_col,
                    index='date_group',
                    columns=symbol_col,
                    aggfunc='count',
                    fill_value=0
                )

                # Sort by date
                pivot_table = pivot_table.sort_index()

            except Exception as e:
                print(f"Error creating pivot table: {e}")
                print("Creating alternative summary table...")

                # Fallback: create a simple summary table
                pivot_table = df.groupby([date_col, symbol_col]).size().unstack(fill_value=0)

            # Save pivot table to new Excel file
            pivot_filename = EXCEL_FILE.replace('.xlsx', '_PivotTable.xlsx')
            pivot_path = os.path.join(TARGET_FOLDER, pivot_filename)

            with pd.ExcelWriter(pivot_path, engine='openpyxl') as writer:
                # Main pivot table
                pivot_table.to_excel(writer, sheet_name='PivotTable')

                # Summary statistics
                try:
                    summary_stats = df.groupby(symbol_col).agg({
                        date_col: ['count', 'min', 'max'],
                        'marketcapname': 'first' if 'marketcapname' in df.columns else lambda x: 'N/A',
                        'sector': 'first' if 'sector' in df.columns else lambda x: 'N/A'
                    }).round(2)
                    summary_stats.columns = ['Total_Occurrences', 'First_Date', 'Last_Date', 'Market_Cap', 'Sector']
                except Exception as e:
                    print(f"Warning: Error creating summary stats: {e}")
                    # Create simple summary
                    summary_stats = df.groupby(symbol_col).size().reset_index(name='Total_Occurrences')
                    summary_stats['First_Date'] = 'N/A'
                    summary_stats['Last_Date'] = 'N/A'
                    summary_stats['Market_Cap'] = 'N/A'
                    summary_stats['Sector'] = 'N/A'
                summary_stats.to_excel(writer, sheet_name='Summary_Stats')

                # Get the worksheets to format them
                pivot_worksheet = writer.sheets['PivotTable']
                summary_worksheet = writer.sheets['Summary_Stats']

                # Auto-adjust column widths for both sheets
                for worksheet in [pivot_worksheet, summary_worksheet]:
                    for column in worksheet.columns:
                        max_length = 0
                        column_letter = column[0].column_letter
                        for cell in column:
                            try:
                                if len(str(cell.value)) > max_length:
                                    max_length = len(str(cell.value))
                            except:
                                pass
                        adjusted_width = min(max_length + 2, 50)
                        worksheet.column_dimensions[column_letter].width = adjusted_width

            print(f"Pivot table and summary statistics saved to: {pivot_path}")
            print(f"  - Sheet 1: PivotTable (stocks by date)")
            print(f"  - Sheet 2: Summary_Stats (stock summary information)")

        else:
            print("Warning: Could not find date and/or symbol columns in the data")
            print(f"Available columns: {list(df.columns)}")
            print("Looking for columns that might contain dates or symbols...")

            # Try to identify date and symbol columns automatically
            for col in df.columns:
                col_lower = col.lower()
                if any(word in col_lower for word in ['date', 'time', 'datetime']):
                    print(f"  Potential date column: '{col}'")
                elif any(word in col_lower for word in ['symbol', 'ticker', 'stock', 'code', 'name']):
                    print(f"  Potential symbol column: '{col}'")

        # Remove temporary CSV file (keep only Excel files)
        os.remove(target_path_csv)
        print(f"Removed temporary CSV: {target_path_csv}")

    else:
        print("No CSV file found in Downloads folder. The download may still be in progress.")

    driver.quit()
    print("Download, Excel conversion, and Pivot Table creation completed!")

if __name__ == "__main__":
    chartink_to_excel()
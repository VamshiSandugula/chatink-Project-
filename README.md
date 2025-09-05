## Chartink Scan Downloader and Excel Pivot Generator

This project automates logging into Chartink, running a specified Premium scan, downloading the results as CSV, converting them to Excel, and generating a pivot table with summary statistics.

### Features
- Automated login to Chartink using Selenium
- Navigates to Premium → Scans and opens a configured scan name
- Runs the scan, downloads CSV, copies it to a target folder
- Converts CSV to Excel (`.xlsx`) and creates an additional PivotTable workbook with summary statistics
- Resilient UI element lookup with multiple selectors and debug printing

### Requirements
- Python 3.9+
- Google Chrome installed
- The packages listed in `requirements.txt`:
  - pandas, selenium, webdriver-manager, openpyxl

### Installation
```bash
python -m venv .venv
.venv\\Scripts\\activate
pip install -r requirements.txt
```

### Configuration
Edit the top of `test.py` to set your preferences:

```python
USERNAME = 'your_email@example.com'
PASSWORD = 'your_password'
SCAN_NAME = 'HighestX'              # The exact scan name visible under Premium → Scans
EXCEL_FILE = 'download_csv.xlsx'    # Output Excel filename
TARGET_FOLDER = r'C:\\path\\to\\output_folder'
```

Notes:
- The script saves both the raw Excel (`download_csv.xlsx`) and a pivot workbook (`download_csv_PivotTable.xlsx`) in `TARGET_FOLDER`.
- The ChromeDriver is auto-managed via `webdriver-manager`.

### Usage
Run the main script:
```bash
python test.py
```

What happens:
1. Launches Chrome, logs into Chartink.
2. Navigates to Premium → Scans and opens `SCAN_NAME`.
3. Runs the query and attempts to set backtest limit to “1 day”.
4. Clicks Download CSV.
5. Copies the latest CSV from your `Downloads` folder into `TARGET_FOLDER`.
6. Converts CSV to Excel and generates a PivotTable workbook with summary stats.

### Output Files
- `<TARGET_FOLDER>/download_csv.xlsx`
- `<TARGET_FOLDER>/download_csv_PivotTable.xlsx`

### Troubleshooting
- Login keeps failing / stuck on login:
  - Verify `USERNAME` and `PASSWORD` are correct.
  - Ensure network connectivity and no MFA prompts block automation.
  - Try increasing the `time.sleep` values early in the login section.
- Scan not found:
  - Confirm `SCAN_NAME` exactly matches the scan label in Chartink.
  - Ensure you have Premium access to that scan.
- Download CSV not found:
  - The script looks in your user `Downloads` folder. Confirm Chrome downloads there by default.
  - Increase the post-click wait time before searching for files.
- Excel generation errors:
  - Make sure `openpyxl` is installed and not blocked by antivirus.
  - Check CSV encoding or malformed rows.

### Security
- Do not commit real credentials. Consider using environment variables or a `.env` file and load them in `test.py`.

### License
This project is provided as-is, for educational and personal use.



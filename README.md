# Work From Home Jobs Scraper

This Python tool scrapes the work-from-home jobs table from `ratracerebellion.com`. It uses Selenium to control a web browser, automatically handles popups, and saves the data into a clean Excel file with clickable links.

## Features

- Automatically navigates through all pages of the table
- Extracts company names, URLs, and job fields
- Saves data to an Excel spreadsheet (`.xlsx`) with clickable links.
- Intelligently handles ad popups and other interruptions.
- Optimizes scraping by setting the number of entries per page to 100.
- No need to manually download a browser driver.

## Prerequisites

1. **Python 3.7+** installed on your system
2. **Google Chrome** browser installed.

## Setup Instructions

### 1. Create a Python Virtual Environment
Open your terminal (Command Prompt, PowerShell, or Git Bash) in the project folder and run:
```bash
python -m venv venv
```
This creates an isolated environment for the project's dependencies.

### 2. Activate the Virtual Environment
You must activate the environment in your terminal before installing packages or running the script.

**On Windows (Command Prompt):**
```cmd
.venv\Scripts\activate.bat
```

**On Windows (PowerShell):**
```powershell
& .venv\Scripts\Activate.ps1
```

### 3. Install Required Packages
With your virtual environment active, run the following command to install the necessary Python libraries:
```bash
pip install -r requirements.txt
```

### 2. Install ChromeDriver

#### Windows:
1. Check your Chrome version: Open Chrome → Settings → About Chrome
2. Download matching ChromeDriver from: https://chromedriver.chromium.org/downloads
3. Extract the `chromedriver.exe` file
4. Either:
   - Add ChromeDriver to your PATH, or
   - Place `chromedriver.exe` in the same directory as the script

#### Mac:
```bash
brew install chromedriver
```

#### Linux:
```bash
sudo apt-get update
sudo apt-get install chromium-chromedriver
```

## Usage

Run the scraper:

```bash
python scrape_work_from_home_jobs.py
```

The script will:
1. Open Chrome browser
2. Navigate to the jobs table page
3. Set entries per page to 100
4. Scrape all entries from each page
5. Save the data to an Excel file with timestamp (e.g., `work_from_home_jobs_20250603_235000.xlsx`)

## Output

The Excel file will contain three columns:
- **Company Name**: The name of the company
- **URL**: Direct link to the company's careers page
- **Fields**: Job categories/types offered by the company

## Troubleshooting

### ChromeDriver Issues
- Ensure ChromeDriver version matches your Chrome browser version
- On Windows, make sure `chromedriver.exe` is in PATH or in the script directory
- On Linux/Mac, ensure ChromeDriver has execute permissions

### Timeout Errors
- The website may be slow to load. The script waits up to 20 seconds for the table
- Check your internet connection

### Missing Dependencies
- Run `pip install -r requirements.txt` to install all required packages

## Script Structure

- `WorkFromHomeScraper` class handles all scraping logic
- `setup_driver()`: Initializes Chrome with appropriate options
- `load_page()`: Loads the target webpage
- `set_entries_per_page()`: Changes pagination to 100 entries
- `scrape_current_page()`: Extracts data from current page
- `click_next_page()`: Navigates to next page
- `scrape_all_pages()`: Main loop through all pages
- `save_to_excel()`: Exports data to Excel file

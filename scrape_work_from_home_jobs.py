"""
Web scraper for work-from-home jobs table from ratracerebellion.com
Uses Selenium and Beautiful Soup to handle JavaScript-rendered content
"""

import time
import pandas as pd
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.wait import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.select import Select
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from bs4 import BeautifulSoup, Tag
from datetime import datetime


class WorkFromHomeScraper:
    def __init__(self):
        self.url = "https://ratracerebellion.com/big-list-work-from-home-jobs/"
        self.data = []
        self.driver = None
        
    def setup_driver(self):
        """Initialize Chrome driver with options"""
        options = webdriver.ChromeOptions()
        options.add_argument('--disable-blink-features=AutomationControlled')
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_experimental_option('useAutomationExtension', False)
        options.add_argument("--disable-gpu")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        
        try:
            self.driver = webdriver.Chrome(options=options)
            self.driver.maximize_window()
            print("Chrome driver initialized successfully")
        except Exception as e:
            print(f"Error initializing Chrome driver: {e}")
            print("Make sure you have Chrome and ChromeDriver installed")
            raise
            
    def load_page(self):
        """Load the target page and wait for table to render"""
        if not self.driver:
            print("Driver not initialized")
            return
            
        print(f"Loading page: {self.url}")
        self.driver.get(self.url)
        
        # Wait for the table to load
        try:
            WebDriverWait(self.driver, 20).until(
                EC.presence_of_element_located((By.ID, "tablepress-winston"))
            )
            print("Table loaded successfully")
            
            # Wait a bit more for JavaScript to fully render
            time.sleep(3)
            
        except TimeoutException:
            print("Timeout waiting for table to load")
            raise
            
    def handle_popups(self):
        """Handle potential popups like ads that may block content"""
        if not self.driver:
            print("Driver not initialized")
            return

        try:
            # Ads are often in iframes. We need to switch to them to close them.
            # Wait for the main ad iframe to be visible
            print("Checking for popups...")
            WebDriverWait(self.driver, 5).until(
                EC.frame_to_be_available_and_switch_to_it((By.CSS_SELECTOR, "iframe[id^='aswift_']"))
            )
            print("Switched to ad iframe.")

            # Sometimes there's another iframe inside the first one
            try:
                WebDriverWait(self.driver, 2).until(
                    EC.frame_to_be_available_and_switch_to_it((By.ID, "ad_iframe"))
                )
                print("Switched to nested ad iframe.")
            except TimeoutException:
                # It's fine if the nested iframe doesn't exist, continue in the current frame
                print("No nested ad iframe found, continuing in current frame.")
                pass

            # Try to find and click the close button.
            # Prioritize the SVG 'g' element with class 'down' as per your feedback.
            # Then fall back to 'Close' text or 'dismiss-button' id.
            close_button = None
            try:
                close_button = WebDriverWait(self.driver, 3).until(
                    EC.element_to_be_clickable((By.XPATH, "//g[@class='down']"))
                )
                print("Found SVG close button.")
            except TimeoutException:
                print("SVG close button not found, trying other close buttons.")
                try:
                    close_button = WebDriverWait(self.driver, 2).until(
                        EC.element_to_be_clickable((By.XPATH, "//*[text()='Close' or @id='dismiss-button']"))
                    )
                    print("Found text/id close button.")
                except TimeoutException:
                    print("No standard close button found either.")
                    pass # No close button found in this iframe

            if close_button:
                close_button.click()
                print("Ad popup closed.")
            else:
                print("No clickable close button found within the ad iframe.")

        except TimeoutException:
            print("No ad popup found or it could not be closed in time.")
        finally:
            # IMPORTANT: Switch back to the main page content
            if self.driver:
                self.driver.switch_to.default_content()
                print("Switched back to default content.")

    def set_entries_per_page(self):
        """Change the entries per page to 100 to minimize pagination"""
        if not self.driver:
            print("Driver not initialized")
            return
            
        try:
            # Find and click the dropdown for entries per page
            dropdown = WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "select.dt-input"))
            )
            
            # Select 100 entries
            select = Select(dropdown)
            select.select_by_value("100")
            print("Set entries per page to 100")
            
            # Wait for table to update
            WebDriverWait(self.driver, 10).until(
                EC.text_to_be_present_in_element((By.ID, "tablepress-winston_info"), "Showing 1 to 100")
            )
            
        except (TimeoutException, NoSuchElementException) as e:
            print(f"Could not set entries per page to 100, continuing with default. Error: {e}")
            # Continue with default if this fails
            
    def scrape_current_page(self):
        """Extract data from the current page"""
        if not self.driver:
            print("Driver not initialized")
            return 0
            
        # Get page source and parse with BeautifulSoup
        soup = BeautifulSoup(self.driver.page_source, 'html.parser')
        
        # Find the table
        table = soup.find('table', {'id': 'tablepress-winston'})
        if not table:
            print("Table not found on page")
            return 0
            
        # Find all rows in tbody
        tbody = table.find('tbody')
        if not tbody:
            print("Table body not found")
            return 0
            
        # Ensure tbody is a proper BeautifulSoup Tag element
        if not isinstance(tbody, Tag):
            print("Invalid table body element")
            return 0
            
        rows = tbody.find_all('tr')
        count = 0
        
        for row in rows:
            try:
                # Get company name cell and fields cell
                cells = row.find_all('td')
                if len(cells) >= 2:
                    # Extract company name and URL
                    company_cell = cells[0]
                    company_link = company_cell.find('a')
                    
                    if company_link:
                        company_name = company_link.text.strip()
                        company_url = company_link.get('href', '')
                    else:
                        company_name = company_cell.text.strip()
                        company_url = ''
                    
                    # Extract fields
                    fields = cells[1].text.strip()
                    
                    # Add to data list
                    self.data.append({
                        'Company Name': company_name,
                        'URL': company_url,
                        'Fields': fields
                    })
                    count += 1
                    
            except Exception as e:
                print(f"Error processing row: {e}")
                continue
                
        return count
        
    def click_next_page(self):
        """Click the next page button if available"""
        if not self.driver:
            print("Driver not initialized")
            return False
            
        try:
            # Find the next button
            next_button = self.driver.find_element(
                By.CSS_SELECTOR,
                "button.dt-paging-button.next:not(.disabled)"
            )

            # Use JavaScript to click the button. This helps avoid ElementClickInterceptedException
            # from sticky ads or other overlapping elements.
            self.driver.execute_script("arguments[0].click();", next_button)
            print("Clicked 'Next' page button.")

            # Wait for the table to refresh by checking for the "Processing..." overlay to disappear.
            # This is more reliable than a fixed sleep.
            WebDriverWait(self.driver, 10).until(
                EC.invisibility_of_element_located((By.ID, "tablepress-winston_processing"))
            )

            return True

        except NoSuchElementException:
            # This is the normal exit condition when the "Next" button is no longer present (or is disabled).
            return False
            
    def scrape_all_pages(self):
        """Main scraping logic - iterate through all pages"""
        page_num = 1
        
        while True:
            print(f"Scraping page {page_num}...")
            
            # Scrape current page
            entries = self.scrape_current_page()
            print(f"Found {entries} entries on page {page_num}")
            
            # Try to go to next page
            if not self.click_next_page():
                print("No more pages to scrape")
                break
                
            page_num += 1
            
        print(f"Total entries scraped: {len(self.data)}")
        
    def save_to_excel(self, filename=None):
        """Save the scraped data to an Excel file"""
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"work_from_home_jobs_{timestamp}.xlsx"
            
        # Create DataFrame
        df = pd.DataFrame(self.data)
        
        # Format the URL column to be clickable hyperlinks in Excel
        # We apply a lambda function to wrap each URL in Excel's HYPERLINK formula.
        # We also check if the URL is not empty before creating the formula.
        df['URL'] = df['URL'].apply(
            lambda url: f'=HYPERLINK("{url}")' if url else ''
        )
        
        # Save to Excel
        df.to_excel(filename, index=False, engine='openpyxl')
        print(f"Data saved to {filename}")
        
        # Print summary
        print(f"\nSummary:")
        print(f"Total companies: {len(df)}")
        print(f"Companies with URLs: {df['URL'].str.contains('HYPERLINK').sum()}")
        
    def run(self):
        """Main execution method"""
        try:
            print("Starting web scraper...")
            
            # Setup driver
            self.setup_driver()
            
            # Load page
            self.load_page()
            
            # Handle popups before interacting with the page
            self.handle_popups()
            
            # Set entries per page to maximum
            self.set_entries_per_page()
            
            # Scrape all pages
            self.scrape_all_pages()
            
            # Save to Excel
            self.save_to_excel()
            
            print("\nScraping completed successfully!")
            
        except Exception as e:
            print(f"Error during scraping: {e}")
            
        finally:
            # Clean up
            if self.driver:
                self.driver.quit()
                print("Browser closed")


def main():
    """Main function to run the scraper"""
    scraper = WorkFromHomeScraper()
    scraper.run()


if __name__ == "__main__":
    main()

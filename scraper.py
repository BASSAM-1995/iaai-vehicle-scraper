import undetected_chromedriver as uc
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import pandas as pd
import time
import re
import json
import os
from datetime import datetime


class IAAIVehicleExtractor:
    def __init__(self, cookies_file=None, output_dir="output"):
        self.driver = None
        self.data = []
        self.cookies_file = cookies_file
        self.output_dir = output_dir
        self.current_page = 1

    def setup_browser(self):
        try:
            options = uc.ChromeOptions()
            options.add_argument("--no-sandbox")
            options.add_argument("--disable-dev-shm-usage")
            options.add_argument("--disable-blink-features=AutomationControlled")
            options.add_argument("--window-size=1400,900")

            self.driver = uc.Chrome(options=options)
            self.driver.execute_script(
                "Object.defineProperty(navigator, 'webdriver', {get: () => undefined})"
            )

            if self.cookies_file and os.path.exists(self.cookies_file):
                self.load_cookies()

            return True
        except Exception as e:
            print(f"Failed to setup browser: {e}")
            return False

    def load_cookies(self):
        try:
            with open(self.cookies_file, 'r', encoding='utf-8') as f:
                cookies = json.load(f)
            self.driver.get("https://www.iaai.com")
            time.sleep(2)
            for cookie in cookies:
                if 'sameSite' in cookie and cookie['sameSite'] not in ['Strict', 'Lax', 'None']:
                    cookie['sameSite'] = 'Lax'
                try:
                    self.driver.add_cookie(cookie)
                except:
                    continue
            print(f"Loaded {len(cookies)} cookies")
            return True
        except Exception as e:
            print(f"Error loading cookies: {e}")
            return False

    def save_cookies(self):
        try:
            cookies = self.driver.get_cookies()
            with open(self.cookies_file, 'w', encoding='utf-8') as f:
                json.dump(cookies, f, ensure_ascii=False, indent=2)
            print(f"Saved {len(cookies)} cookies")
            return True
        except Exception as e:
            print(f"Error saving cookies: {e}")
            return False

    def get_page(self, url, wait_time=10):
        try:
            self.driver.get(url)
            time.sleep(wait_time)

            page_source = self.driver.page_source.lower()
            if any(kw in page_source for kw in ['cloudflare', 'challenge', 'captcha', 'security']):
                print("Security challenge detected...")
                input("Solve CAPTCHA manually, then press Enter...")
                time.sleep(5)

            return self.driver.page_source
        except Exception as e:
            print(f"Error loading page: {e}")
            return None

    def extract_vehicle_data(self):
        try:
            elements = self.driver.find_elements(By.CSS_SELECTOR, '.table-row.table-row-border')
            if elements:
                print(f"Found {len(elements)} vehicle elements")
                self.process_vehicle_elements(elements)
            else:
                print("No vehicle elements found with current selector")
        except Exception as e:
            print(f"Error extracting vehicle data: {e}")

    def process_vehicle_elements(self, elements):
        count = 0
        for element in elements:
            try:
                info = self.extract_vehicle_details(element)
                if info:
                    info['Page'] = self.current_page
                    self.data.append(info)
                    count += 1
            except:
                continue
        print(f"Extracted {count} vehicles from page {self.current_page}")

    def extract_vehicle_details(self, element):
        try:
            info = {}
            info['Title'] = self.safe_extract(element, 'h4.heading-7 a')
            info['Stock_Number'] = self.safe_extract_xpath(element, './/span[@title="Stock #:"]/following-sibling::span')
            info['VIN'] = self.safe_extract_xpath(element, './/span[contains(@id, "43")]')
            info['Title_Status'] = self.safe_extract_xpath(element, './/span[@title="Title/Sale Doc:"]/following-sibling::span')
            info['Primary_Damage'] = self.safe_extract_xpath(element, './/span[@title="Primary Damage:"]/following-sibling::span')
            info['Odometer'] = self.safe_extract_xpath(element, './/span[@title="Odometer:"]/following-sibling::span')
            info['Engine'] = self.safe_extract_xpath(element, './/span[@title="Engine:"]/following-sibling::span')
            info['Fuel_Type'] = self.safe_extract_xpath(element, './/span[@title="Fuel Type:"]/following-sibling::span')
            info['Transmission'] = self.safe_extract_xpath(element, './/span[@title="Transmission:"]/following-sibling::span')
            info['Body_Style'] = self.safe_extract_xpath(element, './/span[@title="Body Style:"]/following-sibling::span')
            info['ACV'] = self.safe_extract_xpath(element, './/span[@title="ACV:"]/following-sibling::span')
            return info
        except Exception as e:
            print(f"Error extracting vehicle details: {e}")
            return None

    def safe_extract(self, element, css_selector):
        try:
            return element.find_element(By.CSS_SELECTOR, css_selector).text.strip()
        except:
            return ""

    def safe_extract_xpath(self, element, xpath):
        try:
            return element.find_element(By.XPATH, xpath).text.strip()
        except:
            return ""

    def navigate_to_next_page(self):
        try:
            buttons = self.driver.find_elements(By.CSS_SELECTOR, 'a.pagination-next:not(.disabled)')
            if buttons:
                buttons[0].click()
                self.current_page += 1
                time.sleep(3)
                return True
            return False
        except:
            return False

    def extract_from_url(self, url, pages_limit=3):
        print(f"Processing: {url}")
        if self.get_page(url):
            self.extract_vehicle_data()
            for _ in range(2, pages_limit + 1):
                if self.navigate_to_next_page():
                    self.extract_vehicle_data()
                    if _ < pages_limit:
                        choice = input("Continue to next page? (y/n): ").strip().lower()
                        if choice not in ['y', 'yes']:
                            break
                else:
                    print("No more pages")
                    break

    def save_to_csv(self, filename="iaai_vehicles.csv"):
        os.makedirs(self.output_dir, exist_ok=True)
        path = os.path.join(self.output_dir, filename)
        if self.data:
            df = pd.DataFrame(self.data)
            df.to_csv(path, index=False, encoding='utf-8-sig')
            print(f"Saved {len(self.data)} vehicles to {path}")

            json_path = path.replace('.csv', '.json')
            df.to_json(json_path, orient='records', force_ascii=False)
            print(f"Saved JSON to {json_path}")

            print("\nSample data:")
            sample_cols = ['Title', 'Stock_Number', 'Primary_Damage', 'Odometer', 'ACV']
            available = [c for c in sample_cols if c in df.columns]
            if available:
                print(df[available].head(3).to_string(index=False))
            return True
        else:
            print("No data to save")
            return False

    def close(self):
        if self.driver:
            if self.cookies_file:
                self.save_cookies()
            self.driver.quit()

    def run(self, urls=None, pages_per_url=3):
        if urls is None:
            urls = [
                "https://www.iaai.com/Vehiclelisting/Cars/Acura",
                "https://www.iaai.com/Vehiclelisting/Cars/Honda",
                "https://www.iaai.com/Vehiclelisting/Cars/Toyota"
            ]

        if not self.setup_browser():
            return

        try:
            for i, url in enumerate(urls, 1):
                print(f"\nSite {i}/{len(urls)}: {url}")
                self.extract_from_url(url, pages_limit=pages_per_url)
                if i < len(urls):
                    c = input(f"Continue to next site? ({i+1}/{len(urls)}) (y/n): ").strip().lower()
                    if c not in ['y', 'yes']:
                        break
                time.sleep(2)

            self.save_to_csv()
            if self.data:
                print(f"\nTotal vehicles: {len(self.data)}")
        except Exception as e:
            print(f"Error: {e}")
        finally:
            self.close()


def main():
    extractor = IAAIVehicleExtractor(
        cookies_file="cookies.json",
        output_dir="output"
    )
    extractor.run(pages_per_url=2)


if __name__ == "__main__":
    main()

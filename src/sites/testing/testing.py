import json
import random
import re
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

class Testing:
    def __init__(self, driver_path, url):
        self.driver_path = driver_path
        self.url = url
        self.driver = None
        self.app_id = "your_app_id"  # Replace with your actual app_id
        self.ext_user_id = "your_ext_user_id"  # Replace with your actual ext_user_id

    def initialize_driver(self):
        print("Initializing WebDriver...")
        self.driver = webdriver.Chrome(executable_path=self.driver_path)  # or use another driver like webdriver.Firefox()
        self.driver.get(self.url)

    def wait_for_page_load(self):
        print("Waiting for the page to load...")
        WebDriverWait(self.driver, 20).until(EC.presence_of_element_located((By.TAG_NAME, "body")))
        print("Page loaded.")

    def click_accept_button(self):
        try:
            print("Checking for the accept button...")
            accept_button = self.driver.find_element(By.XPATH, "//button[text()='Accept']")
            if accept_button:
                print("Found the accept button. Clicking it...")
                accept_button.click()
                print("Clicked the accept button. Waiting for 5 seconds...")
                time.sleep(5)
        except Exception as e:
            print("Accept button not found or could not be clicked.")
            print(f"Error: {e}")

    def click_continue_button(self):
        try:
            print("Checking for the Continue button...")
            continue_button = self.driver.find_element(By.ID, "ContinueButton")
            if continue_button:
                print("Found the Continue button. Clicking it...")
                continue_button.click()
                print("Clicked the Continue button. Waiting for 5 seconds...")
                time.sleep(5)
        except Exception as e:
            print("Continue button not found or could not be clicked.")
            print(f"Error: {e}")

    def extract_json_data(self):
        page_source = self.driver.page_source
        print("Searching for the JSON object in the page source...")
        json_pattern = re.compile(r'({"SessionID".*?"ActionData":.*?})', re.DOTALL)
        match = json_pattern.search(page_source)

        if match:
            json_str = match.group(1)
            print("Found JSON object.")
            print("JSON String:")
            print(json_str)  # Output the JSON string

            try:
                form_data = json.loads(json_str)
                print("JSON parsed successfully.")

                # Extract data as needed
                extracted_data = []
                for item in form_data.get("Items", []):
                    item_id = item.get("ID")
                    item_value = item.get("Value")
                    extracted_data.append({
                        "item_id": item_id,
                        "item_value": item_value
                    })

                # Print the extracted data
                for item in extracted_data:
                    print("Item ID:", item["item_id"])
                    print("Item Value:", item["item_value"])
            except json.JSONDecodeError as e:
                print("Error parsing JSON.")
                print(f"Error: {e}")
        else:
            print("JSON object not found.")

    def close_browser(self):
        print("Closing the browser...")
        if self.driver:
            self.driver.quit()
        print("Browser closed.")

    def run(self):
        self.initialize_driver()
        self.wait_for_page_load()
        self.click_accept_button()
        self.click_continue_button()
        self.extract_json_data()
        input("Press Enter to close the browser and end the program...")
        self.close_browser()

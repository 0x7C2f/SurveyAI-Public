import json
import random
import re
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

class Qualitrics:
    def __init__(self, driver_path, url):
        self.driver_path = driver_path
        self.url = url
        self.driver = None
        self.app_id = "your_app_id"
        self.ext_user_id = "your_ext_user_id"

    def initialize_driver(self):
        print("Initializing WebDriver...")
        self.driver = webdriver.Chrome(executable_path=self.driver_path)  # or use another driver like webdriver.Firefox()
        self.driver.get(self.url)

    def wait_for_form(self):
        print("Waiting for the form to load...")
        WebDriverWait(self.driver, 20).until(EC.presence_of_element_located((By.TAG_NAME, "form")))
        print("Form loaded.")

    def click_agreement(self):
        try:
            print("Checking for the agreement span...")
            agree_span = self.driver.find_element(By.XPATH, "//span[text()='Yes, I agree with the statements above']")
            if agree_span:
                print("Found the agreement span. Clicking it...")
                agree_span.click()
                print("Clicked the agreement span. Waiting for 5 seconds...")
                time.sleep(5)
        except Exception as e:
            print("Agreement span not found or could not be clicked.")
            print(f"Error: {e}")

    def click_next_button(self):
        try:
            print("Checking for the Next button...")
            next_button = self.driver.find_element(By.ID, "NextButton")
            if next_button:
                print("Found the Next button. Clicking it...")
                next_button.click()
                print("Clicked the Next button. Waiting for 5 seconds...")
                time.sleep(5)
        except Exception as e:
            print("Next button not found or could not be clicked.")
            print(f"Error: {e}")

    def extract_json(self):
        page_source = self.driver.page_source
        print("Searching for the JSON object in the page source...")
        json_pattern = re.compile(r'({"FormSessionID".*?"CookieActions":.*?})', re.DOTALL)
        match = json_pattern.search(page_source)

        if match:
            json_str = match.group(1)
            print("Found JSON object.")
            print("JSON String:")
            print(json_str)  # Output the JSON string

            try:
                form_data = json.loads(json_str)
                print("JSON parsed successfully.")

                # Extract questions and choices
                questions_and_choices = []
                for question_id, question_info in form_data["QuestionDefinitions"].items():
                    question_text = question_info["Language"]["EN"]["QuestionText"]
                    choices = [choice["Display"] for choice in question_info["Choices"].values()]
                    questions_and_choices.append({
                        "question_text": question_text,
                        "choices": choices
                    })

                # Print the extracted data
                for question in questions_and_choices:
                    print("Question:", question["question_text"])
                    print("Choices:", question["choices"])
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
        self.wait_for_form()
        self.click_agreement()
        self.click_next_button()
        self.extract_json()
        input("Press Enter to close the browser and end the program...")
        self.close_browser()

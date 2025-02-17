import json
import os
import random
import time
import requests
from bs4 import BeautifulSoup
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.by import By
from modules.HTMLProcessor import HTMLProcessor
from utils.ConfigResolver import ConfigResolver
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class CpxResearch:
    def __init__(self, driver):
        self.driver = driver
        self.survey_data = None
        config_resolver = ConfigResolver()
        self.app_id = config_resolver.load_config('env', '.env', 'app_id')
        self.ext_user_id = config_resolver.load_config('env', '.env', 'ext_user_id')
        self.base_url = config_resolver.load_config('json', 'config.json', 'sites/cpxresearch/base_url')
        self.html_processor = HTMLProcessor(driver)

    def open_url(self, url):
        logger.info(f"Opening URL: {url}")
        self.driver.get(url)

        try:
            WebDriverWait(self.driver, 30).until(
                EC.presence_of_element_located((By.CLASS_NAME, "main-content"))
            )
        except Exception as e:
            logger.error(f"Page load failed: {e}")

    def construct_url(self, endpoint='', **params):
        base_url = self.base_url.rstrip('/')
        url = f"{base_url}/{endpoint}".rstrip('/')
        url += f"?app_id={self.app_id}&ext_user_id={self.ext_user_id}"

        if params:
            url += '&' + '&'.join(f"{key}={value}" for key, value in params.items())

        url += f"&survey_id={random.randint(1, 100)}"
        return url

    def read_html_or_extract_url(self):
        file_path = 'src/sites/cpxresearch/dumps/page_clean.html'

        if os.path.isfile(file_path):
            with open(file_path, 'r', encoding='utf-8') as file:
                soup = BeautifulSoup(file.read(), 'html.parser')
                form_tag = soup.find('form')
                return form_tag['action'] if form_tag else None
        return None

    def fetch_and_parse_json(self, url):
        try:
            response = requests.get(url)
            response.raise_for_status()
            return self.parse_json_response(response.json())
        except Exception as e:
            logger.error(f"API request failed: {e}")
            return None

    def parse_json_response(self, data):
        try:
            if data.get("status") != "success":
                return None

            return {
                "question_key": data["question_key"],
                "question_text": data["question_text"],
                "question_type": data["question_type"],
                "answers": [
                    {"key": key, "text": answer["text"]}
                    for key, answer in data.get("answers", {}).items()
                ]
            }
        except KeyError as e:
            logger.error(f"Missing key in response: {e}")
            return None

    def run(self):
        try:
            url = self.construct_url()
            if not url:
                raise ValueError("Invalid URL construction")

            self.open_url(url)
            time.sleep(2)

            self.html_processor.process_html("cpxresearch")
            extracted_url = self.read_html_or_extract_url()

            if not extracted_url:
                raise ValueError("No action URL found in HTML")

            self.survey_data = self.fetch_and_parse_json(extracted_url)
            return self.survey_data

        except Exception as e:
            logger.error(f"CPX research execution failed: {e}")
            return None

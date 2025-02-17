import time
from httpcore import TimeoutException
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.action_chains import ActionChains
from selenium.common.exceptions import NoSuchElementException, StaleElementReferenceException
class SurveyProcessor:
    def __init__(self, driver):
        self.driver = driver
        self.wait = WebDriverWait(driver, 15)
    # region Processing Methods
    def process_elements(self):
        """Main processing loop for survey elements"""
        try:
            question_title = self.get_question_title()
            question_type, options = self.identify_question_type()
            if not question_type and not options:
                self.handle_survey_selection()
            else:
                self.check_qualification()
            return question_title, question_type, options
        except StaleElementReferenceException:
            print("Elements changed, re-processing...")
            return self.process_elements()
    def get_question_title(self):
        """Safely retrieve question title text"""
        title_element = self.wait.until(
            EC.visibility_of_element_located((By.CSS_SELECTOR, ".question-title"))
        )
        return title_element.text.strip()
    def identify_question_type(self):
        """Identify question type and available options"""
        options = []
        question_type = None
        # Check different question types in priority order
        question_type = self._process_options('input[type="radio"]', options) or \
                        self._process_options('input[type="checkbox"]', options) or \
                        self._process_text_input('input[type="number"]', options) or \
                        self._process_text_input('input[type="text"]', options)
        return question_type, options
    def _process_options(self, selector, options):
        """Process choice-based questions (radio/checkboxes)"""
        elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
        if not elements:
            return None
        for element in elements:
            input_id = element.get_attribute('id')
            label = self.driver.find_element(By.CSS_SELECTOR, f'label[for="{input_id}"]')
            options.append((input_id, label.text.strip()))
        return 'single_punch' if 'radio' in selector else 'multi_punch'
    def _process_text_input(self, selector, options):
        """Process text/number input fields"""
        elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
        if not elements:
            return None
        for element in elements:
            placeholder = element.get_attribute('placeholder') or 'text input'
            options.append((element.get_attribute('id'), placeholder))
        return 'Numbers' if 'number' in selector else 'Line Text'
    # endregion
    # region Handling Methods
    def handle_survey_selection(self):
        """Handle survey card selection process"""
        try:
            cards = self.wait.until(
                EC.presence_of_all_elements_located((By.XPATH, "//div[starts-with(@id, 'survey_card_')]"))
            )
            for card in cards[:1]:  # Process first card only
                self._process_card(card)
                self._start_survey()
                break
        except TimeoutException:
            print("No survey cards found")
            raise
    def _process_card(self, card):
        """Extract and display card details"""
        details = {
            'points': card.find_element(By.CSS_SELECTOR, ".left h4#payout_showed").text,
            'stars': len(card.find_elements(By.CSS_SELECTOR, ".stars img[src='assets/img/icon-star-checked.png']")),
            'ratings': card.find_element(By.CSS_SELECTOR, ".right p").text,
            'time': f"{card.find_element(By.CSS_SELECTOR, '.time h5').text} {card.find_element(By.CSS_SELECTOR, '.time + p').text.strip()}"
        }
        for key, value in details.items():
            print(f"{key.capitalize()}: {value}")
        link = card.find_element(By.CSS_SELECTOR, ".stretched-link.arrow-btn")
        ActionChains(self.driver).move_to_element(link).click().perform()
    def _start_survey(self):
        """Handle survey start button"""
        try:
            start_btn = self.wait.until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, "#go_to_survey"))
            )
            start_btn.click()
            print("Starting survey...")
            # Wait for new page load
            self.wait.until(EC.url_changes(self.driver.current_url))
            print(f"New page loaded: {self.driver.current_url}")
        except TimeoutException:
            print("Survey start button not found")
    def check_qualification(self):
        """Check if user qualifies for survey"""
        try:
            if self.driver.find_element(By.CSS_SELECTOR, "#go_to_survey").is_displayed():
                print("Qualification check passed")
        except NoSuchElementException:
            print("No qualification check element found")
    # endregion

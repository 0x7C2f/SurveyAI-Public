from urllib.parse import urlparse
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.by import By
from selenium.webdriver.common.action_chains import ActionChains
from selenium.common.exceptions import NoSuchElementException, TimeoutException
def get_base_url(url):
    parsed_url = urlparse(url)
    return f"{parsed_url.scheme}://{parsed_url.netloc}"
class SeleniumInterface:
    def __init__(self, driver):
        self.driver = driver
    def is_page_scrolled_to_bottom(self):
        return self.driver.execute_script(
            "return (window.innerHeight + window.scrollY) >= document.body.scrollHeight"
        )
    def answer_question(self, response, question_type):
        try:
            if question_type in {"Line Text", "Numbers"}:
                input_field = WebDriverWait(self.driver, 10).until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, 'input[type="text"]'))
                )
                input_field.clear()
                input_field.send_keys(response)
                print(f"Entered text: '{response}'")
            elif question_type == "single_punch":
                radio = WebDriverWait(self.driver, 10).until(
                    EC.element_to_be_clickable((By.CSS_SELECTOR, f'input[type="radio"][value="{response}"]'))
                )
                self.driver.execute_script("arguments[0].click();", radio)
                print(f"Selected radio option: '{response}'")
            elif question_type == "multi_punch":
                responses = [r.strip() for r in response.split(',')]
                for resp in responses:
                    checkbox = WebDriverWait(self.driver, 10).until(
                        EC.element_to_be_clickable((By.CSS_SELECTOR, f'input[type="checkbox"][value="{resp}"]'))
                    )
                    self.driver.execute_script("arguments[0].click();", checkbox)
                    print(f"Checked option: '{resp}'")
            else:
                print(f"Unhandled question type: {question_type}")
                return
            self._submit_answer()
        except (NoSuchElementException, TimeoutException) as e:
            print(f"Element interaction failed: {str(e)}")
            raise
    def _submit_answer(self):
        try:
            submit_btn = WebDriverWait(self.driver, 15).until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, 'button.btn.btn-blue.rounded-circle[type="submit"]'))
            )
            ActionChains(self.driver).move_to_element(submit_btn).click().perform()
            print("Submission successful")
            WebDriverWait(self.driver, 10).until(EC.staleness_of(submit_btn))
        except TimeoutException:
            print("Timeout waiting for submission completion")

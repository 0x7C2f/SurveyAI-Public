from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

def click_handler(driver, locator, locator_type="xpath"):
    original_window = driver.current_window_handle
    initial_url = driver.current_url
    
    try:
        if locator_type.lower() == "xpath":
            element = WebDriverWait(driver, 10).until(EC.element_to_be_clickable((By.XPATH, locator)))
        elif locator_type.lower() == "css":
            element = WebDriverWait(driver, 10).until(EC.element_to_be_clickable((By.CSS_SELECTOR, locator)))
        elif locator_type.lower() == "id":
            element = WebDriverWait(driver, 10).until(EC.element_to_be_clickable((By.ID, locator)))
        else:
            raise ValueError("Invalid locator type. Must be 'xpath', 'css', or 'id'.")

        # Attempt to click the element using normal Selenium click
        try:
            element.click()
        except Exception as click_error:
            print(f"Normal click failed: {click_error}")
            # Try clicking using JavaScript if normal click fails
            driver.execute_script("arguments[0].click();", element)
        
        # Wait for new window or tab to open
        WebDriverWait(driver, 10).until(EC.number_of_windows_to_be(2))

        # Switch to the new window or tab
        for window_handle in driver.window_handles:
            if window_handle != original_window:
                driver.switch_to.window(window_handle)
                break

        # Check if the URL has changed indicating a redirect
        if driver.current_url != initial_url:
            print("Redirect occurred. Current URL:", driver.current_url)
        else:
            print("No redirect. Current URL:", driver.current_url)

    except Exception as e:
        print(f"Error handling element click: {e}")
    finally:
        # Ensure you handle the switch back to the original window or tab
        driver.switch_to.window(original_window)

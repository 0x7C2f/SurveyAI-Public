"""
Main application entry point for survey automation system
"""
import undetected_chromedriver as uc
from modules.SurveyRouter import SurveyRouter
from modules.api.AIModelClient import AIModelClient
from modules.DatabaseManager import DatabaseManager
from utils.ConfigResolver import ConfigResolver
def select_site(config: ConfigResolver) -> str:
    """Display site selection menu with config-based default"""
    sites = {
        1: "timewall",
        2: "cpxresearch",
        3: "cloudresearch",
        4: "testing"
    }
    default_site = config.get("selenium.default_site", "cpxresearch")
    while True:
        print("\nAvailable Survey Sites:")
        for key, value in sites.items():
            print(f"{key}: {value}{' (default)' if value == default_site else ''}")
        user_input = input(f"Enter number [1-4] (default={default_site}): ").strip()
        if not user_input:
            return default_site
        if user_input.isdigit() and (choice := int(user_input)) in sites:
            return sites[choice]
        print("Invalid input. Please enter a valid number.")
def main():
    """Main execution flow"""
    config = ConfigResolver()
    try:
        config.load_env_variables()
        config.load_config('json', 'config.json')
        site = select_site(config)
        site_config = config.get_site_config(site)
        selenium_cfg = config.selenium_settings
        # Initialize DatabaseManager
        db_file = config.get("database.db_file", "default_surveys.db")  # Add default
        db_manager = DatabaseManager(db_file)
        options = uc.ChromeOptions()
        options.headless = selenium_cfg.get('headless', False)
        running = True
        while running:
            driver = uc.Chrome(options=options)
            try:
                router = SurveyRouter(
                    driver=driver,
                    site=site,
                    site_config=site_config,
                    db_manager=db_manager
                )
                router.run()
            except Exception as e:
                print(f"Runtime error: {str(e)}")
            finally:
                if not selenium_cfg.get('persistent', False):
                    driver.quit()
                    print("Browser session closed")
                # Continuation logic adjusted for persistent mode
                if selenium_cfg.get('persistent', False):
                    running = input("Continue with next survey? (y/n): ").lower() == 'y'
                else:
                    running = False  # Non-persistent runs once unless loop logic is adjusted
    except Exception as e:
        print(f"Fatal error: {str(e)}")
if __name__ == "__main__":
    main()

"""
Routes surveys to appropriate site handlers and manages data persistence
"""
from dataclasses import dataclass
import logging
from modules.DatabaseManager import DatabaseManager
from utils.ConfigResolver import ConfigResolver
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)
@dataclass
class SurveyRouter:
    driver: any
    site: str
    site_config: dict
    db_manager: DatabaseManager
    site_instance: any = None
    def __post_init__(self):
        """Add validation for required components"""
        if not self.db_manager:
            raise ValueError("DatabaseManager must be provided")
        if not self.site_config:
            raise ValueError("Site configuration is required")
        self._initialize_site()
    def _initialize_site(self):
        """Initialize the appropriate site handler based on configuration"""
        site_initializers = {
            "cloudresearch": self._init_cloudresearch,
            "cpxresearch": self._init_cpxresearch,
            "timewall": self._init_timewall,
            "testing": self._init_testing
        }
        if self.site in site_initializers:
            site_initializers[self.site]()
        else:
            raise ValueError(f"Unsupported survey site: {self.site}")
    def run(self):
        """Execute survey processing workflow"""
        if not self.site_instance:
            logger.error("Site handler not initialized")
            return False
        try:
            result = self.site_instance.run()
            if not result:
                logger.warning("No valid survey results obtained")
                return False
            insert_success = self.db_manager.insert_survey_data(
                platform=self.site,
                survey_data=result
            )
            if insert_success:
                logger.info("Survey data successfully recorded in database")
                return True
            logger.error("Failed to save survey results to database")
            return False
        except Exception as e:
            logger.error(f"Survey processing failed: {str(e)}", exc_info=True)
            return False
    def _init_cloudresearch(self):
        """Initialize CloudResearch survey handler"""
        from sites.cloudresearch.cloudresearch import CloudResearch
        self.site_instance = CloudResearch(
            driver=self.driver,
            base_url=self.site_config.get('base_url'),
            config=self.site_config
        )
        logger.info(f"Initialized CloudResearch handler for {self.site_config.get('base_url')}")
    def _init_cpxresearch(self):
        """Initialize CPXResearch survey handler"""
        from sites.cpxresearch.cpxresearch import CpxResearch
        self.site_instance = CpxResearch(
            driver=self.driver,
            base_url=self.site_config.get('base_url'),
            credentials=self.site_config.get('login_credentials')
        )
        logger.info(f"Initialized CPXResearch handler with user {self.site_config.get('login_credentials').get('username')}")
    def _init_timewall(self):
        """Initialize TimeWall survey handler"""
        from sites.timewall.timewall import TimeWall
        self.site_instance = TimeWall(
            driver=self.driver,
            base_url=self.site_config.get('base_url'),
            config=self.site_config
        )
        logger.info(f"Initialized TimeWall handler with configuration {self.site_config}")
    def _init_testing(self):
        """Initialize testing environment handler"""
        from sites.testing.testing import Testing
        self.site_instance = Testing(
            driver=self.driver,
            config=self.site_config
        )
        logger.info("Initialized testing environment with config: %s", self.site_config)

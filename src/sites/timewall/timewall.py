class TimeWall:
    def __init__(self, driver, base_url):
        self.driver = driver
        self.base_url = base_url
        self._initialize_site()

    def _initialize_site(self):
        print("Hello World")

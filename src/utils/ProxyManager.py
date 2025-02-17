from browsermobproxy import Server

class BrowserMobProxy:
    def __init__(self, bmp_path):
        """
        Initialize the BrowserMob Proxy manager.

        Parameters:
        - bmp_path: Path to the BrowserMob Proxy binary.
        """
        self.bmp_path = bmp_path
        self.server = None
        self.proxy = None

    def start(self):
        """
        Start the BrowserMob Proxy server and create a proxy instance.
        """
        if self.server is not None:
            raise RuntimeError("Proxy server is already running.")

        # Start BrowserMob Proxy with the default port
        self.server = Server(self.bmp_path)
        self.server.start()
        self.proxy = self.server.create_proxy()
        print("Proxy server started")

    def stop(self):
        """
        Stop the BrowserMob Proxy server.
        """
        if self.server is None:
            raise RuntimeError("Proxy server is not running.")

        self.server.stop()
        self.server = None
        self.proxy = None
        print("Proxy server stopped.")

    def get_proxy(self):
        """
        Get the proxy instance.

        Returns:
        - proxy: The proxy instance created by the server.
        """
        if self.proxy is None:
            raise RuntimeError("Proxy server is not running.")
        return self.proxy

    def new_har(self, name):
        """
        Start a new HAR capture.

        Parameters:
        - name: Name for the HAR capture.
        """
        if self.proxy is None:
            raise RuntimeError("Proxy server is not running.")
        self.proxy.new_har(name)

    def get_har(self):
        """
        Get the HAR data.

        Returns:
        - HAR data as a dictionary.
        """
        if self.proxy is None:
            raise RuntimeError("Proxy server is not running.")
        return self.proxy.har

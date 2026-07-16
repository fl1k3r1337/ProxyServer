class HttpRequest:
    def __init__(self):
        self.method: str = ""
        self.url: str = ""
        self.headers: dict = {}
        self.body: bytes = b""
        self.target_host: str = ""
        self.target_port: int = 80
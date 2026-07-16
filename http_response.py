class HttpResponse:
    def __init__(self):
        self.status_code = 0
        self.status_msg: str = ""
        self.headers: dict = {}
        self.body: bytes = b""

from urllib.parse import urlparse

from http_request import HttpRequest
from http_response import HttpResponse


class HttpParser:
    @staticmethod
    def parse_request(raw_data: bytes) -> HttpRequest:
        request = HttpRequest()
        try:
            header_part = raw_data.split(b"\r\n\r\n")[0]
            lines = header_part.split(b"\r\n")

            start_line = lines[0].decode(errors="ignore").split(" ")
            if len(start_line) < 3:
                return request

            request.method = start_line[0]
            request.url = start_line[1]

            if request.method == "CONNECT":
                host_port = request.url.split(":")
                request.target_host = host_port[0]
                request.target_port = int(host_port[1]) if len(host_port) > 1 else 443
            else:
                parsed = urlparse(request.url)
                request.target_host = parsed.hostname or ""
                request.target_port = parsed.port or 80

                if not request.target_host:
                    for line in lines[1:]:
                        if line.lower().startswith(b"host:"):
                            h = line.split(b":")[1].strip().decode()
                            request.target_host = h

        except Exception:
            pass

        return request

    @staticmethod
    def parse_response(raw_data: bytes) -> HttpResponse:
        res = HttpResponse()
        try:
            lines = raw_data.split(b"\r\n")
            if not lines: return res

            parts = lines[0].decode().split(" ", 2)
            if len(parts) >= 2:
                res.status_code = int(parts[1])
                res.status_msg = parts[2] if len(parts) > 2 else ""
        except:
            pass
        return res

    @staticmethod
    def parse_response_line(raw_data: bytes) -> str:
        try:
            first_line = raw_data.split(b"\r\n")[0].decode(errors="ignore")
            return first_line
        except Exception:
            return "Unknown Response"
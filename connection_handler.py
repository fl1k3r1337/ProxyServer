from dns_resolver import DnsResolver
from http_forwader import HttpForwarder
from http_parser import HttpParser
from tunnel_handler import TunnelHandler

BAD_GATEWAY_MESSAGE = b"HTTP/1.1 502 Bad Gateway\r\nContent-Length: 0\r\nConnection: close\r\n\r\n"


class ConnectionHandler:
    def __init__(self, reader, writer, config, logger):
        self.reader = reader
        self.writer = writer
        self.config = config
        self.logger = logger

        self.parser = HttpParser()
        self.tunnel_handler = TunnelHandler(logger)
        self.forwarder = HttpForwarder(DnsResolver(), logger)

    async def handle(self):
        try:
            data = await self.reader.read(8192)
            if not data:
                return
            else:
                first_line = data.split(b"\r\n")[0].decode(errors="ignore")
                self.logger.info(first_line)

            request = self.parser.parse_request(data)
            # self.logger.info(f"==> {request.method} {request.target_host}:{request.target_port}")
            if not request.target_host:
                self.logger.error("Не удалось определить целевой хост")
                return

            if request.method == "CONNECT":
                await self.tunnel_handler.tunnel(request, self.reader, self.writer)
            else:
                await self.forwarder.forward(request, data, self.writer)

        except Exception as e:
            self.logger.error(f"Ошибка в ConnectionHandler: {e}")
        finally:
            self.writer.close()
            await self.writer.wait_closed()

# https, асинхронность, возможность подключаться из браузера
import asyncio

from http_parser import HttpParser
from http_request import HttpRequest

BAD_GATEWAY_MESSAGE = b"HTTP/1.1 502 Bad Gateway\r\nContent-Length: 0\r\nConnection: close\r\n\r\n"


class HttpForwarder:
    def __init__(self, dns_resolver, logger):
        self.dns_resolver = dns_resolver
        self.logger = logger

    async def forward(self, request: HttpRequest, raw_data: bytes, client_writer):
        remote_writer = None
        try:
            target_ip = await self.dns_resolver.resolve(request.target_host)

            remote_reader, remote_writer = await asyncio.wait_for(
                asyncio.open_connection(target_ip, request.target_port),
                timeout=5
            )

            remote_writer.write(raw_data)
            await remote_writer.drain()

            data = await remote_reader.read(8192)
            if data:
                res_line = HttpParser.parse_response_line(data)
                self.logger.info(f"<== {res_line} from {request.target_host}")
                client_writer.write(data)
                await client_writer.drain()

            while True:
                data = await remote_reader.read(8192)
                if not data:
                    break
                client_writer.write(data)
                await client_writer.drain()

        except asyncio.TimeoutError:
            self.logger.error(f"!!! Timeout connecting to {request.target_host}")
            client_writer.write(BAD_GATEWAY_MESSAGE)
        except Exception as e:
            self.logger.error(f"!!! Forwarding error to {request.target_host}: {e}")
            client_writer.write(BAD_GATEWAY_MESSAGE)
        finally:
            if remote_writer:
                remote_writer.close()
                await remote_writer.wait_closed()

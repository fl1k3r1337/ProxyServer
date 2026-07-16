import asyncio

from http_request import HttpRequest

CONNECTION_ESTABLISHED_MESSAGE = b"HTTP/1.1 200 Connection Established\r\n\r\n"

class TunnelHandler():
    def __init__(self, logger):
        self.logger = logger

    async def tunnel(self, request: HttpRequest, client_reader, client_writer):
        host = request.target_host
        port = request.target_port

        try:
            remote_reader, remote_writer = await asyncio.open_connection(host, port)

            client_writer.write(CONNECTION_ESTABLISHED_MESSAGE)
            await client_writer.drain()

            self.logger.info(f"[*] Tunnel established: {host}:{port}")

            await asyncio.gather(
                self.relay(client_reader, remote_writer),
                self.relay(remote_reader, client_writer),
                return_exceptions=True
            )
        except Exception as e:
            self.logger.error(f"Tunnel error: {e}")
        finally:
            client_writer.close()
            await client_writer.wait_closed()

    async def relay(self, reader, writer):
        try:
            while True:
                data = await reader.read(8192)
                if not data:
                    break
                writer.write(data)
                await writer.drain()
        except Exception:
            pass
        finally:
            writer.close()
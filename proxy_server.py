import asyncio

from connection_handler import ConnectionHandler


class ProxyServer:
    def __init__(self, config, logger):
        self.config = config
        self.logger = logger
        self.server = None
        self.semaphore = asyncio.Semaphore(50)

    async def start(self, host, port):
        self.server = await asyncio.start_server(
            self.handle_client, host, port
        )
        self.logger.info(f"Сервер запущен на {host}:{port}")

        async with self.server:
            await self.server.serve_forever()

    async def handle_client(self, reader, writer):
        # addr = writer.get_extra_info("peername")
        # self.logger.info(f"Новое подключение от {addr}")
        async with self.semaphore:
            handler = ConnectionHandler(reader, writer, self.config, self.logger)
            await handler.handle()

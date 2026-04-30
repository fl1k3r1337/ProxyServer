import asyncio
from logging import DEBUG

from proxy_server import ProxyServer
from logger import setup_logger


def main():
    logger = setup_logger(level=DEBUG)
    config = {}
    proxy = ProxyServer(config, logger)

    try:
        logger.info("Запуск прокси-сервера...")
        asyncio.run(proxy.start("127.0.0.1", 8081))
    except KeyboardInterrupt:
        logger.warning("Сервер остановлен пользователем.")
        # proxy.stop()


if __name__ == "__main__":
    main()
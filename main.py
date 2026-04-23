from ProxyServer import ProxyServer
from Logger import Logger


def main():
    logger = Logger(level=1)
    config = {}
    proxy: ProxyServer.ProxyServer = ProxyServer(config, logger)
    try:
        proxy.start("127.0.0.1", 8081)
    except KeyboardInterrupt:
        print("\nStopping server...")
        proxy.stop()


if __name__ == "__main__":
    main()
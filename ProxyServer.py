import socket
import threading

import Logger
import ConnectionHandler


class ProxyServer:
    def __init__(self, config, logger: Logger):
        self.config = config
        self.server_is_running = True
        self.logger = logger
        self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    def start(self, host, port):
        # self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.server_socket.bind((host, port))
        self.server_socket.listen(5)
        self.server_socket.settimeout(5)
        self.logger.info("Server is running")
        self.accept_connections()

    def stop(self):
        self.server_socket.close()
        self.server_is_running = False

    def accept_connections(self):
        while self.server_is_running:
            try:
                client_socket, addr = self.server_socket.accept()
                self.logger.info("New connection from " + str(addr))
                client_socket.settimeout(3)
                handler = ConnectionHandler.ConnectionHandler(client_socket, self.config, self.logger)
                thread = threading.Thread(target=self.client_task, args=(handler, client_socket),daemon=True)
                thread.start()

            except socket.timeout:
                continue

    def client_task(self, handler: ConnectionHandler.ConnectionHandler, client_socket: socket.socket):
        try:
            handler.handle()
        except Exception as e:
            self.logger.error(f"Ошибка handle(): {e}")
        finally:
            client_socket.close()


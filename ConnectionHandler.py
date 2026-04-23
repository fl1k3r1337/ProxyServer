import socket
from select import select
from urllib.parse import urlparse

import Logger


class ConnectionHandler:
    def __init__(self, sock: socket.socket, config, logger: Logger):
        self.client_socket = sock
        self.config = config
        self.logger = logger

    def handle(self):
        try:
            request_data = b""
            while True:
                data = self.client_socket.recv(4096)
                if not data:
                    return
                request_data += data
                if b"\r\n\r\n" in request_data:
                    break

            headers_part = request_data[:request_data.find(b"\r\n\r\n")].split(b"\r\n")
            start_line = headers_part[0].decode(errors="ignore")
            self.logger.info(start_line)
            if len(start_line.split(" ")) == 3:
                method, url, version = start_line.split(" ")
            else:
                return

            if method == "CONNECT":
                host, port = url.split(":")
                port = int(port)

                server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                server_socket.settimeout(3)

                try:
                    server_socket.connect((host, port))
                except Exception:
                    # self.client_socket.sendall(b"HTTP/1.1 502 Bad Gateway\r\n\r\n")
                    self.client_socket.sendall(
                        b"HTTP/1.1 502 Bad Gateway\r\n"
                        b"Content-Length: 0\r\n"
                        b"Connection: close\r\n"
                        b"\r\n"
                    )
                    return

                self.client_socket.sendall(b"HTTP/1.1 200 Connection Established\r\n\r\n")

                self.tunnel(self.client_socket, server_socket)
            else:
                parsed_url = urlparse(url)
                host = parsed_url.hostname
                if host is None:
                    for part in headers_part:
                        if part.lower().startswith(b"host:"):
                            host = part.split(b":")[1].strip().decode()
                            break

                port = parsed_url.port
                if port is None:
                    port = 80
                path = parsed_url.path
                if parsed_url.query:
                    path += "?" + parsed_url.query
                if path == "":
                    path = "/"

                server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                server_socket.settimeout(3)

                try:
                    server_socket.connect((host, port))
                except Exception:
                    # self.client_socket.sendall(b"HTTP/1.1 502 Bad Gateway\r\n\r\n")
                    self.client_socket.sendall(
                        b"HTTP/1.1 502 Bad Gateway\r\n"
                        b"Content-Length: 0\r\n"
                        b"Connection: close\r\n"
                        b"\r\n"
                    )
                    return

                new_data = (method + " " + path + " " + version + "\r\n").encode()


                for part in headers_part[1:]:
                    if part.lower().startswith(b"host:"):
                        new_host = f"Host: {host}\r\n".encode()
                        new_data += new_host
                    else:
                        new_data += part + b"\r\n"

                new_data += b"\r\n"

                try:
                    server_socket.sendall(new_data)

                    while True:
                        data = server_socket.recv(4096)
                        if not data:
                            break
                        self.client_socket.sendall(data)
                except socket.timeout:
                    # self.logger.error("Socket timeout")
                    return
                finally:
                    server_socket.close()

        except socket.timeout:
            self.logger.error("Client socket timeout")
            return

    def tunnel(self, client_socket: socket.socket, server_socket: socket.socket):
        # client_socket.setblocking(False)
        # server_socket.setblocking(False)



        try:
            while True:
                readable_sockets, _, _ = select([client_socket, server_socket], [], [], 10)
                if not readable_sockets:
                    break
                for sock in readable_sockets:
                    try:
                        data = sock.recv(4096)
                        if not data:
                            return

                        if sock is client_socket:
                            server_socket.sendall(data)
                        else:
                            client_socket.sendall(data)
                    except BlockingIOError:
                        continue
        finally:
            server_socket.close()
            client_socket.close()

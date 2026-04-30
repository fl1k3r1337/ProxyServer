import asyncio
import time

import socket


class DnsResolver:
    def __init__(self, ttl: int = 300):
        self.cache = {}
        self.ttl = ttl

    async def resolve(self, hostname: str) -> str:
        if self.is_cached(hostname):
            ip, timestamp = self.cache[hostname]
            if time.time() - timestamp < self.ttl:
                return ip

        try:
            loop = asyncio.get_running_loop()
            addr_info = await loop.getaddrinfo(
                hostname, None, family=socket.AF_INET
            )
            ip = addr_info[0][4][0]

            self.cache[hostname] = ip, time.time()
            return ip

        except Exception:
            return hostname


    def is_cached(self, hostname: str) -> bool:
        return hostname in self.cache
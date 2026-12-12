import asyncio
import aiohttp

URL = "http://localhost:8080/"


async def main():
    async with aiohttp.ClientSession() as session:
        async with session.get(URL) as odgovor:
            print(odgovor.status)


asyncio.run(main())

# Kako pokrenuti?

# Terminal 1
# cd RS5/examples/2.2
# python3 http_posluzitelj.py

# Terminal 2
# cd RS5/examples/2.1
# python3 http_klijent.py
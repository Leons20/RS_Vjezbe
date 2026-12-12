import asyncio
from aiohttp import ClientSession, web


async def status(request):
    return web.json_response({"status": "aktivan"})


async def main():
    app = web.Application()
    app.router.add_get("/status", status)

    print("Pokrećem poslužitelj na http://localhost:8080/")

    async with ClientSession() as session:
        runner = web.AppRunner(app)
        await runner.setup()  # Priprema aplikaciju za posluživanje zahtjeva.
        try:
            site = web.TCPSite(runner, "localhost", 8080)
            await site.start()  # Počinje slušati na zadanoj adresi i portu.
            await asyncio.Event().wait()  # Čeka prekid dok poslužitelj obrađuje zahtjeve.
        finally:
            await runner.cleanup()  # Zaustavlja poslužitelj i oslobađa njegove resurse.


asyncio.run(main())

# Kako pokrenuti?

# Terminal 1
# cd RS5/examples/3.2
# python3 primjer_apprunner.py

# Terminal 2 (Klijent curl)
# curl -X GET http://localhost:8080/status
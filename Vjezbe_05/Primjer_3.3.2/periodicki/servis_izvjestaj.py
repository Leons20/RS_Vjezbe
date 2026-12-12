import asyncio
from aiohttp import ClientError, ClientSession, ClientTimeout, web

async def dohvati_posljednji_status(request):
    stanje = request.app["stanje"]
    return web.json_response(stanje["posljednji_status"])


async def periodicki_provjeri_status(stanje):
    async with ClientSession(timeout=ClientTimeout(total=5)) as session:
        while True:
            try:
                async with session.get("http://localhost:8081/status") as odgovor:
                    odgovor.raise_for_status()
                    stanje["posljednji_status"] = await odgovor.json()
            except (ClientError, asyncio.TimeoutError):
                stanje["posljednji_status"] = {"status": "provjera nije uspjela"}

            await asyncio.sleep(3)


async def main():
    app = web.Application()
    stanje = {"posljednji_status": {"status": "čeka se prva provjera"}}
    app["stanje"] = stanje
    app.router.add_get("/health-check", dohvati_posljednji_status)

    runner = web.AppRunner(app)
    await runner.setup()
    try:
        site = web.TCPSite(runner, "localhost", 8080)
        await site.start()
        await periodicki_provjeri_status(stanje)
    finally:
        await runner.cleanup()


if __name__ == "__main__":
    asyncio.run(main())
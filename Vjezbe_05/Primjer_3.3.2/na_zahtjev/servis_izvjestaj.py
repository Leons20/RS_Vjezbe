from aiohttp import ClientSession, web

async def provjeri_status(request):
    async with ClientSession() as session:
        async with session.get("http://localhost:8081/status") as odgovor: # šalje prema MonitoringServisu
            odgovor.raise_for_status()
            status = await odgovor.json()
    return web.json_response(status)

app = web.Application()
app.router.add_get("/health-check", provjeri_status)
web.run_app(app, host="localhost", port=8080)

# Kako pokrenuti?

# Terminal1
# cd RS5/examples/3.3
# python3 servis_izvjestaj.py

# Terminal2
# cd RS5/examples/3.3
# python3 servis_monitor.py
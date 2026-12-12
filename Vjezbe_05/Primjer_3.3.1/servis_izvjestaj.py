import asyncio
from functools import partial
from aiohttp import ClientSession, web


async def get_report(request, session):
    async with session.get("http://localhost:8081/korisnici") as odgovor:
        odgovor.raise_for_status()
        studenti = await odgovor.json()
    izvjestaj = []
    for student in studenti:
        prosjeci = {}
        for kolegij, ocjene in student["ocjene"].items():
            prosjeci[kolegij] = round(sum(ocjene) / len(ocjene), 2) if ocjene else None
        izvjestaj.append(
            {"id": student["id"], "ime": student["ime"], "prosjeci": prosjeci}
        )
    return web.json_response(izvjestaj)


async def main():
    async with ClientSession() as session:
        app = web.Application()  # API
        # aiohttp prosljeđuje request, a partial() unaprijed veže argument session.
        # alternativno, možemo pohraniti session objekt globalno (app["session"] = session) i dohvatiti ga u get_report() pomoću request.app["session"].
        app.router.add_get("/izvjestaj", partial(get_report, session=session))
        # AppRunner upravlja pokretanjem i gašenjem poslužitelja
        runner = web.AppRunner(app)
        # Priprema aplikaciju za obradu HTTP zahtjeva u aktivnom event loopu.
        await runner.setup()
        try:
            # TCPSite određuje na kojoj će adresi i TCP portu servis slušati.
            site = web.TCPSite(runner, "localhost", 8080)
            # Otvara port 8080. Dolazni GET /izvjestaj sada pokreće get_report().
            await site.start()

            # main() ovdje čeka prekid, a event loop za to vrijeme obrađuje zahtjeve.
            await asyncio.Event().wait()
        finally:
            # Pri gašenju prestaje prihvaćati nove veze i oslobađa resurse poslužitelja.
            await runner.cleanup()


asyncio.run(main())

# Kako pokrenuti?

# Terminal1
# cd "RS5 - Mikroservisna arhitektura/examples/3.3/primjer-1"
# python3 servis_izvjestaj.py

# Terminal2
# cd "RS5 - Mikroservisna arhitektura/examples/3.3/primjer-1"
# python servis_korisnik.py

# Terminal3
# curl -X GET http://localhost:8080/izvjestaj
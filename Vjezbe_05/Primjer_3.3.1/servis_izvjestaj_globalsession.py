import asyncio
from aiohttp import ClientSession, web

# Ključ pod kojim aplikacija čuva zajedničku klijentsku sesiju.
SESSION = web.AppKey("session", ClientSession)


async def get_report(request):
    # aiohttp prosljeđuje handleru dolazni zahtjev za GET /izvjestaj.
    session = request.app[SESSION]

    # Istom klijentskom sesijom šaljemo odlazni zahtjev servisu korisnika.
    async with session.get("http://localhost:8081/korisnici") as odgovor:
        odgovor.raise_for_status()
        studenti = await odgovor.json()

    izvjestaj = []
    for student in studenti:
        prosjeci = {}
        for kolegij, ocjene in student["ocjene"].items():
            prosjeci[kolegij] = round(sum(ocjene) / len(ocjene), 2) if ocjene else None

        izvjestaj.append(
            {
                "id": student["id"],
                "ime": student["ime"],
                "prosjeci": prosjeci,
            }
        )

    return web.json_response(izvjestaj)


async def main():
    # Sesiju otvaramo jednom pri pokretanju servisa.
    async with ClientSession() as session:
        app = web.Application()
        app[SESSION] = session  # globalno pohranjujemo klijentsku sesiju u aplikaciju
        app.router.add_get("/izvjestaj", get_report)  # ne koristimo partial()

        runner = web.AppRunner(app)
        await runner.setup()

        try:
            site = web.TCPSite(runner, "localhost", 8080)
            await site.start()
            print("Servis izvještaja sluša na http://localhost:8080/izvjestaj")

            await asyncio.Event().wait()
        finally:
            await runner.cleanup()


if __name__ == "__main__":
    asyncio.run(main())

# Kako pokrenuti?

# Terminal1
# cd "RS5 - Mikroservisna arhitektura/examples/3.3/primjer-1"
# python3 servis_izvjestaj_globalsession.py

# Terminal2
# cd "RS5 - Mikroservisna arhitektura/examples/3.3/primjer-1"
# python servis_korisnik.py

# Terminal3
# curl -X GET http://localhost:8080/izvjestaj
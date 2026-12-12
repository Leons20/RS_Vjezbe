import asyncio, sqlite3, sys, grpc
from contextlib import closing
from pathlib import Path
from aiohttp import ClientError, ClientSession, web

if __package__:
    from . import business
else:
    # Zajednički modul je u mapi examples/5.3, jednu razinu iznad servisa.
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    import business

from protokoli import placanje_pb2, placanje_pb2_grpc
from razmjena_poruka import razmjena_poruka

BAZA = Path(__file__).with_name("narudzbe.db")
KATALOG = "http://127.0.0.1:8280"
KATALOG_DOGADAJI = KATALOG + "/dogadaji/cijene"
PLACANJE_DOGADAJI = "http://127.0.0.1:8282/dogadaji/placanja"
KLJUC_BAZE = web.AppKey("baza", sqlite3.Connection)
KLJUC_SESIJE = web.AppKey("sesija", ClientSession)


async def salji_naloge(baza, stub):
    while True:
        for nalog in business.nalozi_za_placanje(baza):
            zahtjev = placanje_pb2.ZahtjevZaPlacanje(**nalog)
            try:
                potvrda = await stub.KreirajPlacanje(zahtjev, timeout=3)
            except grpc.aio.AioRpcError:
                # Nalog ostaje u bazi i ponovit će se s istim identifikatorom narudžbe.
                break
            business.povezi_placanje(baza, nalog["narudzba_id"], potvrda.placanje_id)
        await asyncio.sleep(1)


async def pozadinski_rad(app):
    baza = app[KLJUC_BAZE]
    async with razmjena_poruka(
        baza,
        (KATALOG_DOGADAJI, business.zadnji_dogadaj_cijene, business.osvjezi_repliku),
        (PLACANJE_DOGADAJI, business.zadnji_ishod_placanja, business.zakljuci_narudzbe),
    ) as sesija, grpc.aio.insecure_channel("127.0.0.1:50051") as kanal:
        app[KLJUC_SESIJE] = sesija
        zadatak = asyncio.create_task(salji_naloge(baza, placanje_pb2_grpc.PlacanjeStub(kanal)))
        try:
            yield
        finally:
            zadatak.cancel()
            await asyncio.gather(zadatak, return_exceptions=True)


async def kreiraj_narudzbu(request):
    try:
        podaci = await request.json()
        proizvod_id = podaci["proizvod_id"]
        kolicina = podaci["kolicina"]
    except (ValueError, KeyError, TypeError) as greska:
        raise web.HTTPBadRequest(text="Pošaljite proizvod_id i kolicina.") from greska

    try:
        business.provjeri_stavku(proizvod_id, kolicina)
        async with request.app[KLJUC_SESIJE].get(f"{KATALOG}/proizvodi/{proizvod_id}") as odgovor:
            if odgovor.status == 404:
                raise web.HTTPNotFound(text="Proizvod ne postoji.")
            odgovor.raise_for_status()
            proizvod = await odgovor.json()
        narudzba = business.spremi_narudzbu(request.app[KLJUC_BAZE], proizvod, kolicina)
    except (ClientError, TimeoutError) as greska:
        raise web.HTTPServiceUnavailable(text="Katalog je nedostupan.") from greska
    except ValueError as greska:
        raise web.HTTPBadRequest(text=str(greska)) from greska

    narudzba_id = narudzba["narudzba_id"]
    return web.json_response(narudzba, status=202, headers={"Location": f"/narudzbe/{narudzba_id}"})


async def dohvati_narudzbu(request):
    narudzba = business.dohvati_narudzbu(request.app[KLJUC_BAZE], int(request.match_info["id"]))
    if narudzba is None:
        raise web.HTTPNotFound(text="Narudžba ne postoji.")
    return web.json_response(narudzba)


async def dohvati_katalog(request):
    return web.json_response(business.dohvati_katalog(request.app[KLJUC_BAZE]))


def napravi_app(baza):
    baza.row_factory = sqlite3.Row
    skripta = Path(__file__).with_name("izradi_narudzbe_bazu.sql")
    baza.executescript(skripta.read_text(encoding="utf-8"))

    app = web.Application()
    app[KLJUC_BAZE] = baza
    app.cleanup_ctx.append(pozadinski_rad)
    app.router.add_post("/narudzbe", kreiraj_narudzbu)
    app.router.add_get("/narudzbe/katalog", dohvati_katalog)
    app.router.add_get(r"/narudzbe/{id:[0-9]{1,18}}", dohvati_narudzbu)
    return app


if __name__ == "__main__":
    with closing(sqlite3.connect(BAZA)) as baza:
        web.run_app(napravi_app(baza), host="127.0.0.1", port=8281)

# Kako pokrenuti?
# Iz mape examples/5.3, nakon pripreme ovisnosti prema odjeljku 5.4.3:
# python3 narucivanje_servis/narucivanje_servis.py
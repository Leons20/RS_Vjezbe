import sqlite3, sys
from contextlib import closing
from pathlib import Path

from aiohttp import web

if __package__:
    from . import business
else:
    # Zajednički modul je u mapi examples/4.2, jednu razinu iznad servisa.
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    import business

from razmjena_poruka import procitaj_kursor, razmjena_poruka

BAZA = Path(__file__).with_name("narudzbe.db")
KATALOG_DOGADAJI = "http://127.0.0.1:8180/dogadaji/cijene"
PLACANJE_DOGADAJI = "http://127.0.0.1:8182/dogadaji/placanja"
KLJUC_BAZE = web.AppKey("baza", sqlite3.Connection)


async def pozadinski_rad(app):
    baza = app[KLJUC_BAZE]
    async with razmjena_poruka(
        baza,
        (KATALOG_DOGADAJI, business.zadnji_dogadaj_cijene, business.osvjezi_repliku),
        (PLACANJE_DOGADAJI, business.zadnji_ishod_placanja, business.zakljuci_narudzbe),
    ):
        yield


async def kreiraj_narudzbu(request):
    try:
        podaci = await request.json()
        proizvod_id = podaci["proizvod_id"]
        kolicina = podaci["kolicina"]
    except (ValueError, KeyError, TypeError) as greska:
        raise web.HTTPBadRequest(text="Pošaljite proizvod_id i kolicina.") from greska

    try:
        narudzba = business.spremi_narudzbu(request.app[KLJUC_BAZE], proizvod_id, kolicina)
    except ValueError as greska:
        raise web.HTTPBadRequest(text=str(greska)) from greska

    if narudzba is None:
        if not business.zadnji_dogadaj_cijene(request.app[KLJUC_BAZE]):
            raise web.HTTPServiceUnavailable(text="CQRS replika još nije učitana.")
        raise web.HTTPNotFound(text="Proizvod nije pronađen u CQRS replici.")

    narudzba_id = narudzba["narudzba_id"]
    return web.json_response(narudzba, status=202, headers={"Location": f"/narudzbe/{narudzba_id}"})


async def dohvati_narudzbu(request):
    narudzba = business.dohvati_narudzbu(request.app[KLJUC_BAZE], int(request.match_info["id"]))
    if narudzba is None:
        raise web.HTTPNotFound(text="Narudžba ne postoji.")
    return web.json_response(narudzba)


async def dohvati_katalog(request):
    return web.json_response(business.dohvati_katalog(request.app[KLJUC_BAZE]))


async def nalozi_za_placanje(request):
    return web.json_response(business.nalozi_za_placanje(request.app[KLJUC_BAZE], procitaj_kursor(request)))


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
    app.router.add_get("/naredbe/placanja", nalozi_za_placanje)
    return app


if __name__ == "__main__":
    with closing(sqlite3.connect(BAZA)) as baza:
        web.run_app(napravi_app(baza), host="127.0.0.1", port=8181)
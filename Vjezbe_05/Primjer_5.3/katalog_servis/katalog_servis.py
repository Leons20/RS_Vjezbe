import sqlite3, sys
from contextlib import closing
from pathlib import Path

from aiohttp import web

if __package__:
    from . import business
else:
    # Zajednički modul je u mapi examples/5.3, jednu razinu iznad servisa.
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    import business

from razmjena_poruka import procitaj_kursor

BAZA = Path(__file__).with_name("katalog.db")
KLJUC_BAZE = web.AppKey("baza", sqlite3.Connection)


async def dohvati_katalog(request):
    return web.json_response(business.dohvati_katalog(request.app[KLJUC_BAZE]))


async def dohvati_proizvod(request):
    proizvod = business.dohvati_proizvod(request.app[KLJUC_BAZE], int(request.match_info["id"]))
    if proizvod is None:
        raise web.HTTPNotFound(text="Proizvod ne postoji.")
    return web.json_response(proizvod)


async def dodaj_proizvod(request):
    try:
        podaci = await request.json()
        naziv = podaci["naziv"]
        cijena = podaci["cijena_eur"]
    except (ValueError, KeyError, TypeError) as greska:
        raise web.HTTPBadRequest(text="Pošaljite naziv i cijena_eur.") from greska

    try:
        proizvod = business.dodaj_proizvod(request.app[KLJUC_BAZE], naziv, cijena)
    except UnicodeError as greska:
        raise web.HTTPBadRequest(text="Naziv proizvoda mora biti valjan tekst.") from greska
    except ValueError as greska:
        raise web.HTTPBadRequest(text=str(greska)) from greska

    lokacija = f"/proizvodi/{proizvod['id']}"
    return web.json_response(proizvod, status=201, headers={"Location": lokacija})


async def promijeni_cijenu(request):
    proizvod_id = int(request.match_info["id"])
    try:
        podaci = await request.json()
        proizvod = business.promijeni_cijenu(request.app[KLJUC_BAZE], proizvod_id, podaci["cijena_eur"])
    except (ValueError, KeyError, TypeError) as greska:
        raise web.HTTPBadRequest(text="Pošaljite cijena_eur kao pozitivan cijeli broj.") from greska
    if proizvod is None:
        raise web.HTTPNotFound(text="Proizvod ne postoji.")
    return web.json_response(proizvod)


async def dogadaji_cijena(request):
    return web.json_response(business.dogadaji_cijena(request.app[KLJUC_BAZE], procitaj_kursor(request)))


def napravi_app(baza):
    baza.row_factory = sqlite3.Row
    skripta = Path(__file__).with_name("izradi_katalog_bazu.sql")
    baza.executescript(skripta.read_text(encoding="utf-8"))

    app = web.Application()
    app[KLJUC_BAZE] = baza
    app.router.add_get("/proizvodi", dohvati_katalog)
    app.router.add_post("/proizvodi", dodaj_proizvod)
    app.router.add_get(r"/proizvodi/{id:[0-9]{1,18}}", dohvati_proizvod)
    app.router.add_patch(r"/proizvodi/{id:[0-9]{1,18}}/cijena", promijeni_cijenu)
    app.router.add_get("/dogadaji/cijene", dogadaji_cijena)
    return app


if __name__ == "__main__":
    with closing(sqlite3.connect(BAZA)) as baza:
        web.run_app(napravi_app(baza), host="127.0.0.1", port=8280)

# Kako pokrenuti?
# Iz mape examples/5.3, nakon pripreme ovisnosti prema odjeljku 5.4.3:
# python3 katalog_servis/katalog_servis.py
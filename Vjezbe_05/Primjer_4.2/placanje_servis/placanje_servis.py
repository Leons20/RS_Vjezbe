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

BAZA = Path(__file__).with_name("placanja.db")
NALOZI_ZA_PLACANJE = "http://127.0.0.1:8181/naredbe/placanja"
KLJUC_BAZE = web.AppKey("baza", sqlite3.Connection)


async def pozadinski_rad(app):
    baza = app[KLJUC_BAZE]
    async with razmjena_poruka(
        baza,
        (NALOZI_ZA_PLACANJE, business.zadnji_nalog, business.obradi_naloge),
    ):
        yield


async def dohvati_placanje(request):
    placanje = business.procitaj_placanje(request.app[KLJUC_BAZE], int(request.match_info["id"]))
    if placanje is None:
        raise web.HTTPNotFound(text="Plaćanje ne postoji.")
    return web.json_response(placanje)


async def dogadaji_placanja(request):
    return web.json_response(business.dogadaji_placanja(request.app[KLJUC_BAZE], procitaj_kursor(request)))


def napravi_app(baza):
    baza.row_factory = sqlite3.Row
    skripta = Path(__file__).with_name("izradi_placanja_bazu.sql")
    baza.executescript(skripta.read_text(encoding="utf-8"))

    app = web.Application()
    app[KLJUC_BAZE] = baza
    app.cleanup_ctx.append(pozadinski_rad)
    app.router.add_get(r"/placanja/{id:[0-9]{1,18}}", dohvati_placanje)
    app.router.add_get("/dogadaji/placanja", dogadaji_placanja)
    return app


if __name__ == "__main__":
    with closing(sqlite3.connect(BAZA)) as baza:
        web.run_app(napravi_app(baza), host="127.0.0.1", port=8182)
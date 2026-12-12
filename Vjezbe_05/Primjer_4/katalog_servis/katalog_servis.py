import sqlite3
from contextlib import closing
from pathlib import Path

from aiohttp import web

# Podrži pokretanje datoteke i pokretanje modula s python -m.
if __package__:
    from . import business
else:
    import business

BAZA = Path(__file__).with_name("katalog.db")
KLJUC_BAZE = web.AppKey("baza", sqlite3.Connection)


async def dohvati_katalog(request):
    return web.json_response(business.dohvati_katalog(request.app[KLJUC_BAZE]))


async def dohvati_proizvod(request):
    proizvod = business.dohvati_proizvod(request.app[KLJUC_BAZE], int(request.match_info["id"]))
    if proizvod is None:
        raise web.HTTPNotFound(text="Proizvod ne postoji.")
    return web.json_response(proizvod)


def napravi_app(baza):
    baza.row_factory = sqlite3.Row
    skripta = Path(__file__).with_name("izradi_katalog_bazu.sql")
    baza.executescript(skripta.read_text(encoding="utf-8"))

    app = web.Application()
    app[KLJUC_BAZE] = baza
    app.router.add_get("/proizvodi", dohvati_katalog)
    app.router.add_get(r"/proizvodi/{id:[0-9]{1,18}}", dohvati_proizvod)
    return app


if __name__ == "__main__":
    with closing(sqlite3.connect(BAZA)) as baza:
        web.run_app(napravi_app(baza), host="127.0.0.1", port=8080)
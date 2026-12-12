import argparse
import sqlite3
from contextlib import closing
from pathlib import Path

from aiohttp import web

# Podrži pokretanje datoteke i pokretanje modula s python -m.
if __package__:
    from . import business
else:
    import business

BAZA = Path(__file__).with_name("placanja.db")
KLJUC_BAZE = web.AppKey("baza", sqlite3.Connection)
KLJUC_POCETNOG_STATUSA = web.AppKey("pocetni_status", str)


async def kreiraj_placanje(request):
    try:
        podaci = await request.json()
        narudzba_id = podaci["narudzba_id"]
        iznos = podaci["iznos_eur"]
    except (ValueError, KeyError, TypeError):
        raise web.HTTPBadRequest(text="Pošaljite narudzba_id i iznos_eur.")

    if any(type(broj) is not int or not 1 <= broj < 2**63 for broj in (narudzba_id, iznos)):
        raise web.HTTPBadRequest(text="Broj narudžbe i iznos moraju biti pozitivni cijeli brojevi.")

    try:
        placanje, stvoreno = business.spremi_placanje(
            request.app[KLJUC_BAZE], narudzba_id, iznos, request.app[KLJUC_POCETNOG_STATUSA],
        )
    except ValueError as greska:
        raise web.HTTPConflict(text=str(greska))

    return web.json_response(placanje, status=201 if stvoreno else 200)


async def dohvati_placanje(request):
    placanje = business.procitaj_placanje(request.app[KLJUC_BAZE], int(request.match_info["id"]))
    if placanje is None:
        raise web.HTTPNotFound(text="Plaćanje ne postoji.")
    return web.json_response(placanje)


async def potvrdi_placanje(request):
    placanje = business.potvrdi_u_bazi(request.app[KLJUC_BAZE], int(request.match_info["id"]))
    if placanje is None:
        raise web.HTTPNotFound(text="Plaćanje ne postoji.")
    return web.json_response(placanje)


def napravi_app(baza, *, pocetni_status="placeno", potvrda=potvrdi_placanje, izgubi_prvi_odgovor=False):
    baza.row_factory = sqlite3.Row
    skripta = Path(__file__).with_name("izradi_placanja_bazu.sql")
    baza.executescript(skripta.read_text(encoding="utf-8"))

    app = web.Application()
    app[KLJUC_BAZE] = baza
    app[KLJUC_POCETNOG_STATUSA] = pocetni_status

    async def kreiraj_placanje_s_prekidom(request):
        nonlocal izgubi_prvi_odgovor
        odgovor = await kreiraj_placanje(request)
        if izgubi_prvi_odgovor and odgovor.status == 201:
            # Upis je potvrđen, a aiohttp još nije poslao odgovor.
            izgubi_prvi_odgovor = False
            veza = request.transport
            if veza is not None:
                veza.abort()
        return odgovor

    obradi_uplatu = kreiraj_placanje_s_prekidom if izgubi_prvi_odgovor else kreiraj_placanje
    app.router.add_post("/placanja", obradi_uplatu)
    app.router.add_get(r"/placanja/{id:[0-9]{1,18}}", dohvati_placanje)
    app.router.add_post(r"/placanja/{id:[0-9]{1,18}}/potvrdi", potvrda)
    return app


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="FIPU Webshop – Plaćanje")
    parser.add_argument(
        "--izgubi-prvi-odgovor", action="store_true",
        help="Prekini HTTP vezu nakon spremanja prve nove uplate.",
    )
    args = parser.parse_args()
    with closing(sqlite3.connect(BAZA)) as baza:
        app = napravi_app(
            baza,
            izgubi_prvi_odgovor=args.izgubi_prvi_odgovor,
        )
        web.run_app(app, host="127.0.0.1", port=8082)
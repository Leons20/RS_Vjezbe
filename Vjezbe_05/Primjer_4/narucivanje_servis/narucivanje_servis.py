import sqlite3
from contextlib import closing
from pathlib import Path

from aiohttp import ClientError, ClientSession, ClientTimeout, web

# Podrži pokretanje datoteke i pokretanje modula s python -m.
if __package__:
    from . import business
else:
    import business

BAZA = Path(__file__).with_name("narudzbe.db")
KATALOG_URL = "http://127.0.0.1:8080"
PLACANJE_URL = "http://127.0.0.1:8082"
KLJUC_BAZE = web.AppKey("baza", sqlite3.Connection)
KLJUC_SESIJE = web.AppKey("sesija", ClientSession)


async def http_sesija(app):
    async with ClientSession(timeout=ClientTimeout(total=3)) as sesija:
        app[KLJUC_SESIJE] = sesija
        yield


async def kreiraj_narudzbu(request):
    narudzba_id, ukupno = await pripremi_narudzbu(request)
    sesija = request.app[KLJUC_SESIJE]
    try:
        async with sesija.post(
            f"{PLACANJE_URL}/placanja",
            json={"narudzba_id": narudzba_id, "iznos_eur": ukupno},
        ) as odgovor:
            odgovor.raise_for_status()
            placanje_id = (await odgovor.json())["placanje_id"]
    except (ClientError, TimeoutError):
        placanje_id = None

    return odgovor_na_narudzbu(request, narudzba_id, ukupno, placanje_id)


async def pripremi_narudzbu(request):
    try:
        podaci = await request.json()
        proizvod_id = podaci["proizvod_id"]
        kolicina = podaci["kolicina"]
    except (ValueError, KeyError, TypeError):
        raise web.HTTPBadRequest(text="Pošaljite proizvod_id i kolicina.")

    try:
        business.provjeri_stavku(proizvod_id, kolicina)
    except ValueError as greska:
        raise web.HTTPBadRequest(text=str(greska))

    sesija = request.app[KLJUC_SESIJE]
    try:
        async with sesija.get(f"{KATALOG_URL}/proizvodi/{proizvod_id}") as odgovor:
            if odgovor.status == 404:
                raise web.HTTPNotFound(text="Proizvod ne postoji.")
            odgovor.raise_for_status()
            proizvod = await odgovor.json()
    except (ClientError, TimeoutError):
        raise web.HTTPServiceUnavailable(text="Katalog trenutačno nije dostupan.")

    try:
        return business.spremi_narudzbu(
            request.app[KLJUC_BAZE], proizvod_id, kolicina, proizvod["cijena_eur"],
        )
    except ValueError as greska:
        raise web.HTTPBadRequest(text=str(greska))


def odgovor_na_narudzbu(request, narudzba_id, ukupno, placanje_id):
    if placanje_id is not None:
        business.povezi_placanje(request.app[KLJUC_BAZE], narudzba_id, placanje_id)

    return web.json_response(
        {"narudzba_id": narudzba_id, "ukupno_eur": ukupno, "placanje_id": placanje_id},
        status=202 if placanje_id is None else 201,
        headers={"Location": f"/narudzbe/{narudzba_id}"},
    )


async def dohvati_narudzbu(request):
    narudzba = business.dohvati_narudzbu(request.app[KLJUC_BAZE], int(request.match_info["id"]))
    if narudzba is None:
        raise web.HTTPNotFound(text="Narudžba ne postoji.")
    return web.json_response(narudzba)


def napravi_app(baza, *, obradi_narudzbu=kreiraj_narudzbu):
    baza.row_factory = sqlite3.Row
    skripta = Path(__file__).with_name("izradi_narudzbe_bazu.sql")
    baza.executescript(skripta.read_text(encoding="utf-8"))

    app = web.Application()
    app[KLJUC_BAZE] = baza
    app.cleanup_ctx.append(http_sesija)
    app.router.add_post("/narudzbe", obradi_narudzbu)
    app.router.add_get(r"/narudzbe/{id:[0-9]{1,18}}", dohvati_narudzbu)
    return app


if __name__ == "__main__":
    with closing(sqlite3.connect(BAZA)) as baza:
        web.run_app(napravi_app(baza), host="127.0.0.1", port=8081)
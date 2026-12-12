import asyncio, sqlite3, sys, grpc
from contextlib import closing, suppress
from pathlib import Path
from aiohttp import WSCloseCode, web

if __package__:
    from . import business
else:
    # Zajednički modul je u mapi examples/5.3, jednu razinu iznad servisa.
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    import business

from protokoli import placanje_pb2, placanje_pb2_grpc
from razmjena_poruka import procitaj_kursor

BAZA = Path(__file__).with_name("placanja.db")
KLJUC_WEBSOCKET_VEZA = web.AppKey("websocket_veze", dict)
KLJUC_BAZE = web.AppKey("baza", sqlite3.Connection)
STATUSI_POSILJKE = (
    "Pošiljka je preuzeta",
    "Pošiljka je stigla u dostavni centar",
    "Pošiljka je na putu prema tebi",
    "Pošiljka je dostavljena",
)


async def grpc_posluzitelj(app):
    class Placanje(placanje_pb2_grpc.PlacanjeServicer):
        async def KreirajPlacanje(self, request, context):
            if request.narudzba_id <= 0 or request.iznos_eur <= 0:
                await context.abort(grpc.StatusCode.INVALID_ARGUMENT, "Očekuju se pozitivni brojevi.")

            try:
                placanje = business.kreiraj_placanje(
                    app[KLJUC_BAZE], request.narudzba_id, request.iznos_eur,
                )
            except ValueError as greska:
                await context.abort(grpc.StatusCode.ALREADY_EXISTS, str(greska))

            return placanje_pb2.PotvrdaPlacanja(
                placanje_id=placanje["placanje_id"], iznos_eur=placanje["iznos_eur"], status=placanje["status"],
            )

    server = grpc.aio.server()
    placanje_pb2_grpc.add_PlacanjeServicer_to_server(Placanje(), server)
    server.add_insecure_port("127.0.0.1:50051")
    await server.start()
    try:
        yield
    finally:
        await server.stop(0)


async def potvrdi_placanje(request):
    placanje_id = int(request.match_info["id"])
    baza = request.app[KLJUC_BAZE]
    placanje = business.potvrdi_u_bazi(baza, placanje_id)

    if placanje is None:
        raise web.HTTPNotFound(text="Plaćanje ne postoji.")

    for ishod_spreman in request.app[KLJUC_WEBSOCKET_VEZA].get(placanje_id, {}).values():
        ishod_spreman.set()

    return web.json_response(placanje)


async def salji_statuse(ws, baza, placanje_id, ishod_spreman):
    placanje = business.procitaj_placanje(baza, placanje_id)
    await ws.send_json(placanje)
    if placanje["status"] == "na_cekanju":
        await ishod_spreman.wait()
        placanje = business.procitaj_placanje(baza, placanje_id)
        await ws.send_json(placanje)

    if placanje["status"] == "placeno":
        # Svaka pretplata reproducira istu simulaciju dostave.
        for korak, poruka in enumerate(STATUSI_POSILJKE, start=1):
            await asyncio.sleep(5)
            await ws.send_json({
                "placanje_id": placanje_id,
                "posiljka": {"korak": korak, "poruka": poruka},
            })


async def prati_placanje(request):
    placanje_id = int(request.match_info["id"])
    baza = request.app[KLJUC_BAZE]
    if business.procitaj_placanje(baza, placanje_id) is None:
        raise web.HTTPNotFound(text="Plaćanje ne postoji.")

    ws = web.WebSocketResponse(heartbeat=30)
    await ws.prepare(request)
    aktivne = request.app[KLJUC_WEBSOCKET_VEZA]
    veze = aktivne.setdefault(placanje_id, {})
    ishod_spreman = asyncio.Event()
    veze[ws] = ishod_spreman
    slanje_zavrseno = False

    async def posalji_i_zatvori():
        nonlocal slanje_zavrseno
        with suppress(ConnectionError):
            await salji_statuse(ws, baza, placanje_id, ishod_spreman)
            slanje_zavrseno = True
            await ws.close(code=WSCloseCode.OK)

    slanje = asyncio.create_task(posalji_i_zatvori())
    try:
        async for _ in ws:
            pass
    finally:
        del veze[ws]
        if not veze:
            del aktivne[placanje_id]
        # Prekidamo nedovršeno slanje, ali puštamo započeto zatvaranje da se dovrši.
        if not slanje_zavrseno:
            slanje.cancel()
        with suppress(asyncio.CancelledError):
            await slanje
    return ws


async def zatvori_websockete(app):
    for veze in tuple(app[KLJUC_WEBSOCKET_VEZA].values()):
        for ws in tuple(veze):
            await ws.close(code=WSCloseCode.GOING_AWAY)


async def zdravlje(request):
    return web.Response(text="OK")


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
    app[KLJUC_WEBSOCKET_VEZA] = {}
    app.cleanup_ctx.append(grpc_posluzitelj)
    app.router.add_get("/placanja/zdravlje", zdravlje)
    app.on_shutdown.append(zatvori_websockete)
    app.router.add_get(r"/ws/placanja/{id:[0-9]{1,18}}", prati_placanje)
    app.router.add_post(r"/placanja/{id:[0-9]{1,18}}/potvrdi", potvrdi_placanje)
    app.router.add_get(r"/placanja/{id:[0-9]{1,18}}", dohvati_placanje)
    app.router.add_get("/dogadaji/placanja", dogadaji_placanja)
    return app


if __name__ == "__main__":
    with closing(sqlite3.connect(BAZA)) as baza:
        web.run_app(napravi_app(baza), host="127.0.0.1", port=8282)

# Kako pokrenuti?
# Iz mape examples/5.3, nakon pripreme ovisnosti prema odjeljku 5.4.3:
# python3 placanje_servis/placanje_servis.py
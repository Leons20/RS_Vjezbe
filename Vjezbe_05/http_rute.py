from itertools import count
from aiohttp import web

korisnici = {"1": {"ime": "Ivo", "grad": "Pula"}}
novi_id = count(2)


async def pozdrav(request):
    return web.Response(text="Pozdrav Raspodijeljeni sustavi!")


async def ponovi(request):
    return web.json_response(await request.json())


async def popis(request):
    return web.json_response(korisnici)


async def dodaj(request):
    podaci = await request.json()
    id_ = str(next(novi_id))
    korisnici[id_] = podaci
    return web.json_response({id_: podaci}, status=201)


async def promijeni(request):
    id_ = request.match_info["id"]
    if id_ not in korisnici:
        raise web.HTTPNotFound()
    if request.method == "DELETE":
        del korisnici[id_]
        return web.Response(status=204)

    podaci = await request.json()
    if request.method == "PUT":
        korisnici[id_] = podaci
    else:  # PATCH mijenja samo poslana polja
        korisnici[id_].update(podaci)
    return web.json_response(korisnici[id_])


app = web.Application()
app.add_routes(
    [
        web.get("/", pozdrav),
        web.post("/", ponovi),
        web.get("/korisnici", popis),
        web.post("/korisnici", dodaj),
        web.put("/korisnici/{id}", promijeni),
        web.patch("/korisnici/{id}", promijeni),
        web.delete("/korisnici/{id}", promijeni),
    ]
)
web.run_app(app, host="localhost", port=8080)

# Kako pokrenuti?

# Terminal 1
# cd RS5/examples/2.3.1
# python3 http_rute.py

# Terminal 2 (Klijent curl)
# curl -X GET http://localhost:8080/
# curl -X POST http://localhost:8080/ -H "Content-Type: application/json" -d '{"ime": "Ana", "grad": "Zagreb"}'
# curl -X GET http://localhost:8080/korisnici
# curl -X POST http://localhost:8080/korisnici -H "Content-Type: application/json" -d '{"ime": "Ana", "grad": "Zagreb"}'
# curl -X PUT http://localhost:8080/korisnici/1 -H "Content-Type: application/json" -d '{"ime": "Ivo", "grad": "Rijeka"}'
# curl -X PATCH http://localhost:8080/korisnici/1 -H "Content-Type: application/json" -d '{"grad": "Split"}'
# curl -X DELETE http://localhost:8080/korisnici/1
from aiohttp import web

studenti = [
    {
        "id": 1,
        "ime": "Ivo",
        "ocjene": {"Raspodijeljeni sustavi": [4, 5], "Baze podataka": [3, 4, 4]},
    },
    {
        "id": 2,
        "ime": "Ana",
        "ocjene": {"Raspodijeljeni sustavi": [5, 5, 4], "Baze podataka": []},
    },
]


async def get_users(request):
    print("Stigao zahtjev na servis korisnik!")
    print("Vraćam popis korisnika...")
    print(request)
    return web.json_response(studenti)


app = web.Application()
app.router.add_get("/korisnici", get_users)  # dodaje HTTP endpoint
web.run_app(app, host="localhost", port=8081)

# Kako pokrenuti?

# Terminal 1
# cd "RS5 - Mikroservisna arhitektura/examples/3.3/primjer-1"
# python3 servis_korisnik.py

# Terminal 2 (Klijent curl)
# curl -X GET http://localhost:8081/korisnici
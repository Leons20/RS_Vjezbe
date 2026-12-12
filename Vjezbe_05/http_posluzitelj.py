from aiohttp import web

app = web.Application()


async def hello(request):
    return web.Response(text="Pozdrav iz mikroservisa!")


app.router.add_get("/", hello)
web.run_app(app, host="localhost", port=8080)

# Kako pokrenuti?

# Terminal 1
# cd RS5/examples/2.2
# python3 http_posluzitelj.py

# Terminal 2
# cd RS5/examples/2.1
# python3 http_klijent.py
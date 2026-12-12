from aiohttp import web


async def dohvati_status(request):
    print("Dohvaćam status...")
    return web.json_response({"status": "aktivan"}) # uvijek aktivan!


app = web.Application()
app.router.add_get("/status", dohvati_status)

if __name__ == "__main__":
    web.run_app(app, host="localhost", port=8081)
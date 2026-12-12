from aiohttp import web

async def websocket_handler(request):
    ws = web.WebSocketResponse()
    await ws.prepare(request)

    async for msg in ws:
        if msg.type == web.WSMsgType.TEXT:
            await ws.send_str(f"Primljena poruka: {msg.data}")
        elif msg.type == web.WSMsgType.ERROR:
            print(f'Veza zatvorena s greškom {ws.exception()}')

    print('WebSocket veza zatvorena')
    return ws

app = web.Application()
app.router.add_get('/ws', websocket_handler)
web.run_app(app, host='localhost', port=8080)

# Kako pokrenuti?

# Terminal 1
# cd "RS5 - Mikroservisna arhitektura/examples/5.2.1"
# python3 websocket_posluzitelj.py

# Terminal 2 (dok poslužitelj radi)
# cd "RS5 - Mikroservisna arhitektura/examples/5.2.2"
# python3 websocket_klijent.py
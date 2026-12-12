import aiohttp
import asyncio

async def websocket_client():
    async with aiohttp.ClientSession() as session:
        async with session.ws_connect('ws://localhost:8080/ws') as ws:
            await ws.send_str("Pozdrav, imaš li kakvu poruku za mene?")
            msg = await ws.receive()

            if msg.type == aiohttp.WSMsgType.TEXT:
                print(f"Primljena poruka od poslužitelja: {msg.data}")
            elif msg.type == aiohttp.WSMsgType.ERROR:
                print(f'Veza zatvorena s greškom {ws.exception()}')

asyncio.run(websocket_client())

# Kako pokrenuti?

# Terminal 1
# cd "RS5 - Mikroservisna arhitektura/examples/5.2.1"
# python3 websocket_posluzitelj.py

# Terminal 2 (dok poslužitelj radi)
# cd "RS5 - Mikroservisna arhitektura/examples/5.2.2"
# python3 websocket_klijent.py
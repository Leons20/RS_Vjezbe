import asyncio
import logging
import sqlite3
from contextlib import asynccontextmanager

from aiohttp import ClientError, ClientSession, ClientTimeout, web

log = logging.getLogger(__name__)


def procitaj_kursor(request):
    nakon = request.query.get("nakon", "0")
    if len(nakon) > 19 or not nakon.isascii() or not nakon.isdecimal() or int(nakon) >= 2**63:
        raise web.HTTPBadRequest(text="Kursor mora biti nenegativan cijeli broj.")
    return int(nakon)


async def prati_kanal(sesija, baza, url, zadnji_id, obradi_poruke):
    while True:
        try:
            async with sesija.get(url, params={"nakon": zadnji_id(baza)}) as odgovor:
                odgovor.raise_for_status()
                poruke = await odgovor.json()
            if poruke:
                obradi_poruke(baza, poruke)
        except (ClientError, TimeoutError) as greska:
            log.debug("Kanal %s privremeno je nedostupan: %s", url, greska)
        except sqlite3.OperationalError:
            log.exception("Ponovit ćemo obradu poruka s kanala %s.", url)
        await asyncio.sleep(1)


@asynccontextmanager
async def razmjena_poruka(baza, *kanali):
    async with ClientSession(timeout=ClientTimeout(total=3)) as sesija:
        zadaci = [asyncio.create_task(prati_kanal(sesija, baza, *kanal)) for kanal in kanali]
        try:
            yield sesija
        finally:
            for zadatak in zadaci:
                zadatak.cancel()
            await asyncio.gather(*zadaci, return_exceptions=True)
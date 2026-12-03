import asyncio
import aiohttp

async def dohvati_cinjenicu(klijent, broj_zahtjeva):

    async with klijent.get("https://catfact.ninja/fact") as odgovor:

        odgovor.raise_for_status()

        podaci = await odgovor.json()

        fact = podaci['fact']
        length = podaci['length']

        print(f"Zahtjev {broj_zahtjeva} primljen.")

        return broj_zahtjeva, fact, length


async def main():

    async with aiohttp.ClientSession() as klijent:

        zadaci = [
            dohvati_cinjenicu(klijent, i)
            for i in range(1, 6)
        ]

        rezultati = await asyncio.gather(*zadaci)

    najdulja = max(rezultati, key=lambda x: x[2])

    print("\nNAJDULJA ČINJENICA:")
    print("Tekst:", najdulja[1])
    print("Duljina:", najdulja[2])
    print("Broj zahtjeva:", najdulja[0])


asyncio.run(main())
import asyncio
import aiohttp

SIMULACIJA = False

class HTTPStatusError(Exception):
    def __init__(self, status):
        self.status = status


async def dohvati_cinjenicu(klijent, broj_zahtjeva, pokusaj=1):

    if SIMULACIJA:
        if broj_zahtjeva == 2 and pokusaj == 1:
            await asyncio.sleep(2.5)

        elif broj_zahtjeva == 5:
            raise HTTPStatusError(503)

        else:
            await asyncio.sleep(0.1)
            return f"Simulirana činjenica za zahtjev {broj_zahtjeva}"

    else:
        async with klijent.get(
            "https://catfact.ninja/fact"
        ) as odgovor:

            if odgovor.status != 200:
                raise HTTPStatusError(odgovor.status)

            podaci = await odgovor.json()
            return podaci["fact"]


async def dohvati_s_ponavljanjem(klijent, broj_zahtjeva, semafor):

    odgode = [0.5, 1]
    broj_pokusaja = 0

    for pokusaj in range(1, 4):
        broj_pokusaja += 1

        try:
            async with semafor:
                cinjenica = await asyncio.wait_for(
                    dohvati_cinjenicu(
                        klijent, broj_zahtjeva, pokusaj
                    ),
                    timeout=2
                )

            print(
                f"Zahtjev {broj_zahtjeva}, pokušaj {pokusaj}: "
                f"USPJEH – {cinjenica}"
            )

            return cinjenica, broj_pokusaja, None

        except asyncio.TimeoutError:
            razlog = "Istek vremena"

        except HTTPStatusError as greska:
            razlog = f"HTTP status {greska.status}"

            if greska.status != 503:
                print(
                    f"Zahtjev {broj_zahtjeva}, pokušaj {pokusaj}: "
                    f"NEUSPJEH – {razlog}"
                )
                return None, broj_pokusaja, razlog

        print(
            f"Zahtjev {broj_zahtjeva}, pokušaj {pokusaj}: "
            f"{razlog}"
        )

        if pokusaj == 3:
            print(
                f"Zahtjev {broj_zahtjeva}: "
                "NEUSPJEH – potrošeni svi pokušaji."
            )
            return None, broj_pokusaja, razlog

        await asyncio.sleep(odgode[pokusaj - 1])


async def main():

    async with aiohttp.ClientSession() as klijent:

        semafor = asyncio.Semaphore(3)

        zadaci = [
            dohvati_s_ponavljanjem(klijent, i, semafor)
            for i in range(1, 9)
        ]

        rezultati = await asyncio.gather(*zadaci)

    broj_dohvacenih = sum(
        1 for cinjenica, _, _ in rezultati
        if cinjenica is not None
    )

    broj_neuspjesnih = sum(
        1 for cinjenica, _, _ in rezultati
        if cinjenica is None
    )

    ukupno_pokusaja = sum(
        pokusaji for _, pokusaji, _ in rezultati
    )

    print("\n--- ZAVRŠNA STATISTIKA ---")
    print(f"Dohvaćene činjenice: {broj_dohvacenih}")
    print(f"Neuspješni zahtjevi: {broj_neuspjesnih}")
    print(f"Ukupno pokušaja: {ukupno_pokusaja}")


asyncio.run(main())
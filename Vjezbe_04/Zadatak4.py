import asyncio
import time

aktivni_zahtjevi = 0
maksimalno_aktivnih = 0

async def obradi_zahtjev(broj_zahtjeva, semafor):

    global aktivni_zahtjevi, maksimalno_aktivnih

    async with semafor:

        aktivni_zahtjevi += 1

        maksimalno_aktivnih = max(maksimalno_aktivnih, aktivni_zahtjevi)

        print(f"Zahtjev {broj_zahtjeva}: Obrada započela. Aktivnih: {aktivni_zahtjevi}")

        await asyncio.sleep(1)

        print(f"Zahtjev {broj_zahtjeva}: Obrada završena.")

        aktivni_zahtjevi -= 1


async def main(ogranicenje):

    global aktivni_zahtjevi, maksimalno_aktivnih

    aktivni_zahtjevi = 0
    maksimalno_aktivnih = 0

    semafor = asyncio.Semaphore(ogranicenje)

    # asyncio.Semaphore() kontrolira koliko se zahtjeva istovremeno obrađuje

    pocetak = time.perf_counter()

    zadaci = [
        obradi_zahtjev(i, semafor)
        for i in range(1, 9)
    ]

    await asyncio.gather(*zadaci)

    kraj = time.perf_counter()

    print(f"\nOgraničenje: {ogranicenje}")
    print(f"Najveći broj aktivnih zahtjeva: {maksimalno_aktivnih}")
    print(f"Ukupno trajanje: {kraj - pocetak:.2f} sekundi\n")


async def pokreni():

    await main(3)

    await main(4)

    # Povećanjem ograničenja s 3 na 4 smanjujemo ukupno vrijeme obrade s približno 3 na 2 sekunde


asyncio.run(pokreni())
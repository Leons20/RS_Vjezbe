import aiohttp
import asyncio
import os
import time

from dotenv import load_dotenv

load_dotenv()

BASE_URL = "https://fipubot.unipu.hr/rs3"

INTERVAL = "jutro"

KAMERE = [
    "PU-01",
    "PU-02",
    "RO-01",
    "RO-02",
    "PO-01",
    "PO-02"
]

class CameraClient:

    def __init__(self, session):
        self.session = session
        self.token = None

    async def autentifikacija(self):

        url = f"{BASE_URL}/auth/login"

        podaci = {
            "unipu_email": os.environ["EMAIL"],
            "lozinka": os.environ["LOZINKA"]
        }

        async with self.session.post(url, json=podaci) as response:

            print("LOGIN HTTP STATUS:", response.status)

            if response.status != 200:
                greska = await response.text()
                raise RuntimeError(
                    f"Prijava nije uspjela: "
                    f"HTTP {response.status}: {greska}"
                )

            rezultat = await response.json()

        self.token = rezultat.get("access_token")

        if not self.token:
            raise RuntimeError(
                "U odgovoru servera nema access_token!"
            )

        self.session.headers.update({
            "Authorization": f"Bearer {self.token}"
        })

        print("Uspješna autentifikacija!")

    async def dohvati_ocitanje(self, kamera_id):

        url = f"{BASE_URL}/kamere/{kamera_id}/ocitanje"

        async with self.session.get(url, params={"interval": INTERVAL}) as response:

            response.raise_for_status()
            return await response.json()


async def izmjeri_sekvencijalno(client):

    print("\nSekvencijalno mjerenje...")

    pocetak = time.perf_counter()

    rezultati = []

    for kamera_id in KAMERE:
        try:
            rezultat = await client.dohvati_ocitanje(kamera_id)
            rezultati.append((kamera_id, rezultat))

        except Exception as e:
            rezultati.append((kamera_id, e))

    trajanje = time.perf_counter() - pocetak

    uspjesna = sum(
        1 for _, r in rezultati
        if not isinstance(r, Exception)
    )

    for kamera_id, rezultat in rezultati:
        print(f"{kamera_id}: {rezultat}")

    return trajanje, uspjesna


async def izmjeri_konkurentno(client, ogranicenje):

    semaphore = asyncio.Semaphore(ogranicenje)

    async def zahtjev(kamera_id):

        async with semaphore:
            try:
                return await client.dohvati_ocitanje(kamera_id)
            except Exception as e:
                return e

    print(
        f"\nKonkurentno mjerenje "
        f"(najviše {ogranicenje} zahtjeva)..."
    )

    pocetak = time.perf_counter()

    rezultati = await asyncio.gather(
        *[zahtjev(kamera_id) for kamera_id in KAMERE]
    )

    trajanje = time.perf_counter() - pocetak

    uspjesna = 0

    for kamera_id, rezultat in zip(KAMERE, rezultati):

        if isinstance(rezultat, Exception):
            print(f"{kamera_id}: GREŠKA - {rezultat}")
        else:
            uspjesna += 1
            print(f"{kamera_id}: {rezultat}")

    return trajanje, uspjesna


async def main():

    timeout = aiohttp.ClientTimeout(total=30)

    async with aiohttp.ClientSession(timeout=timeout) as session:

        client = CameraClient(session)

        await client.autentifikacija()

        t1, n1 = await izmjeri_sekvencijalno(client)

        t2, n2 = await izmjeri_konkurentno(client, 2)

        t3, n3 = await izmjeri_konkurentno(client, 6)

        print("\n" + "=" * 75)
        print("REZULTATI MJERENJA")
        print(f"Interval: {INTERVAL}")
        print("=" * 75)

        print(
            f"{'Način dohvata':<45}"
            f"{'Vrijeme (s)':>14}"
            f"{'Uspješna':>14}"
        )

        print("-" * 75)

        rezultati = [
            ("Sekvencijalno", t1, n1),
            ("Konkurentno, najviše 2 aktivna zahtjeva", t2, n2),
            ("Konkurentno, najviše 6 aktivnih zahtjeva", t3, n3)
        ]

        for naziv, trajanje, broj in rezultati:
            print(
                f"{naziv:<45}"
                f"{trajanje:>14.4f}"
                f"{broj:>14}"
            )

        print("=" * 75)


if __name__ == "__main__":
    asyncio.run(main())
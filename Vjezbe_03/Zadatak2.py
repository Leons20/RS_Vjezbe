import aiohttp
import asyncio
import os
import time

from dotenv import load_dotenv

load_dotenv()

BASE_URL = "https://fipubot.unipu.hr/rs3"

EMAIL = os.getenv("EMAIL")
LOZINKA = os.getenv("LOZINKA")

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

    async def login(self):
        """Prijava i postavljanje Bearer tokena."""

        url = f"{BASE_URL}/auth/login"

        podaci = {
            "unipu_email": EMAIL,
            "lozinka": LOZINKA
        }

        async with self.session.post(url, json=podaci) as response:
            print("Login status:", response.status)

            if response.status != 200:
                tekst = await response.text()
                raise Exception(f"Prijava nije uspjela: {tekst}")

            rezultat = await response.json()
            token = rezultat["access_token"]

            self.session.headers.update({
                "Authorization": f"Bearer {token}"
            })

    async def dohvati_ocitanje(
        self,
        kamera_id,
        scenarij="normalno",
        pokusaj=None,
        timeout=5
    ):
        """Šalje jedan zahtjev za očitanje."""

        url = f"{BASE_URL}/kamere/{kamera_id}/ocitanje"

        params = {
            "scenarij": scenarij,
            "interval": INTERVAL
        }

        if pokusaj is not None:
            params["pokusaj"] = pokusaj

        timeout_config = aiohttp.ClientTimeout(total=timeout)

        async with self.session.get(url, params=params, timeout=timeout_config) as response:

            status = response.status
            headers = dict(response.headers)
            tekst = await response.text()

            try:
                rezultat = await response.json(
                    content_type=None
                )
            except Exception:
                rezultat = tekst

            return {
                "status": status,
                "headers": headers,
                "rezultat": rezultat
            }

    async def dohvati_s_retryjem(
        self,
        kamera_id,
        scenarij="normalno",
        timeout=5,
        max_pokusaja=3
    ):
        """
        Ponavlja zahtjev ako dobije 503 ili timeout.
        Koristi eksponencijalni backoff:
        0.5 s, zatim 1 s.
        """

        for pokusaj in range(1, max_pokusaja + 1):

            print(f"{kamera_id}: pokušaj {pokusaj}/{max_pokusaja}")

            try:
                odgovor = await self.dohvati_ocitanje(
                    kamera_id,
                    scenarij=scenarij,
                    pokusaj=pokusaj,
                    timeout=timeout
                )

                status = odgovor["status"]

                print(f"{kamera_id}: HTTP status {status}")

                if 200 <= status < 300:
                    return odgovor

                if status != 503:
                    return odgovor

            except asyncio.TimeoutError:
                print(f"{kamera_id}: timeout u pokušaju {pokusaj}")

            if pokusaj == max_pokusaja:
                print(f"{kamera_id}: iscrpljeni svi pokušaji")
                return None

            cekanje = 0.5 * (2 ** (pokusaj - 1))

            print(
                f"{kamera_id}: čekanje {cekanje} sekundi "
                f"prije sljedećeg pokušaja"
            )

            await asyncio.sleep(cekanje)

        return None

    async def dohvati_s_retryjem_429(
        self,
        kamera_id,
        scenarij="normalno",
        max_pokusaja=3
    ):
        """
        Kod odgovora 429 čita Retry-After,
        čeka navedeni broj sekundi i ponavlja
        samo taj zahtjev.
        """

        prvi_status = None
        retry_after_vrijednosti = []

        for pokusaj in range(1, max_pokusaja + 1):

            try:
                odgovor = await self.dohvati_ocitanje(
                    kamera_id,
                    scenarij=scenarij,
                    pokusaj=pokusaj,
                    timeout=10
                )

                status = odgovor["status"]

                if prvi_status is None:
                    prvi_status = status

                if status != 429:
                    return {
                        "prvi_status": prvi_status,
                        "zavrsni_status": status,
                        "retry_after": retry_after_vrijednosti,
                        "uspjeh": 200 <= status < 300
                    }

                retry_after = odgovor["headers"].get(
                    "Retry-After"
                )

                print(
                    f"{kamera_id}: HTTP 429, "
                    f"Retry-After={retry_after}"
                )

                if retry_after is None:
                    print("Nema Retry-After zaglavlja.")
                    break

                try:
                    sekunde = float(retry_after)
                except ValueError:
                    print(
                        "Retry-After nije broj sekundi:",
                        retry_after
                    )
                    break

                retry_after_vrijednosti.append(sekunde)

                if pokusaj == max_pokusaja:
                    break

                print(
                    f"{kamera_id}: čekanje {sekunde} sekundi "
                    f"prije ponovnog zahtjeva"
                )

                await asyncio.sleep(sekunde)

            except asyncio.TimeoutError:
                print(f"{kamera_id}: timeout")

                if pokusaj == max_pokusaja:
                    break

        return {
            "prvi_status": prvi_status,
            "zavrsni_status": None,
            "retry_after": retry_after_vrijednosti,
            "uspjeh": False
        }


async def test_scenarija(client):

    print("\n--- SCENARIJ NORMALNO ---")

    odgovor = await client.dohvati_ocitanje(
        "PU-02",
        scenarij="normalno"
    )

    print("PU-02 normalno:", odgovor["status"])

    print("\n--- SCENARIJ POTESKOCE ---")

    for pokusaj in [1, 2]:

        odgovor = await client.dohvati_ocitanje(
            "PU-02",
            scenarij="poteskoce",
            pokusaj=pokusaj
        )

        print(
            f"PU-02 poteskoce, pokusaj={pokusaj}: "
            f"HTTP {odgovor['status']}"
        )


async def test_pu02_retry(client):

    print("\n--- AUTOMATSKI RETRY: PU-02 ---")

    rezultat = await client.dohvati_s_retryjem(
        "PU-02",
        scenarij="poteskoce"
    )

    print("Konačni rezultat PU-02:", rezultat)


async def test_ro02_timeout(client):

    print("\n--- RO-02: TIMEOUT 1 SEKUNDA ---")

    rezultat = await client.dohvati_s_retryjem(
        "RO-02",
        scenarij="poteskoce",
        timeout=1,
        max_pokusaja=3
    )

    print("Konačni rezultat RO-02:", rezultat)


async def test_160_zahtjeva(client):

    print("\n--- 160 KONKURENTNIH ZAHTJEVA ---")

    async def jedan_zahtjev(i):

        kamera = KAMERE[i % len(KAMERE)]

        try:
            odgovor = await client.dohvati_ocitanje(
                kamera,
                scenarij="normalno"
            )

            return odgovor

        except Exception as e:
            print(f"Zahtjev {i}: greška {e}")
            return None

    pocetak = time.perf_counter()

    zadaci = [
        jedan_zahtjev(i)
        for i in range(160)
    ]

    odgovori = await asyncio.gather(*zadaci)

    trajanje = time.perf_counter() - pocetak

    statusi = [
        odgovor["status"]
        for odgovor in odgovori
        if odgovor is not None
    ]

    broj_200 = statusi.count(200)
    broj_429 = statusi.count(429)

    retry_after = [
        odgovor["headers"].get("Retry-After")
        for odgovor in odgovori
        if odgovor is not None
        and odgovor["status"] == 429
    ]

    print("\nRezultati prvog pokusa:")
    print("Ukupno zahtjeva:", len(zadaci))
    print("HTTP 200:", broj_200)
    print("HTTP 429:", broj_429)
    print("Ostali/neuspješni:", len(zadaci) - broj_200 - broj_429)
    print("Retry-After vrijednosti:", retry_after)
    print(f"Ukupno trajanje: {trajanje:.3f} s")

    return broj_200, broj_429


async def test_160_retry_429(client):

    print("\n--- 160 ZAHTJEVA S RETRY ZA HTTP 429 ---")

    async def jedan_zahtjev(i):

        kamera = KAMERE[i % len(KAMERE)]

        try:
            return await client.dohvati_s_retryjem_429(
                kamera,
                scenarij="normalno",
                max_pokusaja=3
            )

        except Exception as e:
            print(f"Zahtjev {i}: greška {e}")
            return None

    pocetak = time.perf_counter()

    zadaci = [
        jedan_zahtjev(i)
        for i in range(160)
    ]

    rezultati = await asyncio.gather(*zadaci)

    trajanje = time.perf_counter() - pocetak

    valjani = [
        rezultat
        for rezultat in rezultati
        if rezultat is not None
    ]

    prvih_429 = sum(
        rezultat["prvi_status"] == 429
        for rezultat in valjani
    )

    naknadno_uspjelo = sum(
        rezultat["prvi_status"] == 429
        and rezultat["uspjeh"]
        for rezultat in valjani
    )

    ukupno_uspjesnih = sum(
        rezultat["uspjeh"]
        for rezultat in valjani
    )

    sve_retry_after = []
    
    for rezultat in valjani:
        sve_retry_after.extend(rezultat["retry_after"])

    print("\nRezultati drugog pokusa:")
    print("Ukupno zahtjeva:", len(zadaci))
    print("Prvi pokušaj vratio 429:", prvih_429)
    print("Ukupno uspješnih nakon retry:", ukupno_uspjesnih)
    print("Odbijeni zahtjevi koji su naknadno uspjeli:", naknadno_uspjelo)

    print("Vrijednosti Retry-After:", sve_retry_after)

    if sve_retry_after:
        print("Jedinstvene Retry-After vrijednosti:",
              set(sve_retry_after))
    else:
        print("Nije zabilježena nijedna Retry-After vrijednost.")

    print(f"Ukupno trajanje: {trajanje:.3f} s")


async def main():

    connector = aiohttp.TCPConnector(limit=160)

    async with aiohttp.ClientSession(connector=connector) as session:

        client = CameraClient(session)

        await client.login()

        await test_scenarija(client)

        await test_pu02_retry(client)

        await test_ro02_timeout(client)

        await test_160_zahtjeva(client)

        await test_160_retry_429(client)


if __name__ == "__main__":
    asyncio.run(main())
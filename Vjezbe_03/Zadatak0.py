import aiohttp
import asyncio
import os

from dotenv import load_dotenv

load_dotenv()

BASE_URL = "https://fipubot.unipu.hr/rs3"

class CameraClient:

    def __init__(self, base_url):
        self.base_url = base_url
        self.access_token = None
        self.session = None

    async def __aenter__(self):
        timeout = aiohttp.ClientTimeout(total=30)
        self.session = aiohttp.ClientSession(timeout=timeout)
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.session.close()

    async def login(self):

        url = f"{self.base_url}/auth/login"

        data = {
            "unipu_email": os.environ["EMAIL"],
            "lozinka": os.environ["LOZINKA"]
        }

        async with self.session.post(url, json=data) as response:

            print("LOGIN HTTP STATUS:", response.status)

            if response.status != 200:
                greska = await response.text()
                raise RuntimeError(
                    f"Prijava nije uspjela: "
                    f"HTTP {response.status}: {greska}"
                )

            result = await response.json()

        self.access_token = result.get("access_token")

        if not self.access_token:
            raise RuntimeError(
                "U odgovoru servera nema access_token!"
            )

        print("Uspješna autentifikacija!")

        self.session.headers.update({
            "Authorization": f"Bearer {self.access_token}"
        })

    def auth_headers(self):
        if not self.access_token:
            raise RuntimeError("Korisnik nije autentificiran!")

        return {
            "Authorization": f"Bearer {self.access_token}"
        }

    async def get_kamere(self):

        url = f"{self.base_url}/kamere"

        async with self.session.get(url) as response:

            print("GET /kamere HTTP STATUS:", response.status)

            response.raise_for_status()
            return await response.json()

    async def get_ocitanje(self, kamera_id):

        url = f"{self.base_url}/kamere/{kamera_id}/ocitanje"

        async with self.session.get(url) as response:

            response.raise_for_status()
            return await response.json()


async def main():

    async with CameraClient(BASE_URL) as client:

        await client.login()

        kamere = await client.get_kamere()

        print("\nPOPIS KAMERA")
        print("-" * 45)

        for kamera in kamere:
            print(
                f"Oznaka: {kamera['kamera_id']} | "
                f"Grad: {kamera['grad']} | "
                f"Ulaz: {kamera['ulaz']}"
            )

        print("\nKONKURENTNO DOHVAĆANJE OČITANJA")

        rezultati = await asyncio.gather(
            *[client.get_ocitanje(kamera["kamera_id"]) for kamera in kamere],
            return_exceptions=True
        )

        for kamera, rezultat in zip(kamere, rezultati):

            if isinstance(rezultat, Exception):
                print(
                    f"{kamera['kamera_id']}: "
                    f"Greška: {rezultat}"
                )
            else:
                print(f"{kamera['kamera_id']}: {rezultat}")


if __name__ == "__main__":
    asyncio.run(main())
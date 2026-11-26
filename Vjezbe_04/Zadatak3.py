import asyncio

async def dohvati_brzinu(kamera_id):

    if kamera_id == 1:
        await asyncio.sleep(0.2)
        return 48

    elif kamera_id == 2:
        await asyncio.sleep(2)
        return 65

    elif kamera_id == 3:
        await asyncio.sleep(0.1)
        raise ConnectionError("Greška u povezivanju.")

    elif kamera_id == 4:
        await asyncio.sleep(0.4)
        return 52


async def obradi_ocitanje(kamera_id):

    try:
        brzina = await asyncio.wait_for(
            dohvati_brzinu(kamera_id),
            timeout=1
        )

        return kamera_id, brzina, None

    except asyncio.TimeoutError:
        return kamera_id, None, "Istek vremena."

    except ConnectionError:
        return kamera_id, None, "Greška u povezivanju."


async def main():

    zadaci = [
        obradi_ocitanje(i)
        for i in range(1, 5)
    ]

    rezultati = await asyncio.gather(*zadaci)

    uspjesne_brzine = []

    for kamera, brzina, greska in rezultati:

        if greska is None:
            print(f"Kamera {kamera}: {brzina} km/h")
            uspjesne_brzine.append(brzina)

        else:
            print(f"Kamera {kamera}: {greska}")

    if uspjesne_brzine:
        prosjek = sum(uspjesne_brzine) / len(uspjesne_brzine)
        print(f"Prosječna brzina: {prosjek} km/h")

    else:
        print("Nema uspješnih očitanja. Prosječnu brzinu nije moguće izračunati.")


asyncio.run(main())
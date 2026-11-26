import asyncio
import time

async def posalji_zahtjev(kamera_id, trajanje):
    
    print(f"Kamera {kamera_id}: Šaljem zahtjev...")

    await asyncio.sleep(trajanje)

    print(f"Kamera {kamera_id}: Odgovor primljen.")

    return kamera_id


async def main():

    print("SEKVENCIJALNO IZVRŠAVANJE")

    # Predviđeno trajanje: 3 + 1 + 2 = 6 sekundi

    pocetak = time.perf_counter()

    rezultat1 = await posalji_zahtjev(1, 3)
    rezultat2 = await posalji_zahtjev(2, 1)
    rezultat3 = await posalji_zahtjev(3, 2)

    sekvencijalni_rezultati = [rezultat1, rezultat2, rezultat3]

    kraj = time.perf_counter()

    print("Rezultati:", sekvencijalni_rezultati)
    print(f"Vrijeme izvođenja: {kraj - pocetak:.2f} sekundi\n")


    print("KONKURENTNO IZVRŠAVANJE")

    # Predviđeno trajanje: najdulje čekanje = 3 sekunde

    pocetak = time.perf_counter()

    rezultati = await asyncio.gather(
        posalji_zahtjev(1, 3),
        posalji_zahtjev(2, 1),
        posalji_zahtjev(3, 2)
    )

    # Razlika između redoslijeda izvršavanja i redoslijeda rezultata
        # Kamera 2 prva odgovara jer joj treba samo 1 sekunda
        # Kamera 3 druga odgovara jer joj trebaju 2 sekunde
        # Kamera 1 posljednja odgovara jer joj trebaju 3 sekunde
    # asyncio.gather() rezultate vraća u istom redoslijedu u kojem su korutine navedene u pozivu, bez obzira na redoslijed njihova završetka
    # Zato će rezultat biti: [1, 2, 3], pa konkurentno izvršavanje traje približno 3 sekunde umjesto 6 sekundi

    kraj = time.perf_counter()

    print("Rezultati:", rezultati)
    print(f"Vrijeme izvođenja: {kraj - pocetak:.2f} sekundi")


asyncio.run(main())
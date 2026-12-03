import asyncio

trajanja = [0.8, 0.6, 0.1]

async def dohvati_brzinu(pokusaj):

    await asyncio.sleep(trajanja[pokusaj - 1])

    return 54


async def dohvati_s_ponavljanjem():

    odgoda = 0.5

    for pokusaj in range(1, 4):
        print(f"Pokušaj {pokusaj}:")

        try:
            brzina = await asyncio.wait_for(
                dohvati_brzinu(pokusaj),
                timeout=0.3
            )

            print(f"Uspjeh! Brzina je {brzina} km/h.")
            return brzina

        except asyncio.TimeoutError:
            print("Istek vremena.")

            if pokusaj == 3:
                print("Neuspjeh! Nema više pokušaja.")
                return None

            print(f"Čekam {odgoda} sekundi prije sljedećeg pokušaja.")
            await asyncio.sleep(odgoda)

            odgoda *= 2


async def main():

    global trajanja

    print("PRVI SLUČAJ – treći pokušaj uspijeva")
    trajanja = [0.8, 0.6, 0.1]
    await dohvati_s_ponavljanjem()

    # Poslani zahtjevi: 3
    # Čekanja između pokušaja: 2

    print("\nDRUGI SLUČAJ – treći pokušaj ne uspijeva")
    trajanja = [0.8, 0.6, 0.8]
    await dohvati_s_ponavljanjem()

    # Poslani zahtjevi: 3
    # Čekanja između pokušaja: 2
    # Klijent u drugom slučaju ne čeka nakon trećeg neuspjeha jer više nema novih pokušaja


asyncio.run(main())
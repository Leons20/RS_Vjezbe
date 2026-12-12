DOHVATI_KATALOG = "SELECT id, naziv, cijena_eur FROM proizvodi ORDER BY id"

DOHVATI_PROIZVOD = "SELECT id, naziv, cijena_eur FROM proizvodi WHERE id = ?"

DODAJ_PROIZVOD = "INSERT INTO proizvodi (naziv, cijena_eur) VALUES (?, ?)"

PROMIJENI_CIJENU = "UPDATE proizvodi SET cijena_eur = ? WHERE id = ?"

DOGADAJI_CIJENA = """
SELECT id, proizvod_id, naziv, cijena_eur
FROM dogadaji_cijena
WHERE id > ?
ORDER BY id
LIMIT 100
"""
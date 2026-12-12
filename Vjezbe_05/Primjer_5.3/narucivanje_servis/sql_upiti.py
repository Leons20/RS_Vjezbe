DODAJ_NARUDZBU = """
INSERT INTO narudzbe (proizvod_id, kolicina, jedinicna_cijena_eur, ukupno_eur)
VALUES (?, ?, ?, ?)
"""

DODAJ_NALOG_ZA_PLACANJE = "INSERT INTO nalozi_za_placanje (narudzba_id, iznos_eur) VALUES (?, ?)"

NALOZI_ZA_PLACANJE = """
SELECT narudzba_id, iznos_eur FROM nalozi_za_placanje
ORDER BY narudzba_id
LIMIT 100
"""

POVEZI_PLACANJE = "UPDATE narudzbe SET placanje_id = ? WHERE narudzba_id = ?"
UKLONI_NALOG = "DELETE FROM nalozi_za_placanje WHERE narudzba_id = ?"

ZAKLJUCI_NARUDZBU = """
UPDATE narudzbe SET ishod_id = ?, placanje_id = ?, status = ?
WHERE narudzba_id = ? AND status = 'PENDING'
"""

DOHVATI_NARUDZBU = "SELECT * FROM narudzbe WHERE narudzba_id = ?"

KATALOG_IZ_REPLIKE = "SELECT proizvod_id AS id, naziv, cijena_eur FROM cqrs_replica_cijena ORDER BY proizvod_id"

PRIMIJENI_CIJENU = """
INSERT INTO cqrs_replica_cijena (proizvod_id, naziv, cijena_eur, dogadaj_id)
VALUES (:proizvod_id, :naziv, :cijena_eur, :id)
ON CONFLICT (proizvod_id) DO UPDATE SET
    naziv = excluded.naziv,
    cijena_eur = excluded.cijena_eur,
    dogadaj_id = excluded.dogadaj_id
WHERE excluded.dogadaj_id > cqrs_replica_cijena.dogadaj_id
"""

ZADNJI_DOGADAJ_CIJENE = "SELECT COALESCE(MAX(dogadaj_id), 0) FROM cqrs_replica_cijena"
ZADNJI_ISHOD_PLACANJA = "SELECT COALESCE(MAX(ishod_id), 0) FROM narudzbe"
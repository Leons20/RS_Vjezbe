DODAJ_NARUDZBU = """
INSERT INTO narudzbe (proizvod_id, kolicina, jedinicna_cijena_eur, ukupno_eur)
VALUES (?, ?, ?, ?)
"""

POVEZI_PLACANJE = "UPDATE narudzbe SET placanje_id = ? WHERE narudzba_id = ?"

DOHVATI_NARUDZBU = "SELECT * FROM narudzbe WHERE narudzba_id = ?"
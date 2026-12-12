DODAJ_PLACANJE = """
INSERT INTO placanja (narudzba_id, iznos_eur, status)
VALUES (?, ?, ?)
ON CONFLICT (narudzba_id) DO NOTHING
"""

DOHVATI_PLACANJE_ZA_NARUDZBU = "SELECT placanje_id, iznos_eur, status FROM placanja WHERE narudzba_id = ?"

DOHVATI_PLACANJE = "SELECT placanje_id, iznos_eur, status FROM placanja WHERE placanje_id = ?"

POTVRDI_PLACANJE = "UPDATE placanja SET status = 'placeno' WHERE placanje_id = ?"
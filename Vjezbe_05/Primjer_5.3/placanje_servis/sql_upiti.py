DODAJ_PLACANJE = """
INSERT INTO placanja (narudzba_id, iznos_eur, status)
VALUES (?, ?, ?)
ON CONFLICT (narudzba_id) DO NOTHING
"""

DOHVATI_PLACANJE = """
SELECT placanje_id, narudzba_id, iznos_eur, status FROM placanja
WHERE placanje_id = ?
"""

PLACANJE_ZA_NARUDZBU = "SELECT * FROM placanja WHERE narudzba_id = ?"
PROMIJENI_STATUS = "UPDATE placanja SET status = ? WHERE placanje_id = ?"
ZABILJEZI_ISHOD = "INSERT INTO ishodi (placanje_id) VALUES (?)"

DOGADAJI_PLACANJA = """
SELECT ishodi.id, placanja.placanje_id, narudzba_id, status
FROM ishodi JOIN placanja USING (placanje_id)
WHERE ishodi.id > ? ORDER BY ishodi.id LIMIT 100
"""
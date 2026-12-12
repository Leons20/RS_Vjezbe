DODAJ_PLACANJE = """
INSERT INTO placanja (narudzba_id, iznos_eur, status)
VALUES (?, ?, ?)
ON CONFLICT (narudzba_id) DO NOTHING
"""

DOHVATI_PLACANJE = """
SELECT placanje_id, narudzba_id, iznos_eur, status FROM placanja
WHERE placanje_id = ?
"""

DOGADAJI_PLACANJA = """
SELECT placanje_id, narudzba_id, iznos_eur, status FROM placanja
WHERE placanje_id > ?
ORDER BY placanje_id
LIMIT 100
"""

ZADNJI_NALOG = "SELECT COALESCE(MAX(narudzba_id), 0) FROM placanja"
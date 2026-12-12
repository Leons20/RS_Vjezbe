import sqlite3
import unittest
from pathlib import Path

from narucivanje_servis import business as narucivanje
from placanje_servis import business as placanje


class IshodiPlacanjaTest(unittest.TestCase):
    def baza(self, servis, datoteka):
        baza = sqlite3.connect(":memory:")
        self.addCleanup(baza.close)
        baza.row_factory = sqlite3.Row
        putanja = Path(__file__).resolve().parents[1] / servis / datoteka
        baza.executescript(putanja.read_text(encoding="utf-8"))
        return baza

    def test_ponovljeni_nalog_i_obrnuti_redoslijed_naplate(self):
        narudzbe = self.baza("narucivanje_servis", "izradi_narudzbe_bazu.sql")
        uplate = self.baza("placanje_servis", "izradi_placanja_bazu.sql")
        proizvod = {"id": 7, "cijena_eur": 40}
        for kolicina in (2, 30):
            narucivanje.spremi_narudzbu(narudzbe, proizvod, kolicina)

        for nalog in narucivanje.nalozi_za_placanje(narudzbe):
            zapis = placanje.kreiraj_placanje(uplate, nalog["narudzba_id"], nalog["iznos_eur"])
            ponovljen = placanje.kreiraj_placanje(uplate, nalog["narudzba_id"], nalog["iznos_eur"])
            self.assertEqual(zapis, ponovljen)
            narucivanje.povezi_placanje(narudzbe, nalog["narudzba_id"], zapis["placanje_id"])

        for broj, ishod in [(2, "ODBIJENA"), (1, "POTVRDENA")]:
            placanje_id = narucivanje.dohvati_narudzbu(narudzbe, broj)["placanje_id"]
            placanje.potvrdi_u_bazi(uplate, placanje_id)
            placanje.potvrdi_u_bazi(uplate, placanje_id)
            kursor = narucivanje.zadnji_ishod_placanja(narudzbe)
            dogadaji = placanje.dogadaji_placanja(uplate, kursor)
            self.assertEqual(len(dogadaji), 1)
            narucivanje.zakljuci_narudzbe(narudzbe, dogadaji)
            self.assertEqual(narucivanje.dohvati_narudzbu(narudzbe, broj)["status"], ishod)
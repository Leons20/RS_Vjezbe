import sqlite3
from contextlib import closing
from pathlib import Path

mapa = Path(__file__).resolve().parent

def izradi_bazu(mapa_servisa, naziv, sql):
    podmapa = mapa / mapa_servisa
    putanja = podmapa / f"{naziv}.db"
    naredbe = (podmapa / sql).read_text(encoding="utf-8")
    with closing(sqlite3.connect(putanja)) as baza:
        baza.executescript(naredbe)
    print(putanja)


if __name__ == "__main__":
    izradi_bazu("katalog_servis", "katalog", "izradi_katalog_bazu.sql")
    izradi_bazu("narucivanje_servis", "narudzbe", "izradi_narudzbe_bazu.sql")
    izradi_bazu("placanje_servis", "placanja", "izradi_placanja_bazu.sql")
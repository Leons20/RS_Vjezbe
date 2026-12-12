CREATE TABLE IF NOT EXISTS narudzbe (
    narudzba_id INTEGER PRIMARY KEY,
    proizvod_id INTEGER NOT NULL,
    kolicina INTEGER NOT NULL,
    jedinicna_cijena_eur INTEGER NOT NULL,
    ukupno_eur INTEGER NOT NULL,
    placanje_id INTEGER
);
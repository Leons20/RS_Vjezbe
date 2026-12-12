PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS narudzbe (
    narudzba_id INTEGER PRIMARY KEY,
    proizvod_id INTEGER NOT NULL,
    kolicina INTEGER NOT NULL,
    jedinicna_cijena_eur INTEGER NOT NULL,
    ukupno_eur INTEGER NOT NULL,
    status TEXT NOT NULL DEFAULT 'PENDING'
        CHECK (status IN ('PENDING', 'POTVRDENA', 'ODBIJENA')),
    placanje_id INTEGER UNIQUE,
    ishod_id INTEGER UNIQUE
);

CREATE TABLE IF NOT EXISTS cqrs_replica_cijena (
    proizvod_id INTEGER PRIMARY KEY,
    naziv TEXT NOT NULL,
    cijena_eur INTEGER NOT NULL CHECK (cijena_eur > 0),
    dogadaj_id INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS nalozi_za_placanje (
    narudzba_id INTEGER PRIMARY KEY REFERENCES narudzbe (narudzba_id),
    iznos_eur INTEGER NOT NULL CHECK (iznos_eur > 0)
);
CREATE TABLE IF NOT EXISTS placanja (
    placanje_id INTEGER PRIMARY KEY,
    narudzba_id INTEGER NOT NULL UNIQUE,
    iznos_eur INTEGER NOT NULL CHECK (iznos_eur > 0),
    status TEXT NOT NULL CHECK (status IN ('na_cekanju', 'placeno', 'odbijeno'))
);

CREATE TABLE IF NOT EXISTS ishodi (
    id INTEGER PRIMARY KEY,
    placanje_id INTEGER NOT NULL UNIQUE REFERENCES placanja (placanje_id)
);
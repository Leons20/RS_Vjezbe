CREATE TABLE IF NOT EXISTS placanja (
    placanje_id INTEGER PRIMARY KEY,
    narudzba_id INTEGER NOT NULL UNIQUE,
    iznos_eur INTEGER NOT NULL CHECK (iznos_eur > 0),
    status TEXT NOT NULL CHECK (status IN ('placeno', 'odbijeno'))
);
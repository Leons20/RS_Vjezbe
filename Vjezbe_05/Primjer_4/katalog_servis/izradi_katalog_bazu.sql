CREATE TABLE IF NOT EXISTS proizvodi (
    id INTEGER PRIMARY KEY,
    naziv TEXT NOT NULL,
    cijena_eur INTEGER NOT NULL CHECK (cijena_eur > 0)
);

INSERT OR IGNORE INTO proizvodi (id, naziv, cijena_eur) VALUES
    (7, 'Tipkovnica', 40),
    (8, 'Miš', 20),
    (9, 'Monitor', 180),
    (10, 'Laptop', 750);
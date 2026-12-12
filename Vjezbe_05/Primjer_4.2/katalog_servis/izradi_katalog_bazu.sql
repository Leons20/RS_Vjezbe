CREATE TABLE IF NOT EXISTS proizvodi (
    id INTEGER PRIMARY KEY,
    naziv TEXT NOT NULL,
    cijena_eur INTEGER NOT NULL CHECK (cijena_eur > 0)
);

CREATE TABLE IF NOT EXISTS dogadaji_cijena (
    id INTEGER PRIMARY KEY,
    proizvod_id INTEGER NOT NULL,
    naziv TEXT NOT NULL,
    cijena_eur INTEGER NOT NULL
);

-- Početne cijene novih proizvoda i naknadne izmjene ulaze u isti kanal.
CREATE TRIGGER IF NOT EXISTS objavi_pocetnu_cijenu
AFTER INSERT ON proizvodi
BEGIN
    INSERT INTO dogadaji_cijena (proizvod_id, naziv, cijena_eur)
    VALUES (NEW.id, NEW.naziv, NEW.cijena_eur);
END;

CREATE TRIGGER IF NOT EXISTS objavi_promjenu_cijene
AFTER UPDATE OF cijena_eur ON proizvodi
WHEN NEW.cijena_eur <> OLD.cijena_eur
BEGIN
    INSERT INTO dogadaji_cijena (proizvod_id, naziv, cijena_eur)
    VALUES (NEW.id, NEW.naziv, NEW.cijena_eur);
END;

INSERT OR IGNORE INTO proizvodi (id, naziv, cijena_eur) VALUES
    (7, 'Tipkovnica', 40),
    (8, 'Miš', 20),
    (9, 'Monitor', 180),
    (10, 'Laptop', 750);
if __package__:
    from . import sql_upiti as sql
else:
    import sql_upiti as sql

STATUS_NARUDZBE = {"placeno": "POTVRDENA", "odbijeno": "ODBIJENA"}


def provjeri_stavku(proizvod_id, kolicina):
    if type(proizvod_id) is not int or not 1 <= proizvod_id < 10**18:
        raise ValueError("Identifikator proizvoda mora biti pozitivan cijeli broj.")
    if type(kolicina) is not int or not 1 <= kolicina <= 1000:
        raise ValueError("Količina mora biti cijeli broj od 1 do 1000.")


def spremi_narudzbu(baza, proizvod, kolicina):
    proizvod_id = proizvod["id"]
    cijena = proizvod["cijena_eur"]
    ukupno = kolicina * cijena
    if ukupno >= 2**63:
        raise ValueError("Ukupan iznos je prevelik.")

    # Nalog i narudžba moraju biti potvrđeni u istoj lokalnoj transakciji.
    with baza:
        upis = baza.execute(sql.DODAJ_NARUDZBU, (proizvod_id, kolicina, cijena, ukupno))
        baza.execute(sql.DODAJ_NALOG_ZA_PLACANJE, (upis.lastrowid, ukupno))
        return dohvati_narudzbu(baza, upis.lastrowid)


def dohvati_narudzbu(baza, narudzba_id):
    redak = baza.execute(sql.DOHVATI_NARUDZBU, (narudzba_id,)).fetchone()
    return dict(redak) if redak is not None else None


def dohvati_katalog(baza):
    return [dict(redak) for redak in baza.execute(sql.KATALOG_IZ_REPLIKE)]


def povezi_placanje(baza, narudzba_id, placanje_id):
    with baza:
        baza.execute(sql.POVEZI_PLACANJE, (placanje_id, narudzba_id))
        baza.execute(sql.UKLONI_NALOG, (narudzba_id,))


def nalozi_za_placanje(baza):
    return [dict(redak) for redak in baza.execute(sql.NALOZI_ZA_PLACANJE)]


def zadnji_dogadaj_cijene(baza):
    return baza.execute(sql.ZADNJI_DOGADAJ_CIJENE).fetchone()[0]


def zadnji_ishod_placanja(baza):
    return baza.execute(sql.ZADNJI_ISHOD_PLACANJA).fetchone()[0]


def osvjezi_repliku(baza, dogadaji):
    with baza:
        baza.executemany(sql.PRIMIJENI_CIJENU, dogadaji)


def zakljuci_narudzbe(baza, dogadaji):
    with baza:
        for dogadaj in dogadaji:
            # Odbijanjem poništavamo učinak zaprimanja, uz zadržavanje povijesti narudžbe.
            baza.execute(sql.ZAKLJUCI_NARUDZBU, (
                dogadaj["id"], dogadaj["placanje_id"], STATUS_NARUDZBE[dogadaj["status"]], dogadaj["narudzba_id"],
            ))
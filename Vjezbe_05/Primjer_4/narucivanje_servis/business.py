if __package__:
    from . import sql_upiti as sql
else:
    import sql_upiti as sql


def provjeri_stavku(proizvod_id, kolicina):
    if type(proizvod_id) is not int or not 1 <= proizvod_id < 10**18:
        raise ValueError("Identifikator proizvoda mora biti pozitivan cijeli broj.")
    if type(kolicina) is not int or not 1 <= kolicina <= 1000:
        raise ValueError("Količina mora biti cijeli broj od 1 do 1000.")


def spremi_narudzbu(baza, proizvod_id, kolicina, cijena):
    ukupno = kolicina * cijena
    if ukupno >= 2**63:
        raise ValueError("Ukupan iznos je prevelik.")

    with baza:
        upis = baza.execute(sql.DODAJ_NARUDZBU, (proizvod_id, kolicina, cijena, ukupno))
    return upis.lastrowid, ukupno


def povezi_placanje(baza, narudzba_id, placanje_id):
    with baza:
        baza.execute(sql.POVEZI_PLACANJE, (placanje_id, narudzba_id))


def dohvati_narudzbu(baza, narudzba_id):
    redak = baza.execute(sql.DOHVATI_NARUDZBU, (narudzba_id,)).fetchone()
    return dict(redak) if redak is not None else None
if __package__:
    from . import sql_upiti as sql
else:
    import sql_upiti as sql


def dohvati_katalog(baza):
    return [dict(redak) for redak in baza.execute(sql.DOHVATI_KATALOG)]


def dohvati_proizvod(baza, proizvod_id):
    redak = baza.execute(sql.DOHVATI_PROIZVOD, (proizvod_id,)).fetchone()
    return dict(redak) if redak is not None else None


def provjeri_cijenu(cijena):
    if type(cijena) is not int or not 1 <= cijena < 2**63:
        raise ValueError("Cijena mora biti pozitivan cijeli broj.")


def dodaj_proizvod(baza, naziv, cijena):
    if not isinstance(naziv, str) or not 1 <= len(naziv.strip()) <= 100:
        raise ValueError("Naziv proizvoda mora imati od 1 do 100 znakova.")
    provjeri_cijenu(cijena)
    with baza:
        # Okidač u istoj transakciji upisuje početnu cijenu u kanal događaja.
        upis = baza.execute(sql.DODAJ_PROIZVOD, (naziv.strip(), cijena))
        return dohvati_proizvod(baza, upis.lastrowid)


def promijeni_cijenu(baza, proizvod_id, nova_cijena):
    provjeri_cijenu(nova_cijena)
    with baza:
        baza.execute(sql.PROMIJENI_CIJENU, (nova_cijena, proizvod_id))
        return dohvati_proizvod(baza, proizvod_id)


def dogadaji_cijena(baza, nakon):
    return [dict(redak) for redak in baza.execute(sql.DOGADAJI_CIJENA, (nakon,))]
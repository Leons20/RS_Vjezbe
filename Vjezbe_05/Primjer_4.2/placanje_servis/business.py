if __package__:
    from . import sql_upiti as sql
else:
    import sql_upiti as sql

LIMIT_PLACANJA_EUR = 1000


def obradi_naloge(baza, nalozi):
    # shortcut: simulacija odbija iznose iznad limita; stvarnu naplatu provodi pružatelj usluge.
    with baza:
        for nalog in nalozi:
            iznos = nalog["iznos_eur"]
            status = "placeno" if iznos <= LIMIT_PLACANJA_EUR else "odbijeno"
            baza.execute(sql.DODAJ_PLACANJE, (nalog["narudzba_id"], iznos, status))


def zadnji_nalog(baza):
    return baza.execute(sql.ZADNJI_NALOG).fetchone()[0]


def procitaj_placanje(baza, placanje_id):
    placanje = baza.execute(sql.DOHVATI_PLACANJE, (placanje_id,)).fetchone()
    return dict(placanje) if placanje is not None else None


def dogadaji_placanja(baza, nakon):
    return [dict(redak) for redak in baza.execute(sql.DOGADAJI_PLACANJA, (nakon,))]
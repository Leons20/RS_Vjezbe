if __package__:
    from . import sql_upiti as sql
else:
    import sql_upiti as sql


def dohvati_katalog(baza):
    return [dict(redak) for redak in baza.execute(sql.DOHVATI_KATALOG)]


def dohvati_proizvod(baza, proizvod_id):
    redak = baza.execute(sql.DOHVATI_PROIZVOD, (proizvod_id,)).fetchone()
    return dict(redak) if redak is not None else None
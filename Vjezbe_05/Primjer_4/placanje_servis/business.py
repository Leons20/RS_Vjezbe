if __package__:
    from . import sql_upiti as sql
else:
    import sql_upiti as sql


def spremi_placanje(baza, narudzba_id, iznos, status):
    with baza:
        # shortcut: ovo je simulacija naplate, za stvarnu naplatu potreban je pružatelj usluge.
        upis = baza.execute(
            sql.DODAJ_PLACANJE,
            (narudzba_id, iznos, status),
        )
        placanje = baza.execute(
            sql.DOHVATI_PLACANJE_ZA_NARUDZBU,
            (narudzba_id,),
        ).fetchone()
        if placanje["iznos_eur"] != iznos:
            raise ValueError("Narudžba već ima plaćanje s drugim iznosom.")

    return dict(placanje), upis.rowcount == 1


def procitaj_placanje(baza, placanje_id):
    placanje = baza.execute(
        sql.DOHVATI_PLACANJE,
        (placanje_id,),
    ).fetchone()
    return dict(placanje) if placanje is not None else None


def potvrdi_u_bazi(baza, placanje_id):
    with baza:
        baza.execute(sql.POTVRDI_PLACANJE, (placanje_id,))
        return procitaj_placanje(baza, placanje_id)
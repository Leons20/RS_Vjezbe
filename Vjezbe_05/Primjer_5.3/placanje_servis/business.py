if __package__:
    from . import sql_upiti as sql
else:
    import sql_upiti as sql

LIMIT_PLACANJA_EUR = 1000


def kreiraj_placanje(baza, narudzba_id, iznos):
    with baza:
        baza.execute(sql.DODAJ_PLACANJE, (narudzba_id, iznos, "na_cekanju"))
        placanje = baza.execute(sql.PLACANJE_ZA_NARUDZBU, (narudzba_id,)).fetchone()
        if placanje["iznos_eur"] != iznos:
            raise ValueError("Narudžba već ima plaćanje s drugim iznosom.")
        return dict(placanje)


def potvrdi_u_bazi(baza, placanje_id):
    with baza:
        placanje = procitaj_placanje(baza, placanje_id)
        if placanje and placanje["status"] == "na_cekanju":
            status = "placeno" if placanje["iznos_eur"] <= LIMIT_PLACANJA_EUR else "odbijeno"
            baza.execute(sql.PROMIJENI_STATUS, (status, placanje_id))
            baza.execute(sql.ZABILJEZI_ISHOD, (placanje_id,))
            placanje["status"] = status
        return placanje


def procitaj_placanje(baza, placanje_id):
    placanje = baza.execute(sql.DOHVATI_PLACANJE, (placanje_id,)).fetchone()
    return dict(placanje) if placanje is not None else None


def dogadaji_placanja(baza, nakon):
    return [dict(redak) for redak in baza.execute(sql.DOGADAJI_PLACANJA, (nakon,))]
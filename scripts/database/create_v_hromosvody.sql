CREATE VIEW evidence."v_HROMOSVODY" AS
SELECT
    h.fid,
    h.geometry AS geom,
    h.budova,
    r.revize_id,
    r.datum AS revize_datum,
    r.delka_platnosti AS revize_delka_platnosti,
    r.datum_platnosti AS revize_datum_platnosti,
    r.typ_zarizeni AS revize_typ_zarizeni,
    r.nazev_revize AS revize_nazev,
    r.dodavatel AS revize_dodavatel,
    r.servisni_smlouva AS revize_servisni_smlouva,
    r.soubor AS revize_soubor,
    r.poznamka AS revize_poznamka
FROM evidence."HROMOSVODY" AS h
LEFT JOIN revize.v_aktualni_revize AS r
    ON r.zarizeni_id = h.fid
   AND r.typ_zarizeni = 'HROMOSVODY';

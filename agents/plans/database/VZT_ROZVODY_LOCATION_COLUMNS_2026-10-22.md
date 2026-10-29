# VZT ROZVODY: umístění

Stav 2026-10-22: změna provedena v `PGDATABASE`.

Tabulka `evidence."VZT ROZVODY"` měla před změnou čtyři řádky, `max(fid)=4`
a žádný ze sloupců `budova`, `patro`, `místnost`, `mistnost_id`.
Podle fyzického vzoru `evidence."VZT"` byly přidány volitelné neomezené
`varchar` sloupce `budova`, `patro` a `místnost`. `mistnost_id` je uložený
vypočtený `text` z `budova || místnost` s cizím klíčem na
`evidence."MÍSTNOSTI"(mistnost_id)`.

Skript `scripts/database/add_vzt_rozvody_location_columns.py` provedl
read-only preflight, transakční nácvik s rollbackem a jištěný apply. Před
apply vznikla nová plná záloha `PGDATABASE` s výsledkem `dual_verified`,
dvěma ověřenými kopiemi a velikostí 360 372 013 bajtů. Ověření po commitu
potvrdilo shodu typů, nullable režimu, vypočteného výrazu a cizího klíče
s tabulkou `VZT`. Tabulka má nadále čtyři řádky a `max(fid)=4`.

# HROMOSVODY: sekvence fid a kontrola budova

Stav 2026-10-21: změna provedena v databázi `PGDATABASE`.

## Výchozí stav

Nová tabulka `evidence."HROMOSVODY"` měla fyzický klíč `fid bigint NOT NULL`,
ale žádný default ani identitu. Obsahovala jeden řádek (`max(fid)=1`).
`budova` byla nullable neomezený `varchar` bez FK. Jediná neprázdná hodnota
měla délku 1, odpovídala klíči v `evidence."BUDOVY"` a nebyla prázdná.
Blízké evidenční tabulky rolet používají stejný typ a nullable režim `budova`
bez FK. Naproti tomu klíč v `evidence."BUDOVY"` je `varchar(10)` a některé
jinde evidované vazby na budovy mají FK. Kontrola nedává důvod měnit `budova`
v rámci této úlohy; její referenční integrita není databází vynucena.

## Provedení a důkaz

Jištěný skript `scripts/database/add_hromosvody_fid_sequence.py` ověřuje
databázi, vlastníka, fyzický PK, absenci defaultu a volný název sekvence.
Po zámku tabulky určí nový start z aktuálního maxima `fid` a v jedné
transakci vytvoří `evidence.hromosvody_fid_seq` a nastaví `nextval` default.
Vzor je `evidence.pozarni_rolety_fid_seq`: `bigint`, krok 1, min 1, cache 1,
bez cyklování a bez `OWNED BY`.

Preflight a transakční rehearsal s rollbackem prošly. Bezprostředně před
apply vznikla plná záloha PGDATABASE s výsledkem `dual_verified`, dvěma
ověřenými kopiemi a velikostí 358 516 355 bajtů. Apply i nové nezávislé
čtení potvrdily default a jeho závislost na sekvenci. Tabulka má stále jeden
řádek s `max(fid)=1`, sekvence má start/`last_value=2` a `is_called=false`;
první automaticky přidělené `fid` tedy bude 2. Po změně stále není žádná
hodnota `budova` bez protějšku v `BUDOVY`. ORM mapování nové tabulky je
uloženo v `moduly/evidence/catalog/database/models.py`. Historický katalogový
snímek v `agents/inventories/database.md` z 2026-10-20 se nepřepisuje.

## Následné vytvoření v_HROMOSVODY

Dne 2026-10-21 vznikl `evidence."v_HROMOSVODY"` podle vzoru ostatních
evidenčních pohledů. Zdrojové SQL je v
`scripts/database/create_v_hromosvody.sql`. Pohled vystavuje `fid`,
`geometry AS geom`, `budova` a deset standardních polí aktuální revize z
`revize.v_aktualni_revize`, spojených přes `zarizeni_id = fid` a
`typ_zarizeni = 'HROMOSVODY'`.

Transakční vytvoření s rollbackem prošlo před ostrým vytvořením. Nezávislé
čtení po potvrzení ověřilo 13 sloupců, jeden řádek jako v základní tabulce,
geometrii `MultiLineString` se SRID 3857, přítomnou aktuální revizi a katalogové
závislosti na obou zdrojových relacích. Historický katalogový snímek z
2026-10-20 zůstává beze změny.

## Následné rozšíření mapového pohledu

Dne 2026-10-21 byly do `revize.v_mapa_terminy_zarizeni` přidány zdroje
`evidence."v_HROMOSVODY"` a `evidence."v_POŽÁRNÍ ROLETY"` v
`scripts/postgres_revize_map_terms_view.sql`. Obě větve používají stávající
kontrakt `map_id`, geometrii, údaje o umístění a aktuální revizi. Pole, která
HROMOSVODY neobsahují, jsou `NULL`; požární rolety předávají patro, místnost
a pole `foto` stejně jako ostatní rolety.

Transakční rollback rehearsal a ostré `CREATE OR REPLACE VIEW` zachovaly OID,
sloupce a všech 239 původních mapových záznamů. Nový pohled vrací 241 řádků,
po jednom pro oba nové typy. Nezávislé čtení ověřilo mapové identifikátory,
revizní údaje, SRID 3857 a katalogové závislosti na obou nových zdrojích.

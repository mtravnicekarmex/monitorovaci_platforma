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

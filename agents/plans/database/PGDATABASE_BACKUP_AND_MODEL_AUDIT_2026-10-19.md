# Ověření týdenní zálohy a SQLAlchemy modelů

Datum kontroly: 2026-10-19. Kontrola byla pouze čtecí; produkční databáze, úloha zálohování ani modely se neměnily.

## Týdenní záloha PGDATABASE

- Úloha `MonitorovaciPlatforma_PGDatabase_Weekly` se podle událostí Windows Task Scheduler spustila v neděli 2026-10-18 v 03:30:00 Europe/Prague a skončila v 03:30:53 s výsledkem 0.
- Archiv `weekly_20261018_013004_998514.dump` je v obou samostatně nakonfigurovaných cílech `DBBACKUP1/pgdatabase` a `DBBACKUP2/pgdatabase`. Každá kopie má 351 639 131 bajtů a její SHA-256 souhlasí s manifestem. Oba manifesty jsou shodné a uvádějí `status=dual_verified`, `copies_verified=2` a `full_decode_verified=true`.
- Nezávislá kontrola přečetla seznam položek obou archivů přes `pg_restore --list`; archiv obsahuje 114 položek `TABLE DATA`. Obsah dat a úspěšnost úplné obnovy z této konkrétní zálohy se nyní znovu nezkoušely.
- Současný účet nemá právo přečíst detail registrované systémové úlohy (`schtasks` i soubor úlohy vracejí access denied). Události a záloha prokazují její běh 2026-10-18, ale nynější stav registrace, další trigger a oprávnění SYSTEM nelze z tohoto účtu přímo potvrdit. Plánovaný čas podle instalačního skriptu je neděle 03:30.
- Rozsah zálohy je jedna databáze `PGDATABASE` ve formátu PostgreSQL custom archive. Externí řádky MSSQL, globální role a soubory serveru v ní nejsou.

## Porovnání modelů s katalogy PostgreSQL a MSSQL

Audit načetl všech 79 deklarací `__tablename__` v 11 souborech, úspěšně nakonfiguroval ORM mappery, ověřil identity obou databází a porovnal modely s živými katalogy. Existuje 63 modelovaných tabulek v PostgreSQL a 10 v MSSQL. Žádný modelový sloupec nechybí v existující tabulce. Surový výstup a čtecí skript jsou pod `artifacts/mereni/` jako `sqlalchemy_model_catalog_audit_v5_20261019.json` a `audit_sqlalchemy_models_20261019.py`.

Šest deklarovaných tabulek fyzicky neexistuje:

| Modelované jméno | Výklad |
| --- | --- |
| `evidence.vodoměry`, `evidence.manometry`, `evidence.plynoměry`, `evidence.elektroměry`, `evidence.kalorimetry` | Ponechané třídy staré logiky QGIS. Živé náhrady používají jiné názvy a podle média také view; nejde o pět chybějících nových tabulek k vytvoření. |
| `monitoring.vodomery_alert_subscriptions` | Model pro dosud nenasazenou funkcionalitu; současná tabulka neexistuje. |

První položka byla po souhlasu uživatele vyřešena ve zdrojovém kódu dne
2026-10-19: stará třída `evidence.vodoměry` a oba její vztahy byly odstraněny
(DEC-185). Výše uvedený počet šesti chybějících tabulek je stav auditu před
touto změnou; ostatních pět deklarací zůstává k samostatnému posouzení.

Druhá položka byla po samostatném souhlasu uživatele vyřešena ve zdrojovém
kódu dne 2026-10-19: odstraněna byla stará třída `evidence.manometry`
(DEC-186). Po těchto dvou změnách zůstávají z původního seznamu čtyři
chybějící deklarace k posouzení.

Třetí položka byla po samostatném souhlasu uživatele vyřešena ve zdrojovém
kódu dne 2026-10-19: odstraněna byla stará třída `evidence.plynoměry`
(DEC-187). Z původního seznamu zůstávají tři chybějící deklarace k posouzení.

Čtvrtá položka byla po samostatném souhlasu uživatele vyřešena ve zdrojovém
kódu dne 2026-10-19: odstraněna byla stará třída `evidence.elektroměry`
(DEC-188). Žádná náhrada mapovým pohledem nebyla předpokládána. Z původního
seznamu zůstávají dvě chybějící deklarace k posouzení.

Pátá položka byla po samostatném souhlasu uživatele vyřešena ve zdrojovém
kódu dne 2026-10-19: odstraněna byla stará třída `evidence.kalorimetry`
(DEC-189). Z původního seznamu zůstává jediná chybějící deklarace:
`monitoring.vodomery_alert_subscriptions`.

Šestá položka byla po samostatném souhlasu uživatele vyřešena dne
2026-10-19: nenasazený model odběrů upozornění byl vyjmut z aktivních ORM
metadata, návrh zachován v
`../vodomery/VODOMERY_ALERT_SUBSCRIPTIONS_CANDIDATE.md` (DEC-190).
Opakovaný čtecí audit `sqlalchemy_model_catalog_audit_v6_20261019.json`
našel 73 deklarací a 73 existujících tabulek (63 PostgreSQL, 10 MSSQL),
bez chybějící modelované tabulky. Ostatní rozdíly v tabulce níže zůstávají.

Sedmá samostatně schválená položka: dne 2026-10-19 byl typ ORM sloupce
`monitoring.Mereni_manometry_vse.id` změněn na `BigInteger` (DEC-191),
podle existujícího `BIGSERIAL` v databázi i DDL. Pět cílených testů prošlo.
Opakovaný čtecí audit `sqlalchemy_model_catalog_audit_v7_20261019.json`
potvrdil pokles neshod typů ze šesti na pět a nadále nula chybějících tabulek.

Osmá samostatně schválená položka: dne 2026-10-19 byl typ ORM sloupce
`monitoring.Mereni_kalorimetry_vse.id` změněn na `BigInteger` (DEC-192).
Protože SQLAlchemy od tohoto klíče odvozuje typ `measurement_id` ve skórech
anomálií, byl tam výslovně ponechán `Integer` podle skutečného FK sloupce
v databázi. Databáze se neměnila. Čtyřicet osm cílených testů prošlo a
čtecí audit `sqlalchemy_model_catalog_audit_v9_20261019.json` snížil počet
neshod typů z pěti na čtyři.

Devátá samostatně schválená položka: dne 2026-10-19 byla ORM deklarace
`dbo.Mereni_vodomery_SCVK.identifikace` změněna na neomezené `String()`
podle skutečného `VARCHAR` (DEC-193). Před změnou čtecí preflight nalezl
467 859 měření, nulový počet hodnot nad 250 znaků a maximum délky sedm.
Čtyřicet pět cílených testů prošlo a audit
`sqlalchemy_model_catalog_audit_v10_20261019.json` snížil počet typových
neshod ze čtyř na tři. Databáze se neměnila.

Desátá samostatně schválená položka: dne 2026-10-19 byl pouze zdrojový ORM
sloupec MSSQL `dbo.Mereni_vodomery.seriove_cislo` změněn na `Integer` s
`nullable=True` (DEC-194). Před změnou kontrola napočítala 2 334 939 měření,
všechna s neprázdným sériovým číslem; katalog přesto dovoluje `NULL`.
PostgreSQL model a převod čísla na text při importu zůstaly zachovány.
Sedmdesát tři testů prošlo; čtecí audit
`sqlalchemy_model_catalog_audit_v12_20261019.json` snížil typové neshody ze
tří na dvě a neshody `NULL` z osmi na sedm. Databáze se neměnily.

Jedenáctá samostatně schválená položka: dne 2026-10-19 byl zdrojový ORM
sloupec MSSQL `dbo.Mereni_plynomery.seriove_cislo` změněn z `BigInteger` na
`Integer`, s korektní anotací `int | None` (DEC-195). Dvacet pět cílených
testů prošlo. Čtecí audit `sqlalchemy_model_catalog_audit_v13_20261019.json`
snížil typové neshody ze dvou na jednu. Databáze se neměnily.

Dvanáctá samostatně schválená položka: dne 2026-10-19 byl zdrojový ORM
sloupec MSSQL `dbo.Mereni_Kalorimetr.seriove_cislo` změněn na nullable
`Integer` (DEC-196). Před změnou měla databáze 970 246 řádků bez jediného
`NULL` v tomto sloupci, ačkoli jej katalog dovoluje. Čtyřicet osm cílených
testů prošlo; čtecí audit `sqlalchemy_model_catalog_audit_v14_20261019.json`
má nula typových neshod a šest neshod `NULL`. Databáze se neměnily.

Třináctá samostatně schválená položka: dne 2026-10-19 byl zdrojový ORM
sloupec MSSQL `dbo.Mereni_Kalorimetr.spotreba_energie` označen jako nullable
podle katalogu (DEC-197). Import dál filtruje prázdnou spotřebu a cíl v
PostgreSQL vyžaduje hodnotu. Čtecí kontrola zjistila 970 246 aktuálních
řádků, z nichž žádný nemá spotřebu `NULL`. Čtyřicet osm cílených testů prošlo;
čtecí audit `sqlalchemy_model_catalog_audit_v15_20261019.json` snížil počet
neshod `NULL` ze šesti na pět, při nule typových neshod a nule chybějících
modelovaných tabulek. Databáze se neměnily.

Čtrnáctá samostatně schválená položka: dne 2026-10-19 byla pouze deklarace
zdrojového ORM sloupce MSSQL `dbo.Mereni_vodomery.identifikace` změněna na
nullable podle katalogu (DEC-198). Čtecí kontrola zjistila 2 335 347 řádků,
žádné `NULL`, ale 33 344 historických prázdných identifikátorů. Nejnovější
prázdný záznam měl `recid` 169 600, zatímco zdroj i poslední import AREAL
měly `recid` 2 464 963. Uživatel výslovně ponechal stávající inkrementální
import bez zpětného přehrání. Při případném budoucím přehrání historie by bylo
nutné samostatně vyhodnotit, že referenční kontrola ověřuje identifikátory
před sanitizací. Padesát sedm cílených testů prošlo; čtecí audit
`sqlalchemy_model_catalog_audit_v16_20261019.json` snížil počet neshod `NULL`
z pěti na čtyři. Databáze se neměnily.

Patnáctá samostatně schválená položka: dne 2026-10-19 byl pouze zdrojový ORM
sloupec MSSQL `dbo.Mereni_vodomery.objem` změněn na nullable podle katalogu
(DEC-199). Čtecí agregát nenašel žádné `NULL` v 2 335 347 aktuálních
řádcích. Import i nadále vyřazuje řádky bez objemu; PostgreSQL cíl se
neměnil a zpětný import se neprováděl. Padesát sedm cílených testů prošlo;
čtecí audit `sqlalchemy_model_catalog_audit_v17_20261019.json` snížil počet
neshod `NULL` ze čtyř na tři, bez typových neshod a bez chybějících
modelovaných tabulek. Databáze se neměnily.

Šestnáctá samostatně schválená položka: dne 2026-10-19 byl pouze zdrojový ORM
sloupec MSSQL `dbo.Mereni_vodomery.platne` změněn na nullable podle katalogu
(DEC-200); dosavadní `default=True` zůstal. Čtecí agregát nenašel žádné
`NULL` v 2 335 347 aktuálních řádcích. Import AREAL tento zdrojový sloupec
nečte a nebyl změněn. Padesát sedm cílených testů prošlo; čtecí audit
`sqlalchemy_model_catalog_audit_v18_20261019.json` snížil počet neshod `NULL`
ze tří na dvě, bez typových neshod a bez chybějících modelovaných tabulek.
Databáze se neměnily.

Sedmnáctá samostatně schválená položka: dne 2026-10-19 byl pouze zdrojový ORM
sloupec MSSQL `dbo.Mereni_vodomery.date` změněn na nullable podle katalogu
(DEC-201). Čtecí agregát nenašel žádné `NULL` v 2 335 347 aktuálních
řádcích. PostgreSQL cíl dál vyžaduje datum a import řádky bez data vyřazuje.
Padesát sedm cílených testů prošlo; finální čtecí audit
`sqlalchemy_model_catalog_audit_v20_20261019.json` snížil počet neshod `NULL`
ze dvou na jednu, bez typových neshod a bez chybějících modelovaných tabulek.
Databáze se neměnily.

Osmnáctá samostatně schválená položka: dne 2026-10-19 byl pouze zdrojový ORM
sloupec MSSQL `dbo.Mereni_plynomery.identifikace` změněn na nullable podle
katalogu (DEC-202). Čtecí agregát napočítal 300 481 měření, z nichž žádné
nemá `NULL` ani prázdný identifikátor. Import nadále filtruje `NULL` na
zdroji a PostgreSQL cíl vyžaduje identifikátor. Dvacet pět cílených testů
prošlo; čtecí audit `sqlalchemy_model_catalog_audit_v21_20261019.json`
potvrdil nula neshod typů a `NULL`, nula chybějících modelovaných tabulek.
Zůstává šest nemodelovaných MSSQL sloupců, čtyři modelované FK bez omezení v
databázi, tři rozdíly PK a dva rozdíly názvů indexů. Databáze se neměnily.

Devatenáctá samostatně schválená položka: dne 2026-10-19 byl do zdrojového
ORM modelu `dbo.Zarizeni_vodomery` doplněn `fid` jako `BIGINT NOT NULL
IDENTITY(1,1)` (DEC-203). Přímý čtecí katalog potvrdil automatické přidělování,
žádný trigger a dva stávající unikátní indexy nad `fid`; 64 řádků má 64
jedinečných nenulových hodnot. Dosavadní ORM primární klíč `identifikace` a
formuláře zůstaly zachovány. Offline kompilace SQL ověřila, že `INSERT`
neposílá vlastní `fid`; prošlo 21 cílených testů. Čtecí audit
`sqlalchemy_model_catalog_audit_v23_20261019.json` snížil počet
nemodelovaných sloupců ze šesti na pět, při nule neshod typů a `NULL`.
Původní souhrn níže uváděl pro `fid` „bez serverového defaultu“, ale
nezohledňoval samostatnou vlastnost SQL Server `IDENTITY`; toto upřesnění
platí pro ověřenou tabulku vodoměrů. Databáze se neměnily.

Dvacátá samostatně schválená položka: dne 2026-10-19 byl do zdrojového ORM
modelu `dbo.Zarizeni_vodomery` doplněn sloupec `vetev` jako nullable
`VARCHAR(100)` podle katalogu (DEC-204). Čtecí agregát zjistil 64 řádků,
žádné `NULL`, osm různých hodnot a maximální délku 19 znaků. Formulář
zařízení má vlastní výslovný seznam polí a nebyl změněn. Prošlo 21 cílených
testů; čtecí audit `sqlalchemy_model_catalog_audit_v24_20261019.json` snížil
počet nemodelovaných sloupců z pěti na čtyři, při nule neshod typů a `NULL`.
Databáze se neměnily.

Dvacátá první samostatně schválená položka: dne 2026-10-19 byl do zdrojového
ORM modelu `dbo.Zarizeni_manometry` doplněn `node_id` jako nullable `BIGINT`
podle katalogu (DEC-205). Čtecí kontrola našla tři zařízení, z nichž dvě
mají `node_id = NULL`. Formulář, import a databáze se neměnily. Prošlo 15
cílených testů; čtecí audit `sqlalchemy_model_catalog_audit_v25_20261019.json`
snížil počet nemodelovaných sloupců ze čtyř na tři, při nule neshod typů
a `NULL`.

Dvacátá druhá samostatně schválená položka: dne 2026-10-19 byl do zdrojového
ORM modelu `dbo.Zarizeni_plynomery` doplněn `fid` jako `BIGINT NOT NULL
IDENTITY(1,1)` podle katalogu (DEC-206). Čtecí kontrola zjistila 30 řádků
s 30 jedinečnými nenulovými hodnotami `fid` a stávající unikátní index.
Dosavadní ORM primární klíč `identifikace` i formulář zůstaly zachovány;
offline kompilace potvrdila, že `INSERT` neposílá vlastní `fid`. Prošlo 27
cílených testů a čtecí audit `sqlalchemy_model_catalog_audit_v26_20261019.json`
snížil počet nemodelovaných sloupců ze tří na dva, při nule neshod typů
a `NULL`. Databáze se neměnily.

Dvacátá třetí samostatně schválená položka: dne 2026-10-19 byl do zdrojového
ORM modelu `dbo.Zarizeni_elektromery` doplněn `fid` jako `BIGINT NOT NULL
IDENTITY(1,1)` podle katalogu (DEC-207). Čtecí kontrola zjistila 110 řádků
se 110 jedinečnými nenulovými hodnotami `fid` a stávající unikátní index.
Dosavadní ORM primární klíč `identifikace` i formulář zůstaly zachovány;
offline kompilace potvrdila, že `INSERT` neposílá vlastní `fid`. Prošlo 18
cílených testů a čtecí audit `sqlalchemy_model_catalog_audit_v27_20261019.json`
snížil počet nemodelovaných sloupců ze dvou na jeden, při nule neshod typů
a `NULL`. Databáze se neměnily.

Dvacátá čtvrtá samostatně schválená položka: dne 2026-10-19 byl do zdrojového
ORM modelu `dbo.Zarizeni_kalorimetry` doplněn `fid` jako `BIGINT NOT NULL
IDENTITY(1,1)` podle katalogu (DEC-208). Čtecí kontrola zjistila 14 řádků
se 14 jedinečnými nenulovými hodnotami `fid` a stávající unikátní index.
Dosavadní ORM primární klíč `identifikace` i formulář zůstaly zachovány;
offline kompilace potvrdila, že `INSERT` neposílá vlastní `fid`. Prošlo 27
cílených testů a čtecí audit `sqlalchemy_model_catalog_audit_v28_20261019.json`
potvrdil nulu nemodelovaných sloupců i neshod typů a `NULL`. Zůstává devět
samostatných nálezů v indexech, FK a PK. Databáze se neměnily.

Dvacátá pátá samostatně schválená položka: název ORM indexu na
`monitoring.Mereni_manometry_vse.source_recid` nyní odpovídá existujícímu
PostgreSQL indexu `ix_mereni_manometry_vse_source_recid` (DEC-209). Katalog
potvrdil neunikátní B-tree index na jediném sloupci, bez filtru a dalších
sloupců. Prošlo 14 cílených testů. Čtecí audit
`sqlalchemy_model_catalog_audit_v29_20261019.json` snížil počet rozdílů názvů
indexů ze dvou na jeden; zůstávají také čtyři nálezy FK a tři nálezy PK.
Databáze se neměnily.

Dvacátá šestá samostatně schválená položka: název ORM indexu na
`monitoring.Mereni_kalorimetry_vse.source_recid` nyní odpovídá existujícímu
PostgreSQL indexu `ix_mereni_kalorimetry_vse_source_recid` (DEC-210). Katalog
potvrdil neunikátní B-tree index na jediném sloupci, bez filtru a dalších
sloupců. Prošlo 27 cílených testů. Čtecí audit
`sqlalchemy_model_catalog_audit_v30_20261019.json` potvrdil nulu rozdílů
názvů indexů; zbývají čtyři nálezy FK a tři nálezy PK. Databáze se neměnily.

Dvacátá sedmá samostatně schválená položka: složený primární klíč ORM modelu
`monitoring.meteo_forecast_hourly` má nyní pořadí `(forecast_run_at,
datetime_hour)` jako skutečná databáze a vytvářecí SQL v `meteo_sync.py`
(DEC-211). Dvanáct cílených testů prošlo; offline PostgreSQL DDL kompilace
potvrdila stejné pořadí. Čtecí audit
`sqlalchemy_model_catalog_audit_v31_20261019.json` snížil počet nálezů PK ze
tří na dva; zbývají také čtyři nálezy FK. Databáze se neměnily.

Dvacátá osmá samostatně schválená položka: `dbo.Mereni_vodomery.recid` je v
MSSQL `INT NOT NULL IDENTITY(1,1)` bez PK a unikátního indexu. Model nyní
odpovídá tabulce, zatímco ORM používá `recid` jako vlastní identitu objektu
(DEC-212). Čtecí agregát našel 2 336 214 řádků se stejným počtem jedinečných
nenulových `recid`. Toto ověřuje současná data, ale databáze jedinečnost do
budoucna nevynucuje. Čtecí ORM sonda a 40 cílených testů prošly. Audit
`sqlalchemy_model_catalog_audit_v32_20261019.json` proto místo rozdílu PK
uvádí samostatný nález `orm_identity_unconstrained`; zbývá ještě jeden rozdíl
PK a čtyři chybějící FK. Zavedení databázového omezení vyžaduje samostatné
provozní rozhodnutí. Databáze se neměnily.

Dvacátá devátá samostatně schválená položka: `dbo.Mereni_Kalorimetr.recid`
je v MSSQL `INT NOT NULL IDENTITY(1,1)` bez PK a unikátního indexu. Model nyní
odpovídá tabulce, ORM však `recid` nadále používá jako identitu objektu
(DEC-213). Čtecí agregát ověřil 970 582 řádků a stejný počet jedinečných
nenulových hodnot `recid`; databáze budoucí jedinečnost nevynucuje. Prošlo
28 cílených testů a čtecí ORM sonda. Audit
`sqlalchemy_model_catalog_audit_v33_20261019.json` nyní hlásí dva nálezy
`orm_identity_unconstrained` a čtyři chybějící FK, žádný rozdíl PK. Katalog
současně odhalil další samostatné nesrovnalosti: model této tabulky deklaruje
`unique=True` u `seriove_cislo` a `spotreba_energie`, přestože v MSSQL není
na tabulce žádný index. Dosavadní audit omezení MSSQL `UNIQUE` nereflektuje;
tyto deklarace je nutné prověřit samostatně. Databáze se neměnily.

Třicátá samostatně schválená položka: z ORM modelu
`dbo.Mereni_Kalorimetr.seriove_cislo` byla odstraněna deklarace `unique=True`
(DEC-214). V 970 582 nenulových řádcích se vyskytuje jen 27 různých sériových
čísel a na tabulce není žádný unikátní index. Prošlo 29 cílených testů.
Čtecí audit `sqlalchemy_model_catalog_audit_v34_20261019.json` nadále hlásí
čtyři chybějící FK a dvě nevynucené ORM identity. Protože audit neumí
reflektovat MSSQL `UNIQUE`, nález byl ověřen zvlášť v katalogu a agregátem.
Unikátnost `spotreba_energie` zůstává k samostatnému prověření. Databáze se
neměnily.

Třicátá první samostatně schválená položka: z ORM modelu
`dbo.Mereni_Kalorimetr.spotreba_energie` byla odstraněna deklarace
`unique=True` (DEC-215). Čtecí agregát v okamžiku kontroly našel 970 596
nenulových hodnot, z toho 183 955 různých; MSSQL na tabulce nemá unikátní
index. Prošlo 30 cílených testů. Čtecí audit
`sqlalchemy_model_catalog_audit_v35_20261019.json` nadále hlásí čtyři
chybějící FK a dvě nevynucené ORM identity. Omezení MSSQL `UNIQUE` audit
zatím nereflektuje; nález byl ověřen přímo v katalogu a agregátem. Databáze
se neměnily.

Třicátá druhá samostatně schválená položka: do PGDATABASE byl přidán a
validován FK `monitoring.vodomery_outlier_email_deliveries_rule_id_fkey`
z `rule_id` na `monitoring.vodomery_alert_rules(id)` s `ON DELETE SET NULL`
(DEC-216). Před změnou mělo 78 záznamů doručení platný odkaz na pravidlo a
žádný osamocený odkaz; existovalo sedm pravidel. Dvoukopiová záloha PGDATABASE
z 2026-10-18 byla ověřena už před touto změnou. Guardovaný skript
`scripts/database/add_vodomery_outlier_rule_fk.py` provedl změnu v jedné
transakci s krátkým limitem zámku. Následná kontrola katalogu potvrdila
validovaný FK a opakovaný dry-run hlásil `already_present`. Prošlo 260
cílených testů; API live/ready a dashboard odpověděly HTTP 200. Čtecí audit
`sqlalchemy_model_catalog_audit_v36_20261019.json` snížil počet chybějících
FK ze čtyř na tři; zůstávají dvě nevynucené ORM identity. Změnilo se pouze
schéma PGDATABASE, nikoli data.

Třicátá třetí samostatně schválená položka: z modelu zdrojového MSSQL
`dbo.Mereni_vodomery.identifikace` byl odstraněn neexistující FK na
`dbo.Zarizeni_vodomery.identifikace` (DEC-217). Oba ORM vztahy nadále používají
explicitní spojení přes `foreign()`; identita `recid`, import a databáze se
neměnily. Čtecí kontrola potvrdila nulový počet FK v katalogu a 168 681
měření bez odpovídajícího současného zařízení z 2 336 367 řádků; 33 344
měření má prázdný identifikátor. Přímé doplnění FK do tohoto MSSQL zdroje by
nad historickými daty neprošlo. Prošlo 41 cílených testů a čtecí audit
`sqlalchemy_model_catalog_audit_v37_20261019.json` snížil počet chybějících
modelových FK ze tří na dva. Zbývají zdrojové vztahy plynoměrů a kalorimetrů a
dvě nevynucené ORM identity, každé k samostatnému posouzení.

Třicátá čtvrtá samostatně schválená položka: z modelu zdrojového MSSQL
`dbo.Mereni_plynomery.identifikace` byl odstraněn FK, který v katalogu
neexistuje (DEC-218). Čtecí kontrola našla 300 769 měření, všechna s
neprázdným identifikátorem a odpovídajícím aktuálním zařízením. Tato shoda dat
nenahrazuje databázové vynucení vazby. Oba ORM vztahy zůstaly zachovány přes
explicitní `foreign()` spojení; import a databáze se neměnily. Prošlo 26
cílených testů. Čtecí audit `sqlalchemy_model_catalog_audit_v38_20261019.json`
snížil počet modelových FK bez databázového omezení ze dvou na jeden.
Zbývá kalorimetrie a dvě ORM identity bez databázového omezení.

Třicátá pátá samostatně schválená položka: dne 2026-10-20 byl ze zdrojového
MSSQL modelu `dbo.Mereni_Kalorimetr.identifikace` odstraněn FK, který v
katalogu neexistuje (DEC-219). Čtecí kontrola našla 971 506 měření, všechna
s neprázdným identifikátorem a odpovídajícím současným zařízením. Oba ORM
vztahy zůstaly zachovány přes explicitní `foreign()` spojení; import a
databáze se neměnily. Prošlo 31 cílených testů. Čtecí audit
`sqlalchemy_model_catalog_audit_v39_20261020.json` nyní nehlásí žádný
modelový FK bez databázového omezení. Zbývají dvě záměrně ponechané ORM
identity `recid` bez fyzického PK/UNIQUE v MSSQL, zdokumentované v DEC-212 a
DEC-213. Obecná reflexe MSSQL CHECK a samostatných UNIQUE omezení zůstává
limitem tohoto auditu.

Zjištěné rozdíly u existujících tabulek v původním auditu; sedmá položka je
vyřešena výše:

| Oblast | Zjištění | Dopad / další ověření |
| --- | --- | --- |
| PostgreSQL měření | `monitoring.Mereni_manometry_vse.id` a `monitoring.Mereni_kalorimetry_vse.id` mají v modelu `INTEGER`, v databázi `BIGINT`. | Modely upravit podle skutečného typu před migracemi či generováním DDL; běžné čtení celé hodnoty Pythonu tím samo o sobě blokováno není. |
| PostgreSQL SCVK | `dbo.Mereni_vodomery_SCVK.identifikace` má v modelu `VARCHAR(250)`, v databázi neomezené `VARCHAR`. | Rozdíl v kontraktu délky; ověřit záměr před změnou modelu. |
| PostgreSQL meteo | Složený primární klíč `monitoring.meteo_forecast_hourly` obsahuje stejné dva sloupce, ale v modelu je opačné pořadí než v databázi. | Může měnit pořadí indexu při generování DDL; existující PK je platný. |
| PostgreSQL upozornění | Model `monitoring.vodomery_outlier_email_deliveries.rule_id` deklaruje FK na `vodomery_alert_rules.id`, katalog jej nemá. | Databáze tuto referenční integritu nevynucuje; před doplněním FK prověřit historické řádky. Ostatní kontrolované FK na `evidence.vodomery_identifikace` existují. |
| MSSQL typy | `Mereni_vodomery.seriove_cislo` je v modelu `VARCHAR(250)`, v DB `INTEGER`; u `Mereni_plynomery` a `Mereni_Kalorimetr` je v modelu `BIGINT`, v DB `INTEGER`. | U prvního typu může být rozdíl relevantní pro filtraci a zápis; opravu modelů připravit podle záměru zdroje. |
| MSSQL NULL | Model označuje jako NOT NULL pět sloupců `Mereni_vodomery` (`identifikace`, `seriove_cislo`, `objem`, `platne`, `date`), `Mereni_plynomery.identifikace` a dva sloupce `Mereni_Kalorimetr` (`seriove_cislo`, `spotreba_energie`), ale DB povoluje NULL. | Databáze je volnější; aplikace nesmí předpokládat neprázdnou hodnotu jen z anotace modelu. |
| MSSQL klíče | Modely `Mereni_vodomery.recid` a `Mereni_Kalorimetr.recid` označují PK, v DB není PK. Tři modelované FK z těchto měření a `Mereni_plynomery.identifikace` na příslušné `Zarizeni_*` také v DB nejsou. | ORM používá `recid` jako identitu, ale DB nevynucuje unikátnost ani referenční integritu; před změnou DB ověřit data a vlastnictví schématu. |
| MSSQL zařízení | V modelech chybí `fid` v `Zarizeni_vodomery`, `Zarizeni_plynomery`, `Zarizeni_elektromery`, `Zarizeni_kalorimetry`, dále `vetev` ve vodoměrech a `node_id` v manometrech. `fid` je v DB NOT NULL bez serverového defaultu. | Úplné ORM inserty do těchto zařízení mohou bez doplnění `fid` selhat; čtecí dotazy nad modelovanými sloupci tím dotčeny nejsou. |
| PostgreSQL indexy | Modely měření manometrů a kalorimetrů používají jiné názvy indexu `source_recid`; v DB existuje index na stejném sloupci a se stejnou unikátností. | Názvový drift, nikoli chybějící index. |

U modelovaných MSSQL tabulek dialekt SQLAlchemy neposkytl obecnou reflexi `CHECK` a samostatných `UNIQUE` constraints; tato část není označena jako ověřená. Audit nebyl datovým testem duplicit, sirotků, hodnot NULL ani provozních dotazů. Před každou úpravou schématu či modelu se musí jednotlivé rozdíly vyhodnotit proti skutečnému zápisovému toku a připravit oddělená změna. Samotná úspěšná záloha tyto nesoulady neřeší.

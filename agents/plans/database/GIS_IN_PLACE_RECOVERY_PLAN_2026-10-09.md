# Obnova GIS přímo v běžící PGDATABASE

Datum: 2026-10-09. Uživatel schválil uložení této revize plánu.
Stav: příprava; žádný stop scheduleru ani produkční obnova zatím neprovedeny.
Tento plán nahrazuje produkční stop/gate a výměnu databází z předchozího postupu.

## Závazný rozsah

- HOST s ostrou produkční databází stále běží. Nezastavovat jeho procesy,
  služby ani PostgreSQL; nerestartovat HOST.
- Obnovovat přímo původní PGDATABASE, bez rename, výměny DB a změny .env.
- Podle upřesnění uživatele je scheduler jediným zapisujícím procesem do
  PGDATABASE. Pouze tento scheduler na aplikační stanici lze zastavit po
  samostatném výslovném souhlasu a ověření identity. API, dashboard,
  Caddy a ostatní procesy ponechat běžet.
- Nepoužívat explicitní LOCK TABLE, advisory lock ani ochranné zamykání DB.
  Neměnit produkční CONNECTION LIMIT, ALLOW_CONNECTIONS ani CONNECT práva;
  neodpojovat klienty a nerušit jejich dotazy.
- Před každým provozním zásahem se výslovně zeptat. Uložení tohoto plánu
  není souhlas se stopem, produkčním zápisem, zámky ani restartem.
- Běžnou práci provádět přes USER/PASSWORD. Superuser jen pro nezbytný,
  konkrétně popsaný a předem odsouhlasený privilegovaný krok.
- PGREPAIRDB je pouze čtený historický zdroj. Zachovat aktuální neprostorová
  data, PK, FK, vlastníky, ACL a sekvence v PGDATABASE.

## Automatické zámky: rozhodnout před obnovou

Obnova chybějícího geom není možná bez jakýchkoliv zámků PostgreSQL.
ADD COLUMN získává ACCESS EXCLUSIVE na dotčené tabulce a může dočasně
blokovat i čtenáře. UPDATE a další DDL/DML mají vlastní automatické zámky.
Nejde o samostatný ochranný lock celé databáze, přesto jde o skutečné zámky.
Před konkrétní dávkou vysvětlit dotčené tabulky a dopad a vyžádat výslovný
souhlas. Při doslovném požadavku na nulové zámky obnovu neprovádět.

Navrhnout krátké transakce po tabulkách a lokální lock_timeout/statement_timeout.
Při konfliktu vrátit vlastní transakci a přerušit dávku, neodpojovat jiné klienty.
Časové limity automatické zámky neodstraňují; délku a dopad ověřit nácvikem.
Pro indexy posoudit CREATE INDEX CONCURRENTLY mimo transakční blok;
ani tato varianta není bez zámků a potřebuje vlastní ověření po chybě.

Zdroje: [ALTER TABLE](https://www.postgresql.org/docs/18/sql-altertable.html),
[CREATE INDEX](https://www.postgresql.org/docs/18/sql-createindex.html).

## Postup k postupnému odbavení

1. Read-only znovu ověřit PGDATABASE a PGREPAIRDB, PostGIS v postgis,
   chybějící sloupce a závislosti, PK a neprostorová data.
   Inventář nácviku: 66 sloupců, 4620 geometrií, 9 GiST indexů,
   4 triggery a 20 pohledů. Počty znovu ověřit, nebrat je jako slepý cíl.
2. Připravit produkční helper s přesným guardem PGDATABASE, dry-run,
   omezenými dávkami, evidencí dokončení a samostatným verify. Neodstraňovat
   guard rehearsal helperu. Prověřit triggery: nácvik je dočasně vypínal,
   což nelze přenést bez revize dopadů a výslovného souhlasu. Zajistit kontrolu
   neprostorových hodnot a zachování existujících oprávnění.
3. Připravit scheduler-only stop. Nepoužívat stop_gis_application.ps1,
   který zastavuje také API a dashboard. Historický hourly_job v metrikách
   není aktuálně registrovaný job. Ověřit skutečnou práci, identity procesů
   a jejich potomků; počkat na dokončení jobu. Ukázat cíl a vyžádat samostatný
   souhlas před stopem. Zastavení nyní není schválené.
4. Po schváleném stopu ověřit nepřítomnost scheduler writeru a pořídit
   čerstvou konzistentní zálohu s owners/ACL a aktuálními sekvencemi.
   I pg_dump používá běžné čtecí zámky; dopad předem vysvětlit a projednat.
   Bez connection gate a odpojování klientů. Ověřit dostupnost zálohy.
5. Před každou produkční dávkou ukázat změny, automatické zámky a vyžádat
   souhlas. Obnovit schválené chybějící geom podle PK a přesných EWKB;
   existující rozdílné hodnoty automaticky nepřepisovat. Závislosti přidávat
   v ověřeném pořadí se zachováním vlastnictví a ACL.
6. Po dávce ověřit geometrie, PK, neprostorové hodnoty, triggery a sekvence.
   Při chybě zastavit další práci. Jednotlivá transakce má rollback,
   již potvrzené dávky nemají společný globální rollback. Připravit konkrétní
   nápravu; nepřepisovat celou živou DB zálohou bez nového souhlasu.
7. Ověřit čtení aplikačním účtem, FK, mapové zdroje, QGIS a dashboard mapy
   a filtry. Potom výslovně projednat návrat scheduleru. Dosavadní pravidlo
   startupu vyžaduje restart aplikační Windows stanice; HOST nerestartovat.
   Restart stanice ovlivní místní API/dashboard, proto ho neslučovat se
   souhlasem ke stopu scheduleru a vyžádat samostatné rozhodnutí.

## Dosavadní zásahy a vyřazená příprava

- GIS connection gate, CONNECTION LIMIT 0 a ukončování klientů byly jen
  připravené; podle záznamů nebyly provedené.
- Superuser bootstrap proběhl pouze v gis_recovery_final_20261009, nikoliv
  v produkční PGDATABASE. Kandidát již není cílem nasazení; zachovat ho.
- Dne 2026-10-08 při opravě 40 produkčních sekvencí byly použity dočasné
  tabulkové writer zámky včetně SHARE ROW EXCLUSIVE. Skončily s transakcemi,
  scheduler dál běžel. Viz [historie opravy](../../history/archive/2026-10-08_production_sequence_repair.md).
- Dřívější stop aplikačních procesů uživatel uvedl v konverzaci; zde nebyl
  zpětně auditován. Nelze z toho dovozovat zastavení procesů na HOST.
- Read-only kontrola PGDATABASE dne 2026-10-09 v 09:31:58 Europe/Prague:
  0 zámků ostatních spojení v této DB, 0 čekajících zámků, 0 blokovaných
  spojení; datallowconn=true, datconnlimit=-1. Jde o okamžitý snímek.
- Soukromé freeze_production_connections.sql a
  restore_production_connection_limit.sql nepoužívat. Jsou pouze historickou
  přípravou. Předchozí produkční runbook a stop plán jsou nahrazené.

## Odbavení

### Výsledek přípravy 2026-10-09

- Read-only audit 10:41 Europe/Prague: všech 66 tabulek má shodné PK,
  neprostorovou strukturu a data proti PGREPAIRDB; chybí 66 geom, 9 indexů,
  4 triggery a 20 pohledů. Zdroj: 4620 geometrií, 9 prázdných, 0 nevalidních.
- Uživatel provedl produkční MSSQL SQL. Běžný účet v 10:53 ověřil ogr_fdw 1.1
  v mssql, původní server/options/vlastníky a pět foreign tabulek. Čtení:
  elektromery 110, kalorimetry 14, manometry 3, plynomery 30, vodomery 64.
  Bez čekajících zámků, blokovaných klientů a omezení připojení při kontrole.
- Čtecí helper `scripts/database/plan_in_place_gis_recovery.py` nemá apply,
  stop ani lock příkaz. Read-only náhled 10:57 znovu prošel všemi kontrolami
  nácvikového preflightu přímo proti PGDATABASE a ověřil MSSQL SELECT práva.
- Návrh: jedna transakce na tabulku. 63 tabulek nemá existující uživatelský
  trigger spouštěný samotným UPDATE geom. Tři citlivé tabulky:
  plynovodni_potrubi (47 řádků, 1 trigger), plynovodni_uzly (73, 2 triggery),
  vodovodni_potrubi (253, trg_set_nodes). Vodovodní trigger mění start_node_id
  a end_node_id; plynovodní triggery vyvolávají přepočty sítě/zařízení.
- Uživatel 2026-10-09 výslovně schválil dočasné vypnutí těchto čtyř triggerů
  při plnění tabulek a obnovení jejich přesných stavů v téže transakci.
  Souhlas není stop scheduleru ani spuštění konkrétní produkční dávky.
  Produkční triggery zatím nebyly vypnuté. Není nutné vypínat všech 21
  existujících triggerů na dotčených tabulkách jako v původním nácviku.
- Agregovaný plán bez geometrických hodnot/PK:
  `artifacts/mereni/gis_in_place_batches_2026_10_09.json`.
  Syntaxe, 32 kombinací výběru triggerů a agregované počty ověřeny.
- Nový helper `scripts/database/restore_in_place_geometry.py`: výchozí čtecí
  preflight; apply-table pouze pro jednu tabulku, s explicitním potvrzením,
  hashem schváleného plánu, doloženým scheduler-only stopem a manifestem
  čerstvé zálohy (identita DB, čas po stopu, velikost a SHA-256 souboru).
  Před apply znovu čte lokální procesy a odmítá reaktivovaný/nečitelný scheduler.
  Obsahuje pouze geom fázi; zápis indexů/nových triggerů/pohledů připravit zvlášť.
- Čtecí preflight tohoto helperu prošel všemi 66 produkčními tabulkami;
  důkaz `artifacts/mereni/gis_in_place_executor_preflight_2026_10_09.json`.
  Prázdná tabulka ELEKTRICKÉ KOTLE nemá PK: povoleno pouze přidání sloupce
  bez plnění; neprázdná tabulka bez PK je odmítnuta.
- 13 lokálních gate testů prošlo. Izolovaný SQL integrační test používal jen
  dva syntetické řádky a dočasné objekty v gis_rehearsal_20261008, nikoli
  existující testovací či produkční data. Prošel přesný EWKB/neprostorový
  výsledek, obnovení triggeru před commit a rollback celé dávky po SQL chybě
  těsně před ENABLE TRIGGER. Po vnějším rollbacku objekty odstraněné a
  původní katalog zachovaný; žádný záměrný testovací commit proveden nebyl.
  Helper: `scripts/database/verify_in_place_geometry_rehearsal.py`.
  Důkaz: `artifacts/mereni/gis_in_place_temporary_integration_20261009_091457.json`.
- Nový `scripts/database/stop_gis_scheduler.ps1`: default dry-run; -Stop
  vyžaduje -Confirm STOP_SCHEDULER_ONLY a předchozí souhlas uživatele. Zastavuje
  pouze ověřený lokální scheduler tree, ne API/dashboard/Caddy; nemění task/DB
  ani nespouští restart. Kontroluje jen next_run současných job_schedule IDs,
  nikoli starý hourly_job. Syntaxe a odmítnutí bez elevation/confirmation prošly.
  Uživatel provedl elevovaný dry-run 2026-10-09 v 11:22:49 Europe/Prague:
  scheduler tree 2148/876, listenery API 4256/dashboard 11144/Caddy 11804,
  stopped=false/restarted=false. Nástroje samy nemají elevation.
  Čerstvou zálohu/její manifest a zapsání dalších závislostí připravit před
  servisním oknem. Scheduler, produkční data a čtyři triggery zůstávají běžet.

### Dokončení přípravy zálohy a závislostí 2026-10-09

- Uživatel výslovně povolil tvorbu/úpravy lokálních skriptů a testování;
  bez stopu procesů a bez produkčních zápisů. Automaticky zamítnutý předchozí
  patch nebyl proveden; tento následný explicitní souhlas umožnil přípravu.
- `scripts/database/backup_gis_production.py`: default read-only preflight;
  skutečný backup vyžaduje --confirm BACKUP_PGDATABASE a scheduler-only stop
  evidence. Čerstvý custom/zstd dump do chráněného externího adresáře zachovává
  owners/ACL/comments a všechny sekvence. Ověřuje TOC i dekódování celého archivu
  pg_restore do null sinku, bez připojení k DB; manifest obsahuje SHA-256,
  velikost, čas a hash HOST/PGPORT/PGDATABASE. Žádné pg_restore do produkce.
- `scripts/database/restore_in_place_gis_objects.py`: read-only preflight
  prošel pro 9 indexů, 4 triggery a 20 pohledů. apply-object vyžaduje samostatné
  potvrzení RESTORE_GIS_OBJECT, hash plánu, stop evidence a ověřenou čerstvou
  zálohu. Obnovuje pouze jeden chybějící objekt, bez DROP/overwrite; existující
  rozdílný objekt odmítne. Před apply musí být všech 66 geom přesně doplněno.
- Indexy mají tabulky s 14–307 řádky. Pro konkrétní provádění je připraveno
  běžné CREATE INDEX po jednom v krátké transakci: automatický SHARE lock
  dovoluje SELECT, blokuje zápisy; scheduler musí být zastavený. lock_timeout=2s,
  statement_timeout=30s. CONCURRENTLY zde není použito; možnost zůstává pro
  případ, že provozní podmínky vyžádají jiný režim.
- Pohledy se obnovují v topologickém pořadí, jejich vlastníkem je původní
  aplikační účet. Helper kopíruje efektivní granty/grant options ze zdroje
  a odstraňuje pouze nežádoucí výchozí granty nově vytvořeného pohledu.
  Nenahrazuje žádné existující pohledy ani jejich oprávnění.
- 21 lokálních guard/backup/dependency-order testů prošlo. Backup preflight
  ověřil přístup, privátní ACL adresáře a klienty 18.2; nový dump nebyl pořízen.
- SQL integrační test obnovil GiST index, trigger a pohled v novém syntetickém
  schématu pouze v pevné nácvikové DB; ověřil definice, granty i nezměněná data.
  Celá transakce rollback, schéma odstraněno, původní katalog beze změny.
  Skript: `scripts/database/verify_in_place_gis_objects_rehearsal.py`.
  Důkaz: `artifacts/mereni/gis_in_place_objects_integration_20261009_095024.json`.
- Závěrečná read-only kontrola Windows ukázala boot 2026-10-09 11:25:27,
  až po elevovaném dry-runu. V 11:51 scheduler běžel, žádný job aktivní,
  původní PID 2148/876 již neexistovaly; API/dashboard/Caddy měly nové PID.
  Před stopem zopakovat čtecí elevovaný dry-run. Staré PID nikdy nepoužívat.
  Žádný proces jsme při přípravě nezastavili, čtyři produkční triggery stále
  povolené a žádná geom/dependency produkční dávka nebyla spuštěna.

### Následující čtecí kontrola scheduler-only stopu

V lokálním PowerShellu otevřeném jako správce, bez parametru -Stop:

```powershell
& 'C:\Users\tra\PycharmProjects\monitorovaci_platforma\scripts\database\stop_gis_scheduler.ps1'
```

Příkaz pouze ověří a vypíše cílové procesy. Úspěšný dry-run sám neautorizuje
stop. Pokud odmítne aktivní/blízký job nebo nejednoznačný proces, nic nezastaví.

- [x] Revize rozsahu a uložení plánu schválené uživatelem.
- [x] Aktuální čtecí kontrola zámků a přístupnosti.
- [x] Čerstvý inventář a návrh krátkých obnovovacích dávek.
- [x] Ověřený scheduler-only stop a produkční helper.
- [x] Výslovný souhlas ke stopu scheduleru a provedení.
- [ ] Čerstvá záloha a souhlasy ke konkrétním obnovovacím dávkám.
- [ ] Obnova a produkční ověření včetně map.
- [ ] Samostatně schválený návrat scheduleru.

### Potvrzené zastavení 2026-10-09 12:29:36 Europe/Prague

Uživatel výslovně schválil zastavení pouze lokálního scheduleru. Pokus
12:27:18 narazil na chybu čekání na již ukončený proces; původní záznam
zůstává `stopped=false`. Samostatná elevovaná kontrola potvrdila nepřítomnost
scheduleru a zachování listenerů API 4316, dashboard 6140 a Caddy 12180.
Platný záznam: `artifacts/mereni/gis_scheduler_only_stop_verified_20261009_102936_373.json`
(`stopped=true`, `restarted=false`). HOST ani DB se nezastavovaly.
Čerstvá záloha a produkční obnovovací dávky dosud nejsou provedené.

### Čerstvá záloha 2026-10-09 12:31:52 Europe/Prague

Po samostatném souhlasu uživatel spustil `backup_gis_production.py` pod
elevovaným Windows účtem; připojení k DB běžným účtem, zdroj read-only.
Archiv má 337552666 bajtů, zachovává vlastníky/ACL/sekvence a prošel úplným
dekódováním. Následná nezávislá kontrola velikosti a SHA-256 souhlasí.
Manifest je v chráněném externím adresáři
`%LOCALAPPDATA%/monitorovaci_platforma/recovery/gis_recovery_final_20261009/production_before_gis_20261009_103118.manifest.json`.
První navržená dávka `evidence.BUDOVY`: read-only preflight 12:32:38 prošel,
30 řádků, žádný trigger k vypnutí. Produkční apply vyžaduje samostatný souhlas.

### První dokončená dávka 2026-10-09 12:35:13 Europe/Prague

Po samostatném souhlasu uživatel obnovil `evidence.BUDOVY`: 30 řádků,
`table_verified`, `committed=true`, žádný trigger vypnutý. První pokus byl
odmítnut před DB přístupem kvůli velikosti písmen v předaném hashi; opravený
argument má stejný SHA-256, obsah schváleného plánu nezměněn.
Obnovena 1 z 66 tabulek. Následující čtecí preflight `evidence."DVEŘE"`
ve 12:35:32 prošel (41 řádků, bez triggerů); apply dosud neschválený.

### Druhá dokončená dávka 2026-10-09 12:36:27 Europe/Prague

Po samostatném souhlasu uživatel obnovil `evidence."DVEŘE"`: 41 řádků,
`table_verified`, `committed=true`, žádný trigger vypnutý. Obnoveny 2 z 66
tabulek. Další čtecí preflight `evidence."ELEKTRICKÉ KOTLE"` ve 12:36:47
prošel: prázdná tabulka bez PK, pouze přidání geom sloupce, existující trigger
není potřeba vypínat. Třetí apply zatím neschválený.

### Třetí dokončená dávka 2026-10-09 12:37:36 Europe/Prague

Po samostatném souhlasu uživatel obnovil geom sloupec v prázdné tabulce
`evidence."ELEKTRICKÉ KOTLE"`: `table_verified`, `committed=true`, žádný
trigger vypnutý. Obnoveny 3 z 66 tabulek. Čtecí preflight další tabulky
`evidence."HASÍCÍ PŘÍSTROJE"` ve 12:37:52 prošel: 53 geometrií, žádné triggery.
Čtvrtý apply zatím neschválený.

### Čtvrtá dokončená dávka 2026-10-09 12:38:39 Europe/Prague

Po samostatném souhlasu uživatel obnovil `evidence."HASÍCÍ PŘÍSTROJE"`:
53 řádků, `table_verified`, `committed=true`, žádný trigger vypnutý.
Obnoveny 4 z 66 tabulek. Čtecí preflight další tabulky `evidence."HRANICE PBŘ"`
ve 12:38:54 prošel: 5 geometrií, žádné triggery. Pátý apply zatím neschválený.

### Pátá dokončená dávka 2026-10-09 12:39:35 Europe/Prague

Po souhlasu uživatel dodal zkrácený výstup s `committed=true`. Nezávislá
čtecí kontrola ve 12:39:53 potvrdila `evidence."HRANICE PBŘ"`: 5 řádků,
`table_verified`, `already_restored=true`. Obnoveno 5 z 66 tabulek.
Čtecí preflight `evidence.HYDRANTY` prošel: 10 geometrií, jeden existující
trigger, žádný k vypnutí. Šestý apply zatím neschválený.

### Šestá dokončená dávka 2026-10-09 12:40:32 Europe/Prague

Po souhlasu uživatel obnovil `evidence.HYDRANTY`: 10 řádků,
`table_verified`, `committed=true`, žádný trigger vypnutý.
Obnoveno 6 z 66 tabulek. Čtecí preflight `evidence.KAMERY` ve 12:40:52
prošel: 48 geometrií, bez triggerů. Sedmý apply zatím neschválený.

### Sedmá dokončená dávka 2026-10-09 12:41:27 Europe/Prague

Po souhlasu uživatel obnovil `evidence.KAMERY`: 48 řádků,
`table_verified`, `committed=true`, žádný trigger vypnutý.
Obnoveno 7 z 66 tabulek. Čtecí preflight `evidence.KLIMATIZACE` ve 12:41:42
prošel: 2 geometrie, bez triggerů. Osmý apply zatím neschválený.

### Osmá dokončená dávka 2026-10-09 12:42:19 Europe/Prague

Po souhlasu uživatel obnovil `evidence.KLIMATIZACE`: 2 řádky,
`table_verified`, `committed=true`, žádný trigger vypnutý.
Obnoveno 8 z 66 tabulek. Čtecí preflight `evidence."MAR CPU a převodníky"`
ve 12:42:33 prošel: prázdná tabulka, existující trigger není potřeba vypínat.
Devátý apply zatím neschválený.

### Devátá dokončená dávka 2026-10-09 12:43:13 Europe/Prague

Po souhlasu uživatel obnovil geom sloupec v prázdné tabulce
`evidence."MAR CPU a převodníky"`: `table_verified`, `committed=true`, žádný
trigger vypnutý. Obnoveno 9 z 66 tabulek. Čtecí preflight `evidence."MAR SKŘÍNĚ"`
ve 12:43:27 prošel: 2 geometrie, bez triggerů. Desátý apply zatím neschválený.

### Desátá dokončená dávka 2026-10-09 12:44:28 Europe/Prague

Po souhlasu uživatel obnovil `evidence."MAR SKŘÍNĚ"`: 2 řádky,
`table_verified`, `committed=true`, žádný trigger vypnutý.
Obnoveno 10 z 66 tabulek. Čtecí preflight `evidence."MÍSTNOSTI"` ve 12:44:44
prošel: 114 geometrií, bez triggerů. Jedenáctý apply zatím neschválený.

### Jedenáctá dokončená dávka 2026-10-09 12:45:19 Europe/Prague

Po souhlasu uživatel obnovil `evidence."MÍSTNOSTI"`: 114 řádků,
`table_verified`, `committed=true`, žádný trigger vypnutý.
Obnoveno 11 z 66 tabulek. Čtecí preflight `evidence."OPTICKÉ VANY"` ve 12:45:35
prošel: 5 geometrií, existující trigger není potřeba vypínat.
Dvanáctý apply zatím neschválený.

### Dvanáctá dokončená dávka 2026-10-09 12:46:13 Europe/Prague

Po souhlasu uživatel obnovil `evidence."OPTICKÉ VANY"`: 5 řádků,
`table_verified`, `committed=true`, žádný trigger vypnutý.
Obnoveno 12 z 66 tabulek. Čtecí preflight `evidence."PLYNOVÁ ZAŘÍZENÍ"`
ve 12:46:32 prošel: 9 geometrií, dva existující triggery, žádný k vypnutí.
Třináctý apply zatím neschválený.

### Třináctá dokončená dávka 2026-10-09 12:47:12 Europe/Prague

Po souhlasu uživatel obnovil `evidence."PLYNOVÁ ZAŘÍZENÍ"`: 9 řádků,
`table_verified`, `committed=true`, žádný trigger vypnutý.
Obnoveno 13 z 66 tabulek. Čtecí preflight `evidence.RACKY` ve 12:47:38
prošel: 25 geometrií, tři existující triggery, žádný k vypnutí.
Čtrnáctý apply zatím neschválený.

### Čtrnáctá dokončená dávka 2026-10-09 12:48:15 Europe/Prague

Po souhlasu uživatel obnovil `evidence.RACKY`: 25 řádků,
`table_verified`, `committed=true`, žádný trigger vypnutý.
Obnoveno 14 z 66 tabulek. Čtecí preflight `evidence."RADIÁTORY"` ve 12:48:30
prošel: 40 geometrií, dva existující triggery, žádný k vypnutí.
Patnáctý apply zatím neschválený.

### Patnáctá dokončená dávka 2026-10-09 12:49:03 Europe/Prague

Po souhlasu uživatel obnovil `evidence."RADIÁTORY"`: 40 řádků,
`table_verified`, `committed=true`, žádný trigger vypnutý.
Obnoveno 15 z 66 tabulek. Čtecí preflight `evidence."ROZVODOVÉ SKŘÍNĚ"`
ve 12:49:21 prošel: 6 geometrií, bez triggerů. Šestnáctý apply zatím neschválený.

### Šestnáctá dokončená dávka 2026-10-09 12:51:42 Europe/Prague

Uživatel schválil přímé zadávání příkazů po jedné tabulce. Nástrojová konzole
však zůstává bez Windows elevation; přímý apply byl odmítnut před DB přístupem
kontrolou identit procesů. Uživatel následně provedl elevovaný apply
`evidence."ROZVODOVÉ SKŘÍNĚ"`: 6 řádků, `table_verified`, `committed=true`,
žádný trigger vypnutý. Obnoveno 16 z 66 tabulek. Čtecí preflight
`evidence."RYCHLOBĚŽNÉ ROLETY"` ve 12:51:57 prošel: 2 geometrie, bez triggerů.
Sedmnáctý apply zatím neschválený.

### Sedmnáctá dokončená dávka 2026-10-09 12:52:29 Europe/Prague

Po souhlasu uživatel obnovil `evidence."RYCHLOBĚŽNÉ ROLETY"`: 2 řádky,
`table_verified`, `committed=true`, žádný trigger vypnutý.
Obnoveno 17 z 66 tabulek. Čtecí preflight `evidence."SEKČNÍ VRATA"` ve 12:52:44
prošel: 2 geometrie, bez triggerů. Osmnáctý apply zatím neschválený.

### Osmnáctá dokončená dávka 2026-10-09 12:53:14 Europe/Prague

Po souhlasu uživatel obnovil `evidence."SEKČNÍ VRATA"`: 2 řádky,
`table_verified`, `committed=true`, žádný trigger vypnutý.
Obnoveno 18 z 66 tabulek. Čtecí preflight `evidence."SPALINOVÉ CESTY"`
ve 12:53:28 prošel: 7 geometrií typu CurvePolygon, SRID 3857, bez triggerů.
Devatenáctý apply zatím neschválený.

### Devatenáctá dokončená dávka 2026-10-09 12:53:55 Europe/Prague

Po souhlasu uživatel obnovil `evidence."SPALINOVÉ CESTY"`: 7 řádků,
`table_verified`, `committed=true`, žádný trigger vypnutý.
Obnoveno 19 z 66 tabulek. Čtecí preflight `evidence.SWITCHE` ve 12:54:10
prošel: prázdná tabulka, existující trigger není potřeba vypínat.
Dvacátý apply zatím neschválený.

### Dvacátá dokončená dávka 2026-10-09 12:54:43 Europe/Prague

Po souhlasu uživatel obnovil geom sloupec v prázdné tabulce `evidence.SWITCHE`:
`table_verified`, `committed=true`, žádný trigger vypnutý.
Obnoveno 20 z 66 tabulek. Čtecí preflight `evidence."TLAKOVÉ NÁDOBY"`
ve 12:54:56 prošel: 2 geometrie, bez triggerů. Dvacátý první apply zatím neschválený.

### Dvacátá první dokončená dávka 2026-10-09 12:55:28 Europe/Prague

Po souhlasu uživatel obnovil `evidence."TLAKOVÉ NÁDOBY"`: 2 řádky,
`table_verified`, `committed=true`, žádný trigger vypnutý.
Obnoveno 21 z 66 tabulek. Čtecí preflight `evidence.VZT` ve 12:55:43
prošel: 1 geometrie, existující trigger není potřeba vypínat.
Dvacátý druhý apply zatím neschválený.

### Přerušení a návrat scheduleru 2026-10-09 12:57:54 Europe/Prague

Uživatel přerušil obnovu po 21 z 66 tabulek a výslovně požádal o spuštění
scheduleru. Samostatný start přes existující launcher `scheduler` byl ověřen
novým heartbeat a zachováním API/dashboard/Caddy; žádný restart stanice/HOST.
Dosavadní návrh návratu přes reboot byl pro toto spuštění nahrazen aktuálním
pokynem uživatele. Starý stop záznam není platným dokladem pro další apply.
Příště nová kontrola stavu, schválený stop a čerstvá záloha. Další tabulka VZT
je pouze preflightovaná, apply neschválený. Úplné stručné předání:
[GIS_RECOVERY_HANDOFF_2026-10-09.md](GIS_RECOVERY_HANDOFF_2026-10-09.md).

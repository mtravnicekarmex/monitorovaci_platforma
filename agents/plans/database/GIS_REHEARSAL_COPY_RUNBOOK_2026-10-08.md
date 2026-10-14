# GIS nácvik: vytvoření pracovní kopie

Datum: 2026-10-08. Stav: PostGIS bootstrap, obnova dumpu, MSSQL foreign
zdroje a GIS migrace dokončené; pracovní kopie ověřená včetně rollbacku.
Podrobnosti: [výsledek nácviku](GIS_REHEARSAL_RECOVERY_RESULT_2026-10-08.md).

Navazuje na [plán obnovy](GIS_RECOVERY_COMPARISON_AND_PLAN_2026-10-08.md).
Zdroj `PGDATABASE` a historická kopie `PGREPAIRDB` nebyly změněné.
Žádné produkční připojení nebo zapisující služba nebyly ukončené.

## Provedené kroky

- Oficiální EDB portable balíček PostgreSQL 18.2; extrahované jen tři
  klientské EXE a potřebné binární DLL. Není instalovaný/registrovaný další
  server nebo služba. Ověřené pg_dump, pg_restore, psql 18.2.
- Zdroj balíčku: HTTPS
  `https://get.enterprisedb.com/postgresql/postgresql-18.2-1-windows-x64-binaries.zip`,
  SHA-256 `92f501a2a2d3282dfe5bbbf8c823c551c4c08949b8db6b7cabe86ce82dad838c`.
  Umístění klientů pod `%LOCALAPPDATA%/monitorovaci_platforma/tools/postgresql-18.2/client/`.
- pg_dump pořídil konzistentní custom/zstd dump za běžící produkce.
  Soubor má 335 958 052 bytů, 1 154 TOC záznamů, SHA-256
  `a53eae7fa740962a6cef7caa0634d1958986ea077718964de875cdaa3ec6ff34`.
- Dump, privátní TOC/list a manifest jsou mimo repozitář pod
  `%LOCALAPPDATA%/monitorovaci_platforma/recovery/gis_rehearsal_20261008/`.
  Windows ACL bez dědičnosti: pouze aktuální uživatel, SYSTEM a Administrators.
  Nezveřejňovat ani commitovat: obsahují provozní data.
- Vytvořená DB `gis_rehearsal_20261008` s encoding/locale podle zdroje;
  vlastní ji běžný kopírující účet. PUBLIC CONNECT a TEMPORARY byly odebrané.
  Zdrojové DB nebyly přejmenované, blokované nebo změněné.
- První PostGIS bootstrap pod běžným účtem odmítnut PostgreSQL oprávněním
  42501 a rollback. Uživatel následně provedl bootstrap správcovským účtem.
- Restore dokončený v jedné transakci. Počty aplikačních relací: dashboard 2,
  dbo 8, evidence 38, monitoring 65, qgis 32, revize 3, web_search 2.
- Ověření: všech 71 běžných tabulek evidence/qgis/revize má shodný obsah
  s aktuálním zdrojem. Ostatní tabulky mají zaznamenané počty pro kontrolu
  budoucí migrace; průběžné produkční zápisy monitoring nejsou porovnávané
  s dřívějším snapshotem jako chyba kopie.
- Katalog: 150 aplikačních relací, 1 746 sloupců, 1 097 omezení, 349 indexů,
  23 triggerů, 7 pohledů, 88 vlastnictví sekvencí a 28 funkcí. Indexy validní,
  metadata a validační stav omezení shodné. CHECK textové fingerprinty mají
  pouze diagnostikované rozdíly formátování/castů; definice dodal pg_dump.
  Zjednodušení textu není obecný důkaz SQL ekvivalence.
- Při kontrole opravená chyba helperu: search_path nesmí být celý předaný
  jako jeden SQL literal. Nyní se zapisují jednotlivé bezpečně citované názvy
  ze source current_schemas(false). Target search_path a PostGIS resolution
  ověřené. Tento postup kopíruje efektivní existující schémata.
- Finální důkaz: artifacts/mereni/gis_rehearsal_verify_2026_10_08_120423.json;
  předchozí verification JSON jsou historická diagnostika před opravou.

## Dokončený PostGIS bootstrap

Připojit se správcovským účtem **do `gis_rehearsal_20261008`** a spustit
`scripts/database/gis_rehearsal_postgis_bootstrap.sql`.

Skript kontroluje správný název DB a nepřítomnost aplikačních objektů.
V jedné transakci vytvoří PostGIS 3.6.1 ve schématu postgis, zajistí PUBLIC
USAGE bez PUBLIC CREATE a umožní vlastníkovi této izolované DB INSERT do
extension konfigurační tabulky spatial_ref_sys pro pg_restore COPY.
Žádné oprávnění nebo objekt produkce se tím nemění. Skript neinstaluje
ogr_fdw; ten je následující samostatný krok GIS nácviku.

Správcovské přihlašovací údaje neposílat do zpráv ani neukládat do skriptů.

## Pokračování po bootstrapu

Spustit projektovým Python SDK `scripts/database/prepare_gis_rehearsal_copy.py`
s akcí `restore`, `--client-dir` výše a `--private-dir` výše. Před Python
spuštěním dodržet PyCharm SDK preflight.

Helper:

- má pevný rehearsal target a odmítá shodu s PGDATABASE nebo PGREPAIRDB;
- ověřuje manifest, hash dumpu, PostGIS namespace/verzi, USAGE a prázdné
  aplikační schéma;
- kopíruje efektivní source search_path do pracovního targetu;
- obnovuje v jedné transakci s exit-on-error a bez clean/drop;
- vynechává pouze TOC vytvoření postgis schématu/extension připravených
  správcem; extension config-table data včetně custom SRID zůstávají v dumpu;
- vypisuje pouze bezpečné stavové informace, ne native stderr nebo credentials.

Restore a kontrola pracovní kopie jsou dokončené. Následuje příprava GIS
migrace, nikoli zastavení produkce nebo její nahrazení.

Tato izolovaná nácviková kopie záměrně neobnovuje source ownership/ACL:
objekty vlastní rehearsal účet a source granty se nekopírují. Není to hotový
produkční kandidát. Před finálním nasazením musí být zvlášť ověřené a
obnovené produkční vlastníci/oprávnění; kopie má také čerstvý prázdný public
z template0, který se nepoužívá pro instalační ani aplikační data.

## Odbavení

- [x] Přenosné PostgreSQL 18.2 klientské nástroje.
- [x] Privátní konzistentní dump a jeho čitelnost/hash.
- [x] Nová izolovaná databáze, zachovaný provoz zdrojů.
- [x] Správcovský PostGIS bootstrap v pracovní DB.
- [x] Restore dumpu a ověření pracovní kopie.
- [x] Správcovský ogr_fdw bootstrap pro ztracené MSSQL zdroje.
- [x] Pět MSSQL foreign tabulek a čtení pod účtem aplikace.
- [x] GIS preflight/migrace, databázová funkční kontrola a rollback proof.
- [ ] Vizuální kontrola map a filtrů proti pracovní kopii.
- [x] Vykreslení geometrie v QGIS, potvrzené uživatelem 2026-10-09.
- [ ] Teprve poté finální servisní okno a obnova čerstvého stavu.

## Následující krok pro správce

Ve stejné pracovní DB spustit
`scripts/database/gis_rehearsal_ogr_fdw_bootstrap.sql`.
Instaluje původní verzi ogr_fdw 1.1 do mssql (původně public), ověřuje DB,
verzi a schéma a uděluje DB ownerovi USAGE na wrapperu. Nezakládá foreign
server nebo credential-bearing options a nepřistupuje k externím datům.
Poté připravit obnovení serveru/pěti foreign tabulek, geometry, indexů,
triggerů a pohledů z PGREPAIRDB v oddělené ověřované migraci.

### Připravená obnova MSSQL foreign objektů (2026-10-08)

`scripts/database/prepare_rehearsal_mssql_foreign_tables.py` již exportoval
definice přes pg_dump 18.2 --schema-only --table=mssql.*. Doplnil původní
server mssql_server, všechny jeho options a bootstrap ogr_fdw 1.1 v mssql.
Zdroj nemá žádné user mappings. Připojovací options mohou obsahovat secrets;
SQL je pouze v chráněném externím recovery adresáři, nikoli v repozitáři.

Soubor: `%LOCALAPPDATA%/monitorovaci_platforma/recovery/gis_rehearsal_20261008/restore_mssql_foreign_tables.sql`.
SHA-256: `bdb8a7c4892882af8bdab05fdc1676ecb743deed174f900ff87122e8a13bee41`.

Správce otevře soubor v lokálním SQL editoru, připojí se do
gis_rehearsal_20261008 a spustí celý soubor v jednom spojení. Skript
obsahuje BEGIN/COMMIT, hlídá název DB, odmítá již existující server nebo
kolizní tabulky, nedělá DROP a nevytváří běžné kopie MSSQL dat.
Server a pět foreign tabulek přiřadí rehearsal DB ownerovi; zajistí USAGE
na schématu/wrapperu a SELECT tabulek. Oprávnění vlastníka jsou širší než
SELECT; tento nácvik neustanovuje nový produkční model rolí ani read-only
MSSQL účet. Source granty záměrně nekopíruje (rehearsal ownership policy).

Po dokončení ověřit namespace/verzi extension, pět tabulek v mssql,
jejich server a skutečné čtení všech pěti zdrojů. Zvlášť ověřit čtení pod
účtem aplikace; úspěch superusera sám o sobě neprokazuje app oprávnění.
Při chybě přerušit dávku a provést ROLLBACK v témže spojení.
Uživatel admin SQL spustil; následné SELECT ověření pod účtem aplikace
2026-10-08 prošlo pro všech pět zdrojů: elektroměry 110, kalorimetry 14,
manometry 3, plynoměry 30, vodoměry 64. Ověřená extension ogr_fdw 1.1
ve schématu mssql. Důkaz: artifacts/mereni/gis_rehearsal_mssql_verify_2026_10_08.json.
Žádné produkční nebo MSSQL zápisy nebyly provedené. Budoucí finální cílová DB vyžaduje
samostatně zkontrolovaný target guard a produkční ownership/ACL.

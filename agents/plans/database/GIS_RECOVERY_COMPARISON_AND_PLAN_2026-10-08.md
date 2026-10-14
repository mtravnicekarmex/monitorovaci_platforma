# Obnova GIS: porovnání současné DB a PGREPAIRDB

Datum: 2026-10-08. Stav: read-only porovnání a databázový nácvik obnovy
dokončené; produkční zápis neprovedený. Výsledky pracovní kopie:
[výsledek nácviku](GIS_REHEARSAL_RECOVERY_RESULT_2026-10-08.md).

Uživatel následně potvrdil způsob provedení: nácvik na kopii současné
databáze za běžící produkce, potom zastavení produkčních zápisů a finální
obnova podle ověřeného postupu. Zkušební kopie vytvořená před tímto
zastavením nesmí produkci nahradit bez zahrnutí mezitím vzniklých změn.

## Doporučený cíl

Zachovat současnou databázi a cíleně do ní doplnit ztracené prostorové
sloupce a závislé objekty z `PGREPAIRDB`. PostGIS 3.6.1 ponechat v novém
servisním schématu `postgis`. Nepřepisovat současné aplikační tabulky
zálohou a nevracet starší data `monitoring`.

Toto doporučení upřesňuje dřívější předběžnou preferenci úplné obnovy:
porovnání prokázalo shodu přeživších dat `evidence`, `qgis` a `revize`,
ale novější data také v `dbo`, `web_search` a dashboardové konfiguraci,
plus šest novějších sloupců v `monitoring`. Převod celé produkce na starou
kopii by vyžadoval širší sloučení než pouze přenos nových měření.

Zjištěné rozdíly jsou **mezi časem zálohy a dnešním stavem**. Neurčují,
které zápisy nastaly až po incidentu; záloha mohla být pořízená dříve.
Uživatelské sdělení, že po incidentu zapisovalo pouze `monitoring`, tím
není vyvrácené.

## Rozsah a podklady

Připojení byla sestavená přímo z kořenového `.env`, pro cíle `PGDATABASE`
a `PGREPAIRDB`, se stejnými USER/PASSWORD a host/port. Ověřená odlišnost
cílů a shoda skutečné DB s příslušnou konfigurací. Hodnoty připojení,
uživatelské údaje, geometrie a řádky měření nejsou ve výstupech uložené.

- Katalogy a menší tabulky: nezávislé REPEATABLE READ / READ ONLY snapshoty
  obou DB, timeout 15 s / zámek 2 s, následně rollback. Nejde o společný
  atomický okamžik přes obě databáze.
- Počty 143 současných a 166 zálohovaných běžných aplikačních tabulek.
- U 129 společných tabulek porovnání klíčů a otisků všech společných
  kompatibilních neprostorových sloupců; u jedné prázdné tabulky bez PK
  porovnání multisetů. Použitý MD5 je praktická kontrola otisků, nikoli
  matematický důkaz bez možnosti kolize.
- U zbývajících 13 velkých tabulek samostatné read-only snapshoty a
  agregované otisky celého rozsahu PK ze zálohy, plus počty řádků nad
  jeho hranicí; timeout dotazu 60 s. Porovnané oba 64bit segmenty MD5
  pomocí numerických součtů a počet řádků. Neshoda neidentifikuje konkrétní
  změněné řádky, shoda je kontrola agregovaných otisků.
- Geometrické typy, SRID, rozměry, počty, prázdnost a validita ve zdroji.
  Hodnoty geometrie nebyly exportované do souborů. Statistika pohledů může
  číst aktuální MSSQL přes FDW; původní geometrii pro obnovu určují běžné
  tabulky, nikoli historicky nezafixovaná externí data.
- Dotazy nezměnily DB ani `.env`; všechny kontrolní kroky dokončené bez chyb.

Artefakty v `artifacts/mereni/`:

1. `gis_recovery_comparison_2026_10_08.py` a výsledný
   `gis_recovery_comparison_2026_10_08_110947.json`.
2. `gis_recovery_large_data_2026_10_08.py/.json`.
3. `gis_recovery_checks_2026_10_08.py/.json`.

První nesuffigovaný comparison JSON je předběžný: rozdílný search_path
způsobil nadbytečné rozdíly v otiscích deparsovaných definic. Konečný
porovnávací výstup výše vznikl s jednotným katalogovým search_path;
nezaměňovat jeho výsledky s předběžným výstupem.

## Katalogové rozdíly

| Oblast | Současný stav | Záloha |
|---|---:|---:|
| evidence: tabulky / pohledy | 37 / 1 | 37 / 19 |
| monitoring: tabulky / pohledy | 62 / 3 | 62 / 4 |
| qgis: tabulky | 32 | 32 |
| revize: tabulky / pohledy | 2 / 1 | 2 / 2 |
| mssql: cizí tabulky | 0 | 5 |
| public: běžné tabulky / neextension pohledy | 0 / 0 | 23 / 2 |
| PostGIS | 3.6.1 v postgis | 3.6.1 v public |
| ogr_fdw | není instalované | 1.1 v public |

Pět cizích tabulek jsou `mssql.Zarizeni_vodomery`, `Zarizeni_plynomery`,
`Zarizeni_kalorimetry`, `Zarizeni_manometry`, `Zarizeni_elektromery`.
Používají `ogr_fdw` a jeden foreign server s MSSQL datasource. Jejich
odstranění v PostgreSQL neznamená obnovu fyzických MSSQL dat: obnovuje se
definice propojení, oprávnění a cizích tabulek. Credential-bearing server
options nebyly vypsané ani uložené; ve výsledku jsou pouze názvy voleb.

Záloha obsahuje vedle objektů PostGIS také 23 skutečných tabulek `public`
a pohledy `datum6`, `posledni_mereni_scvk`. Není správné označit původní
`public` za prázdné/nepoužívané jen podle instalace rozšíření. V načtených
vazbách požadovaných aplikačních pohledů není závislost na těchto běžných
tabulkách `public`; jejich uchování je samostatné rozhodnutí. Zdrojovou
kopii ponechat jako archiv, nevracet je automaticky do produkčního public.

### Přeživší struktura

- Neprostorové sloupce společných objektů mají po sjednocení deparsování
  shodné typy, nullabilitu, identity/defaulty.
- Jediných šest současných sloupců navíc je `next_baseline_date` a
  `next_baseline_objem` ve třech `*_outlier_reviews` tabulkách `monitoring`.
  Zachovat je včetně současných hodnot.
- Všechny názvy a základní vlastnosti přeživších omezení odpovídají;
  24 CHECK definic má odlišný otisk. Literálové sekvence jsou stejné a
  odlišnosti zmizí po diagnostickém odstranění textových/array castů a
  závorek. To je formátovací kandidát, ne obecný důkaz SQL ekvivalence;
  není důvod CHECK automaticky přepisovat kvůli obnově geometrie.
- 28 aplikačních funkcí a 23 přeživších triggerů mají shodné porovnané
  definice/vlastnosti. Neobnovovat je slepě ani nespouštět kvůli porovnání.
- Po odstranění geometrie chybí 9 GiST indexů a čtyři triggery.

## Data, která musí zůstat současná

Všech 37 tabulek `evidence` (2 717 řádků), všech 32 tabulek `qgis` a obě
tabulky `revize` mají shodné přeživší neprostorové projekce a klíče.
`evidence.ELEKTRICKÉ KOTLE` je prázdná a bez PK v obou stavech; obnoví se
jen definice sloupce, nevyžaduje párování řádků. Jiné tabulky se párují
podle doloženého PK, nikoli podle pořadí nebo popisku.

| Příklad rozdílu | Současný stav | Záloha | Důsledek |
|---|---:|---:|---|
| dbo.Mereni_vodomery_SCVK | 462 419 | 459 784 | zachovat dalších 2 635 řádků |
| dbo.Alarmy_vodomery_SCVK | 1 326 026 | 1 245 196 | rozdíly nejsou jen nad max PK zálohy |
| monitoring.Mereni_vodomery_vse | 2 589 072 | 2 560 988 | změny také v původním rozsahu PK |
| monitoring.Mereni_kalorimetry_vse | 974 286 | 967 300 | 6 986 řádků nad původním rozsahem |
| monitoring.Mereni_plynomery_vse | 275 574 | 266 592 | 8 982 řádků nad původním rozsahem |
| monitoring.historie_vetvi_scvk | 514 | 462 | kompletně jiné PK, ponechat současnou historii |
| web_search.results | 116 | 98 | zachovat 18 dalších řádků |

Původní rozsah vodoměrných měření má stejný počet řádků, ale odlišný
agregovaný otisk. Vodoměrné eventy a skóre mají změny/odstranění také mezi
starými klíči; profily byly znovu vytvořené pod novými ID. Doplňovat staré
řádky by mohlo vrátit překonané profily/stavy nebo znovu vytvořit alarmy.

Rozdíly jsou i ve sdílených řádcích `dashboard.Streamlit_Users`, všech
pěti `web_search.monitors` a v importních/scoring/event state tabulkách.
Současné řádky těchto schémat při GIS obnově nepřepisovat.

## Přesný prostorový rozsah

V `evidence` je k obnově **34 sloupců geom**, všechny SRID **3857**, celkem
2 702 geometrických hodnot, včetně jedné původní prázdné geometrie
v `plynovod`. Žádná geometrie těchto tabulek nemá podle kontroly ST_IsValid
neplatný tvar. Typy zahrnují Point, LineString, MultiLineString, Polygon,
MultiPolygon a CurvePolygon. Zachovat původní tvar, SRID, rozměr a prázdnost;
bez transformace do 5514, bez ST_MakeValid nebo ST_CurveToLine při importu.

`PATRA`, `TOPNE_OKRUHY`, `ZDROJE_TEPLA` geom neměly ani v záloze. Sloupec
do nich nepřidávat. Původní geometrické sloupce jsou nullable.

V `qgis` chybí 32 prostorových sloupců, SRID **5514**. Tři se jmenují
`geometry`: `DVEŘE`, `HRANICE PBŘ`, `plynovod`; ostatní `geom`.
Obnova dočasně zachová historický kontrakt do dokončení úklidu qgis;
není to nový souhlas s jeho použitím jako cílového aplikačního zdroje.
Rozsah obnovy qgis potvrdit před apply, data ze zdroje nezahodit.

### Definice pro evidence

| Tabulka | Cílový typ | Řádky | Prázdné geometrie |
|---|---|---:|---:|
| BUDOVY | postgis.geometry(Polygon,3857) | 30 | 0 |
| DVEŘE | postgis.geometry(MultiLineString,3857) | 41 | 0 |
| ELEKTRICKÉ KOTLE | postgis.geometry(Polygon,3857) | 0 | 0 |
| HASÍCÍ PŘÍSTROJE | postgis.geometry(Point,3857) | 53 | 0 |
| HRANICE PBŘ | postgis.geometry(MultiLineString,3857) | 5 | 0 |
| HYDRANTY | postgis.geometry(Polygon,3857) | 10 | 0 |
| KAMERY | postgis.geometry(Point,3857) | 48 | 0 |
| KLIMATIZACE | postgis.geometry(Polygon,3857) | 2 | 0 |
| MAR CPU a převodníky | postgis.geometry(Point,3857) | 0 | 0 |
| MAR SKŘÍNĚ | postgis.geometry(Polygon,3857) | 2 | 0 |
| MÍSTNOSTI | postgis.geometry(MultiPolygon,3857) | 114 | 0 |
| OPTICKÉ VANY | postgis.geometry(Point,3857) | 5 | 0 |
| PLYNOVÁ ZAŘÍZENÍ | postgis.geometry(Polygon,3857) | 9 | 0 |
| RACKY | postgis.geometry(Polygon,3857) | 25 | 0 |
| RADIÁTORY | postgis.geometry(Polygon,3857) | 40 | 0 |
| ROZVODOVÉ SKŘÍNĚ | postgis.geometry(Polygon,3857) | 6 | 0 |
| RYCHLOBĚŽNÉ ROLETY | postgis.geometry(Polygon,3857) | 2 | 0 |
| SEKČNÍ VRATA | postgis.geometry(Polygon,3857) | 2 | 0 |
| SPALINOVÉ CESTY | postgis.geometry(CurvePolygon,3857) | 7 | 0 |
| SWITCHE | postgis.geometry(Point,3857) | 0 | 0 |
| TLAKOVÉ NÁDOBY | postgis.geometry(Point,3857) | 2 | 0 |
| VZT | postgis.geometry(MultiPolygon,3857) | 1 | 0 |
| VÝTAHY | postgis.geometry(MultiPolygon,3857) | 2 | 0 |
| ZDVIHACÍ PLOŠINY | postgis.geometry(Polygon,3857) | 1 | 0 |
| ZÁVORY | postgis.geometry(MultiLineString,3857) | 5 | 0 |
| plynovod | postgis.geometry(MultiLineString,3857) | 17 | 1 |
| plynovod GASNET | postgis.geometry(LineString,3857) | 79 | 0 |
| plynovodni_potrubi | postgis.geometry(MultiLineString,3857) | 47 | 0 |
| plynovodni_uzly | postgis.geometry(Point,3857) | 73 | 0 |
| topeni_potrubi | postgis.geometry(MultiLineString,3857) | 230 | 0 |
| topeni_uzly | postgis.geometry(Point,3857) | 232 | 0 |
| vodovod SČVK | postgis.geometry(LineString,3857) | 1052 | 0 |
| vodovodni_potrubi | postgis.geometry(MultiLineString,3857) | 253 | 0 |
| vodovodni_uzly | postgis.geometry(Point,3857) | 307 | 0 |

## Závislé objekty k obnově

### Prostorové indexy

`evidence`: `radiatory_geom_gix`, `plynovodni_potrubi_geom_idx`,
`topeni_potrubi_geom_gix`, `vodovodni_potrubi_geom_idx`,
`vodovodni_uzly_geom_idx`.

`qgis`: `idx_kalorimetry_geom`, `idx_manometry_geom`,
`idx_plynoměry_geom`, `idx_vodoměry_geom`.

### Chybějící triggery evidence

- `plynovodni_potrubi.set_nodes_plynovodni_potrubi_trg`;
- `topeni_potrubi.trg_fill_topeni_potrubi`;
- `topeni_potrubi.trg_recompute_topeni_from_topeni_potrubi`;
- `vodovodni_potrubi.trg_recompute_network_potrubi`.

### Chybějící aplikační pohledy

`evidence`: `v_DVEŘE`, `v_HASÍCÍ PŘÍSTROJE`, `v_HYDRANTY`,
`v_KALORIMETRY`, `v_KLIMATIZACE`, `v_MANOMETRY`, `v_PATRA_GEOMETRY`,
`v_PLYNOMĚRY`, `v_PLYNOVÁ ZAŘÍZENÍ`, `v_RYCHLOBĚŽNÉ ROLETY`,
`v_SEKČNÍ VRATA`, `v_SPALINOVÉ CESTY`, `v_TLAKOVÉ NÁDOBY`,
`v_VODOMĚRY`, `v_VZT`, `v_VÝTAHY`, `v_ZDVIHACÍ PLOŠINY`, `v_ZÁVORY`.

Další: `monitoring.posledni_mereni_manometry`,
`revize.v_mapa_terminy_zarizeni`.

V záloze existuje všech 29 nakonfigurovaných mapových zdrojů; v současné
DB jich 16 chybí. Jejich obnovení je doložené původním katalogem.

Měřidlové pohledy závisí na `mssql.Zarizeni_*`; nejdříve je potřeba obnovit
FDW, potom pohledy podle závislostí. Úplné definice načíst přímo ze zdroje
při přípravě migrace a upravit reference na PostGIS z `public` do `postgis`.
Pouhé globální nahrazení všech výskytů `public` není přípustné.

Před incidentem také nebyly fyzické registry `evidence.vodoměry` apod.
v tomto soupisu. Obnova původních pohledů sama neřeší dřívější rozpor ORM
a vlastnictví evidencí; tento architektonický úkol pokračuje po obnově.

## Navržené kroky obnovy

1. **Zmrazit návrh a uchovat návratový bod.** Potvrdit rozsah evidence,
   závislých objektů a případné dočasné obnovy qgis. Zajistit ověřenou úplnou
   zálohu současné DB; PGREPAIRDB ponechat nezměněnou jako zdroj.
2. **Připravit reprodukovatelný dry-run/apply postup na oddělené kopii
   současné DB.** Preflight ověří cílové DB, otisky struktury, existenci
   chybějících objektů, shodu PK a nezměněné ostatní sloupce. Nově existující
   geom/objekt není důvod k přepsání; musí se porovnat a při konfliktu zastavit.
3. **Obnovit chybějící ogr_fdw infrastrukturu.** Balíček 1.1 je na serveru
   dostupný, ale není v současné DB instalovaný. Je superuser-required a
   není trusted; auditní role není superuser. Tento krok vyžaduje správce.
   Rozšíření umí umístění do servisního schématu; zkontrolovat CREATE/grant
   politiku, obnovit server a pět cizích tabulek se soukromými options a
   původními oprávněními, bez exportu přístupových údajů do repozitáře.
4. **Obnovit sloupce a geometrické hodnoty.** V transakci přidat přesné
   `postgis.geometry(typ,SRID)` definice. Přenést PK + EWKB ze zdroje přes
   neveřejný staging/in-memory přenos; párovat podle klíče a přenést původní
   NULL/prázdné geometrie. Výjimka prázdná ELEKTRICKÉ KOTLE vyžaduje jen DDL.
   Nereimportovat celé běžné tabulky a nepřestavovat jejich sekvence.
5. **Řídit triggerové účinky.** Před naplněním geom uložit původní stavy
   uživatelských triggerů dotčených tabulek; na kopii ověřit řízené dočasné
   vypnutí pouze těchto triggerů a přesné obnovení jejich enabled stavů.
   Zachovat interní FK kontroly, neměnit session_replication_role.
   Nevyvolávat přepočty topologie při pouhém vrácení původní geometrie.
6. **Obnovit indexy a navazující objekty.** Vytvořit schválené GiST indexy,
   čtyři chybějící triggery a 20 pohledů v topologickém pořadí; zachovat
   vlastníky/oprávnění a správné PostGIS reference. Nespouštět runtime ensure,
   který by mohl současně odstranit stávající FK měřidel.
7. **Ověřit před produkčním apply.** Kontrola EWKB po klíči, typ/SRID/rozměr,
   NULL/empty/validity vůči záloze, nezměněné neprostorové otisky a klíče,
   aktivní původní i obnovené triggery, validní indexy, funkční FDW/pohledy.
   Ověřit existenci všech 29 mapových zdrojů stejně jako v záloze, dále
   vykreslení a filtry; nevyrábět jiné pohledy mimo doložený rozsah.
8. **Řízené nasazení.** Produkční apply až po revizi konkrétního migračního
   postupu a zkoušce rollbacku. Krátké servisní okno a kontrola zapisujících
   procesů zajistí neměnný kontrolní stav; použít předem ověřený transakční
   rozsah a lock timeout. Po úspěchu obnovit provoz a ověřit mapy/API/importy.
9. **Až poté pokračovat v úklidu schémat a identitě měřidel.** Žádný DROP
   public/qgis, přepis identifikací, mazání FK ani změna historických sériových
   čísel není součástí této GIS obnovy.

## Odbavení

- [x] Ověřit obě konfigurace, katalogy a přítomnost rozšíření.
- [x] Porovnat společná data, velké rozsahy a přesné geometrické typy.
- [x] Identifikovat chybějící indexy, triggery, pohledy a FDW.
- [x] Zapsat návrh chránící všechna současná data a nové sloupce.
- [x] Potvrdit rozsah cílené obnovy a zabezpečit návratový bod.
- [x] Připravit konkrétní preflight/rollback/apply migraci a ověřit na kopii.
- [x] Správcem obnovit ogr_fdw v kopii a ověřit soukromé propojení.
- [ ] Vizuálně ověřit mapy a filtry proti pracovní kopii.
- [ ] Provést schválenou produkční obnovu a funkční ověření.

Produkční PGDATABASE, historická PGREPAIRDB a `.env` nebyly změněné.
Samostatná pracovní DB byla následně obnovená a ověřená dle výsledku nácviku.

## Potvrzené fáze nácviku a finálního nasazení

1. Vytvořit pracovní kopii aktuálního `PGDATABASE`; `PGREPAIRDB` zůstává
   pouze zdrojem původních geometrických dat a definic. Produkci neodpojovat.
2. Na pracovní kopii připravit, provést a ověřit opakovatelný postup obnovy
   včetně kontrol ostatních dat, triggerů, FDW a možnosti návratu.
3. Teprve po dokončeném nácviku zastavit produkční zápisy a zachytit čerstvý
   aktuální stav. Opravit jeho novou kopii stejným ověřeným postupem;
   nepoužít starou nácvikovou kopii jako finální zdroj.
4. Po kontrolách řízeně přepnout produkci, zachovat původní databázi jako
   návratový bod a obnovit zápisy. Případné přejmenování databází, oprávnění
   a uzavření spojení pro finální přepnutí připravit předem se správcem.

### Preflight vytvoření pracovní kopie

SELECT-only kontrola z 2026-10-08:

- auditní účet má `CREATEDB`, není superuser;
- není přímým vlastníkem zdrojové databáze;
- ve zdrojové DB bylo osm dalších připojení, která nebyla ukončená;
- plánované jméno `gis_rehearsal_20261008` v době kontroly neexistovalo;
- `pg_dump`, `pg_restore`, `psql` nebyly nalezené v PATH ani prověřených
  obvyklých instalačních adresářích tohoto počítače.

Zdroj za provozu nekopírovat přes CREATE DATABASE ... TEMPLATE a neukončovat
produkční připojení kvůli nácviku. Připravit dump/restore s kompatibilními
PostgreSQL 18 klientskými nástroji a bezpečně uloženým dumpem mimo tracked
artefakty; dump obsahuje provozní data. Před obnovou nové kopie je potřeba
správcovsky připravit potřebné extension objekty, zejména PostGIS 3.6.1.
Při GIS nácviku pak správce zpřístupní také ogr_fdw 1.1 dle kroku 3 výše.
Do zdrojové ani repair DB nic instalovat nebo přepisovat.

Podklad: `artifacts/mereni/gis_rehearsal_preflight_2026_10_08.py/.json`.
Tento počáteční preflight je historický: klientské nástroje, správcovský
bootstrap, dump/restore a GIS obnova pracovní kopie jsou nyní dokončené.
Produkce běží dál; následuje vizuální kontrola a příprava finálního postupu.

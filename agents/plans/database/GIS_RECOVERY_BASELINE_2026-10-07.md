# GIS obnova: výchozí struktura před obnovou geometrie

Datum: 2026-10-07. Stav: aktuální struktura načtena, obnova neprovedena.

Aktualizace 2026-10-08: zdrojová DB je dostupná přes `PGREPAIRDB`.
[Porovnání a konkrétní návrh obnovy](GIS_RECOVERY_COMPARISON_AND_PLAN_2026-10-08.md)
potvrzuje 34 původních geom v evidence a ztrátu FDW i závislých objektů.

Uživatel stahuje zálohu před odstraněním `public`. Zamýšlená obnova má
doplnit původní sloupce `geom` a jejich data do stávajícího `evidence`,
se zachováním nynějších ostatních dat a s PostGIS ve schématu `postgis`.
Rozsah obnovy je zatím návrh; jeho úplnost musí potvrdit porovnání se zálohou.

## Podklad a rozsah

Auditní připojení odpovídá databázi určené kořenovým `.env`. Celý průzkum
běžel v jedné REPEATABLE READ / READ ONLY transakci, s timeoutem dotazu 10 s
a zámku 2 s, následovanou rollbackem. Žádný DDL, zápis dat, volání
aplikačních DB funkcí ani změna oprávnění nebyly provedené.

Lokální podklady:

- `artifacts/mereni/gis_recovery_baseline_2026_10_07.py`;
- `artifacts/mereni/gis_recovery_baseline_2026_10_07.json`.

JSON obsahuje 153 relačních objektů, 1 765 existujících sloupců včetně
typů, nullability, identity a otisků defaultů, 142 odstraněných pozic
sloupců, 1 100 katalogových omezení včetně NOT NULL, 350 indexů,
23 uživatelských triggerů, 9 pohledů, 9 vazeb pohledů, 88 vazeb sekvencí
a 28 aplikačních funkcí. U definic jsou uložené otisky, nikoli provozní
hodnoty nebo těla funkcí. Získané počty řádků se týkají jen `evidence`.
Všechny kroky proběhly bez chyb.

## PostGIS a search_path

PostGIS 3.6.1 je registrovaný v této databázi a jeho objekty jsou umístěné
ve schématu `postgis`. Rozšíření jako celek je databázový objekt;
`SCHEMA postgis` určuje namespace jeho typů, funkcí a dalších objektů.
To upřesňuje uživatelův popis: data v jiných schématech mohou používat
typy rozšíření umístěné zde.
[Dokumentace CREATE EXTENSION](https://www.postgresql.org/docs/18/sql-createextension.html).

Ověřeno:

- `PUBLIC` má `USAGE` na `postgis`, nemá `CREATE`;
- auditní role má `USAGE`, nemá `CREATE` na `postgis`;
- nekvalifikované `geometry`, `ST_AsGeoJSON` a `ST_Transform` se rozliší;
- `public` mezi současnými uživatelskými schématy není.

Skutečné databázové nastavení i efektivní cesta nového připojení jsou:

`dashboard, evidence, postgis, dbo, monitoring, mssql, qgis, revize, web_search`.

`qgis` tedy stále zůstává v cestě. Uživatelův uvedený příkaz má za
`postgis` středník; SQL seznam schémat má být oddělený čárkami, s jedním
středníkem až na konci. Audit nenastavil jinou cestu. Databázový záznam
nastavení platí pro všechny role v této DB; běžící procesy nebyly restartované
ani jejich starší session ověřené.

## Stav evidence

37 tabulek, jeden pohled `v_kontrola_topeni_potrubi`, 395 existujících
sloupců. Žádný `geom` ani sloupec typu geometry/geography/raster.
36 PK, 10 UNIQUE, 43 FK, 9 CHECK; 80 indexů, všechny `btree`.
23 uživatelských triggerů a 28 funkcí jsou ve schématu `evidence`.

| Tabulka | Řádky | Existující sloupce | PK |
|---|---:|---:|---|
| BUDOVY | 30 | 4 | fid |
| DVEŘE | 41 | 9 | fid |
| ELEKTRICKÉ KOTLE | 0 | 14 | chybí |
| HASÍCÍ PŘÍSTROJE | 53 | 11 | fid |
| HRANICE PBŘ | 5 | 3 | fid |
| HYDRANTY | 10 | 11 | fid |
| KAMERY | 48 | 13 | fid |
| KLIMATIZACE | 2 | 14 | fid |
| MAR CPU a převodníky | 0 | 7 | fid |
| MAR SKŘÍNĚ | 2 | 7 | fid |
| MÍSTNOSTI | 114 | 9 | fid |
| OPTICKÉ VANY | 5 | 11 | fid |
| PATRA | 6 | 5 | fid |
| PLYNOVÁ ZAŘÍZENÍ | 9 | 15 | fid |
| RACKY | 25 | 11 | fid |
| RADIÁTORY | 40 | 10 | fid |
| ROZVODOVÉ SKŘÍNĚ | 6 | 7 | fid |
| RYCHLOBĚŽNÉ ROLETY | 2 | 10 | fid |
| SEKČNÍ VRATA | 2 | 9 | fid |
| SPALINOVÉ CESTY | 7 | 7 | fid |
| SWITCHE | 0 | 11 | fid |
| TLAKOVÉ NÁDOBY | 2 | 9 | fid |
| TOPNE_OKRUHY | 6 | 9 | topny_okruh |
| VZT | 1 | 14 | fid |
| VÝTAHY | 2 | 6 | fid |
| ZDROJE_TEPLA | 3 | 6 | zdroj_tepla_id |
| ZDVIHACÍ PLOŠINY | 1 | 11 | fid |
| ZÁVORY | 5 | 6 | fid |
| plynovod | 17 | 9 | fid |
| plynovod GASNET | 79 | 7 | fid |
| plynovodni_potrubi | 47 | 18 | fid |
| plynovodni_uzly | 73 | 12 | fid |
| topeni_potrubi | 230 | 19 | fid |
| topeni_uzly | 232 | 10 | fid |
| vodovod SČVK | 1052 | 8 | fid |
| vodovodni_potrubi | 253 | 24 | fid |
| vodovodni_uzly | 307 | 12 | fid |

35 tabulek má dohromady 106 odstraněných pozic sloupců. `PATRA` a
`ZDROJE_TEPLA` žádnou takovou pozici nemají. Pozice neuchovávají původní
název/typ a mohou zahrnovat starší změny; nelze je všechny označit jako
ztracené `geom`. `geom` se proto nebude přidávat slepě do všech 37 tabulek.
Rozhoduje původní struktura v záloze.

Očekávané evidenční registry `vodoměry`, `plynoměry`, `kalorimetry`,
`elektroměry` ani `manometry` v tomto schématu nejsou. Samotná obnova
sloupců existujících tabulek tento dříve zjištěný nesoulad neřeší.

## Ostatní schémata

| Schéma | Relační objekty | Existující sloupce | Odstraněné pozice |
|---|---:|---:|---:|
| dashboard | 2 | 41 | 0 |
| dbo | 8 | 79 | 0 |
| monitoring | 65 | 916 | 0 |
| qgis | 32 | 273 | 36 |
| revize | 3 | 28 | 0 |
| web_search | 2 | 14 | 0 |
| postgis | 3 | 19 | 0 |
| mssql | 0 | 0 | 0 |

Ve všech 32 tabulkách `qgis` jsou odstraněné pozice a žádná nyní nemá
prostorový sloupec. To je další oblast k porovnání se zálohou; bez ní není
prokázáno, kdy a co bylo odstraněné. V ostatních schématech katalog
neukazuje odstraněné sloupce, ale zcela odstraněné pohledy, indexy nebo
funkce už v aktuálním katalogu dohledat nejdou. Nelze proto zatím potvrdit,
že ostatní schémata zásah nijak neovlivnil.

Počet relací a jména objektů odpovídají předchozímu auditu po ztrátě GIS
dat; tento soulad neprokazuje shodu s databází před incidentem.
`DROP SCHEMA ... CASCADE` může odstranit závislé objekty i v jiných
schématech. Přesný odstraněný příkaz nebyl načten.
[Dokumentace DROP SCHEMA](https://www.postgresql.org/docs/18/sql-dropschema.html).

## Obnova samotného geom zatím není úplný potvrzený rozsah

Čtyři přeživší funkce stále odkazují na `geom`:

- `set_nodes_vodovodni_potrubi`;
- `set_nodes_plynovodni_potrubi`;
- `trg_fill_topeni_potrubi`;
- `sync_vodomer_geom_from_node`.

Z nich má současnou nalezenou triggerovou vazbu pouze první:
`evidence.vodovodni_potrubi.trg_set_nodes`. Ostatní mohou být starší/nepoužívané
funkce nebo mohou mít chybějící vazby; rozhodne záloha. Uložení geometrie
do tabulky s aktivním triggerem může mít další aplikační účinky, proto
ověřit triggerové chování před importem dat, ne pouze existenci sloupce.

Z 29 nakonfigurovaných mapových zdrojů 16 relačních objektů chybí.
Záloha musí určit, které chybějící pohledy, indexy a omezení patří k tomuto
incidentu a které chyběly již dříve. V `evidence` nezůstal žádný GiST index;
počet a přesné definice původních prostorových indexů nyní nelze určit.

## Navazující postup po stažení zálohy

1. Prohlédnout obsah a formát zálohy; původní strukturu/data zpřístupnit
   v odděleném prostředí pro porovnání. Původní `public` neobnovovat slepě
   přes nově instalované produkční PostGIS.
2. Srovnat všechna aplikační schémata: tabulky, sloupce, pohledy, funkce,
   triggery, indexy, omezení. Oddělit doložené ztráty od starších rozdílů.
3. Pro každou obnovovanou geometrii určit přesný typ, SRID, rozměr,
   nullabilitu/default, původní indexy a omezení. Nepředpokládat všude
   `Point` nebo SRID 5514 bez původní definice.
4. Doložit vazbu na současný PK; porovnat chybějící/nové klíče. Obnovovat
   původní hodnotu včetně NULL podle klíče, nikoli pořadí řádků.
   Tabulku bez PK a rozdíly mezi zálohou a současnými daty řešit zvlášť.
5. Připravit konkrétní obnovu se zachováním současných ostatních sloupců,
   prověřeným triggerovým chováním a ověřením na kopii. Rozsah a případné
   obnovy dalších objektů vyhodnotit před produkčním zápisem.
6. Po obnově ověřit hodnoty geometrie proti zdroji, SRID/typ/rozměr,
   NULL/prázdné geometrie, počty/klíče, nezměněné ostatní sloupce,
   prostorové indexy a mapové pohledy/API. Potom navázat schématovým úklidem.

Tento audit neopravuje `search_path`, nevytváří `geom` a neobnovuje žádná data.

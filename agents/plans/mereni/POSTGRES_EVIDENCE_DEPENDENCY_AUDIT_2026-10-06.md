# Provozní PostgreSQL: audit závislostí qgis → evidence

Datum: 2026-10-06

Aktualizace 2026-10-07: tento dokument uchovává snapshot z 2026-10-06.
Nový katalog již potvrzuje PostGIS 3.6.1 ve schématu `postgis` a dostupné
prostorové typy/funkce; jejich absence níže není aktuální závěr. Prostorové
sloupce a nakonfigurované mapové pohledy nadále chybí. Celoprojektové
pravidlo schémat, kontrola `search_path` a plán odstranění `qgis` jsou v
[novém auditu](../database/PROJECT_SCHEMA_AUDIT_2026-10-07.md).

Cíl: uživatelem potvrzená databáze podle kořenového `.env`.
Navazuje na [rozbor schémat](METER_EVIDENCE_SCHEMA_REVIEW_2026-10-06.md)
a [plán identity/výměn](METER_IDENTITY_AND_REPLACEMENT_PLAN.md).

Stav: read-only průzkum dokončen v níže uvedeném rozsahu. Migrace nebyla
spuštěna. Níže je konkrétní návrh postupu s otevřenými podmínkami nasazení.

## Rozsah a důkazy

Připojení bylo sestavené přímo z přiloženého kořenového `.env` přes
`RepositoryEnv` a `URL.create`; proměnné prostředí jeho hodnoty nepřepisují.
Kontrola názvu skutečné databáze proti konfiguraci prošla, bez vypsání
konfiguračních hodnot. Server hlásí PostgreSQL 18.2.

Použité operace: SELECT do katalogů a agregované porovnání tabulek.
Každá transakce byla READ ONLY, po dokončení rollback; timeout dotazu 10 s,
timeout čekání na zámek 2 s. Nebylo spuštěné DDL, změna dat, runtime ensure,
DB funkce s aplikačními účinky nebo externí doručení.

Načtené podklady:

| Oblast | Rozsah |
|---|---:|
| Relační objekty qgis/evidence | 70: 32 qgis, 38 evidence |
| Tabulky s přesným počtem řádků | 69 |
| Sloupce | 668 |
| Katalogová omezení včetně NOT NULL | 221 |
| Indexy | 113 |
| Sekvence a jejich vazby | 70 záznamů |
| Uživatelské triggery | 23 |
| Funkce/procedury v prověřovaném rozsahu | 28 |
| Stejnojmenné dvojice tabulek | 25 |

Všechny auditní kroky prošly bez chyb. Počty pocházejí z postupných
snapshotů; během průzkumu mohou běžet jiné procesy. Nejde o jednu
globální transakci ani úplný audit všech externích klientů.

Podklady: `artifacts/mereni/evidence_dependency_audit_2026_10_06.py` a `.json`.
JSON obsahuje metadata a agregáty, nikoli řádky zařízení, geometrii, obsah
funkcí, hesla nebo connection URL. Těla funkcí byla zkontrolována pouze
v paměti; do výstupu se ukládají názvy referencí a jejich klasifikace.

## 1. Převod skutečných závislostí měření

V celém prověřovaném katalogu bylo nalezeno právě těchto pět FK z
`monitoring` do `qgis.vodoměry`:

| Zdroj | FK | ON UPDATE | ON DELETE | Validované |
|---|---|---|---|---|
| `Mereni_vodomery_vse` | `Mereni_vodomery_vse_identifikace_fkey` | CASCADE | RESTRICT | ano |
| `vodomery_anomaly_profiles` | `vodomery_anomaly_profiles_identifikace_fkey` | NO ACTION | CASCADE | ano |
| `vodomery_expected_zero` | `vodomery_expected_zero_identifikace_fkey` | NO ACTION | CASCADE | ano |
| `vodomery_anomaly_events` | `vodomery_anomaly_events_identifikace_fkey` | NO ACTION | CASCADE | ano |
| `vodomery_alert_rules` | `vodomery_alert_rules_identifikace_fkey` | NO ACTION | CASCADE | ano |

Nebyl nalezen další FK mířící na tabulku v `qgis`, ani pohled s katalogovou
závislostí na tabulce v `qgis`. Mimo databázi mohou zůstat klienti s textovým
SQL; ty katalog nevylučuje.

Pro čistý přesun jmenného prostoru je vhodným kandidátem zachování původní
tabulky a její OID pomocí `ALTER TABLE ... SET SCHEMA evidence`.
FK zachovají odkaz na stejnou tabulku; není nutné vytvořit kopii dat a
převádět je na novou OID. PostgreSQL současně přesouvá příslušné indexy,
omezení a sekvence vlastněné sloupci. Viz
[PostgreSQL 18 ALTER TABLE](https://www.postgresql.org/docs/18/sql-altertable.html).

Tohle je návrh omezeného převodu schématu, nikoli hotové řešení identit,
aktuálnosti registrů nebo chybějících mapových dat.

## 2. Konkrétní kandidáti převodu a kolize

| Zdroj | Navržený cíl k přezkoumání | Řádků | Doplňkové objekty |
|---|---|---:|---|
| `qgis.vodoměry` | `evidence.vodoměry` | 59 | PK index; pět příchozích FK |
| `qgis.plynoměry` | `evidence.plynoměry` | 28 | PK index |
| `qgis.kalorimetry` | `evidence.kalorimetry` | 14 | PK index |
| `qgis.manometry` | `evidence.manometry` | 3 | PK, UNIQUE index, vlastněná sekvence `manometry_id_seq` |

První tři jsou přímo relevantní k aktuálnímu návrhu měřidel. Manometry
jsou související evidenční kontrakt mimo čtyři média výměn; zařazení
jejich přesunu musí být výslovné ve zvoleném rozsahu změny.

Kontrola čtyř tabulek, pěti indexů a jedné sekvence nenašla žádnou
jmennou kolizi v `evidence`. Aktuální auditní role je vlastníkem čtyř
tabulek a má CREATE v cílovém schématu. Před nasazením zopakovat kontroly
pod skutečnou migrační rolí a ověřit přístupové role aplikace/QGIS.

Registry elektroměrů stejného názvu se nenašly ani v `qgis`, ani
v `evidence`; pro ně nelze navrhnout přesun existující tabulky.

## 3. Zásadní souběh s aplikačními ensure helpery

`moduly/mereni/vodomery/database/runtime_schema.py::drop_legacy_identifikace_fk`
odstraňuje identifikační FK pouze při cíli `evidence.vodoměry`.
V současném stavu FK do `qgis` nevybere. Po přesunu původní tabulky do
`evidence` by při příštím spuštění helperu nově podmínku splnily.

Helper má v současném zdroji volající pro všech pět dotčených tabulek:

- import `database/vodomery_db_vse.py`;
- profily `vodomery_prediction.py`;
- eventy `vodomery_events.py`;
- pravidla `database/alerting.py`;
- očekávanou nulu `database/expected_zero.py`.

**Před přesunem je nutné zvolit cílové chování FK a sladit runtime kód.**
Jinak by přesun mohl FK nejprve zachovat a následný běh aplikace je odstranit.
Audit nepovoluje tento vedlejší účinek automaticky. Není správné odstranit
nebo měnit FK jen proto, aby přesun vypadal dokončený.

Při zachování FK je třeba přezkoumat helpery a jejich nové nasazení.
Při záměrném odstranění legacy identifikačních vazeb je potřeba samostatné
rozhodnutí, explicitní migrační DDL a soulad ORM s cílovým stavem.
Tato volba je oddělená od následné migrace na stabilní `fid`/globální identitu.

## 4. Chybějící prostorový kontrakt

Přímé katalogové kontroly v databázi podle `.env` zjistily:

- z rozšíření je registrované pouze `plpgsql`, PostGIS chybí;
- nejsou typy `geometry` ani `geography`;
- nejsou funkce `st_asgeojson` ani `st_transform`;
- v obou schématech chybí prostorové sloupce `geom`/`geometry` i obdobné
  auditované názvy `geog`, `wkt`, `wkb`;
- chybí i `geom` síťových tabulek v `evidence`, nejen registry měřidel.

Modely pěti PostgreSQL měřidlových evidencí přitom deklarují `geom`
a mapové služby používají prostorové funkce. Samotné SET SCHEMA by tento
kontrakt nesplnilo. Přidání prázdného `geom` by neobnovilo chybějící data.
Je potřeba určit původ prostorové části a obnovit ji z doloženého zdroje
nebo připravit věcně přezkoumanou konstrukci z ověřených síťových dat.
Souřadnice se nesmějí domýšlet z textu místnosti nebo názvu zařízení.

Některé modely očekávají i další odlišné sloupce: kalorimetrický PG model
má `zdroj_mereni`, zatímco nalezená tabulka má `plynomer`. Před čtením
celých ORM entit je nutná úplná parita sloupců a typů, nejen názvu schématu.

## 5. Mapové a revizní pohledy

Nakonfigurované `evidence.v_VODOMĚRY` a `evidence.v_PLYNOMĚRY` jsou
aktivní mapové zdroje, ale nejsou přítomné. Chybí celkem 16 nakonfigurovaných
zdrojových objektů map. V celé databázi nebyla nalezena foreign table,
která by jejich nepřítomnost vysvětlovala jako přístup přes FDW.

Repozitářový `scripts/postgres_revize_map_terms_view.sql` navíc vyžaduje
`evidence.v_VODOMĚRY`, `v_PLYNOMĚRY` a `v_KALORIMETRY`. Tyto pohledy
očekávají např. `fid`, geometrii, místnost, aktuální měření a stav cejchu.
Mají jiný kontrakt než jednoduché legacy tabulky `qgis.*`.

Definice chybějících pohledů nelze rekonstruovat pouze přesunem registrů.
Nejprve dohledat jejich skutečné DDL a zdroje dat a ověřit přístup k MSSQL
nebo jinému autorizovanému zdroji aktuálních zařízení. Nezakládat prázdné
pohledy ani nevydávat legacy kopii za nový aktuální registr.

## 6. Stejnojmenné tabulky nelze hromadně sloučit

Mezi `qgis` a `evidence` existuje 25 dvojic stejného názvu. Porovnání
shodně typovaných společných sloupců přes INTERSECT/EXCEPT ALL ukázalo
rozdíly v 15 dvojicích. U dalších se liší i struktura; shoda společné
projekce není důkazem stejnosti celých tabulek nebo jejich významu.

Příklady přesných počtů:

| Tabulka | qgis | evidence | Důvod zachovat oddělený postup |
|---|---:|---:|---|
| `BUDOVY` | 31 | 30 | Obsah není stejný |
| `DVEŘE` | 1 | 41 | Nová evidence má jiný rozsah |
| `MÍSTNOSTI` | 113 | 114 | Společná projekce nemá shodné řádky |
| `RACKY` | 3 | 25 | Evidence má navíc dokumenty/foto |
| `HYDRANTY` | 10 | 10 | Rozdílný obsah i sloupce; stejný počet nestačí |

Nepřesouvat celé schéma `qgis`, nekopírovat plošně data přes `evidence`
a nemařit nové vazby na síťové uzly. Legacy tabulky mimo zvolený rozsah
ponechat pro samostatný audit/archivační rozhodnutí.

## 7. Funkce, triggery a oprava předběžného nálezu

Všechny 23 nalezené uživatelské triggery prověřovaného rozsahu jsou na
tabulkách `evidence` a používají funkce `evidence`. Na čtyřech kandidátních
QGIS registrech nebyl nalezen uživatelský trigger.

`evidence.trg_fill_topeni_potrubi` obsahuje slovo QGIS pouze v komentáři.
Po odstranění komentářů je počet zmínek QGIS a kvalifikovaných odkazů
`qgis.*` nula. Předběžný nález textového výskytu **není** závislostí na
starém schématu a nevyžaduje přepsání funkce.

Nebyly nalezeny event triggery, RLS policies ani vlastnictví tabulek
prověřovaného rozsahu rozšířením. Jediný nalezený evidenční pohled
`v_kontrola_topeni_potrubi` má dvě katalogové závislosti, obě v `evidence`.
Externí klienti a dynamické SQL zůstávají samostatnou kontrolou.

## 8. Návrh migračního postupu k odbavení

### A. Vyjasnit prostorovou a evidenční vrstvu

- [ ] Dohledat původ prostorových dat a chybějících pohledů.
- [ ] Určit fyzické tabulky vs. pohledy nad aktuálními registry; zachovat
  uživatelem požadované schéma `evidence`.
- [ ] Připravit úplné kontrakty sloupců/typů pro ORM, mapy a revize.
- [ ] Rozhodnout cílové zachování nebo odstranění pěti legacy FK a sladit
  runtime helpery před DB změnou.

### B. Připravit a ověřit přesun vybraných objektů

- [ ] Zafixovat přesný rozsah tabulek (manometry mají vlastní rozhodnutí).
- [ ] Připravit explicitní předmigrační snapshot OID, klíčů, indexů,
  vlastněných sekvencí, oprávnění a počtů řádků.
- [ ] Zopakovat kontrolu kolizí a relevantních externích klientů.
- [ ] Připravit transakční DDL pro vybrané původní tabulky, timeouty,
  kontrolu získání potřebných zámků a návratový postup.
- [ ] Ověřit DDL na izolované kopii se stejnou strukturou a autorizovanými daty.

Příklad navrhovaného příkazu, **neprovedený a zatím neúplný nasazovací skript**:

```sql
ALTER TABLE qgis."vodoměry" SET SCHEMA evidence;
```

Požadované postconditions: stejná OID, data a pravidla FK; všech pět
příchozích FK má cíl `evidence.vodoměry`, pokud bylo schváleno jejich
zachování. Ověřit též cílové indexy/sekvence a oprávnění. Žádné přejmenování
identifikací, změny PK nebo historické přiřazení zařízení v této fázi.

### C. Doložit úplnou funkčnost evidence

- [ ] Obnovit doloženou prostorovou vrstvu a validovat SRID/geometrii.
- [ ] Nasadit skutečné evidenční pohledy v pořadí jejich závislostí.
- [ ] Ověřit čtení ORM entit i autorizované mapové/revizní API cesty.
- [ ] Ověřit následný scheduler/import/predikční běh a stabilitu cílových FK.
- [ ] Zaznamenat skutečné nasazení a provedené kontroly.

**Dokončení převodu** znamená shodu DB, ORM a evidenčních/mapových kontraktů,
nikoli pouze odstranění řetězce `qgis` z metadat. Historické serialy,
stabilní identita `fid` a evidence výměn budou navazovat v původním plánu.

## Závěr auditu

Vazby vyžadující převod jsou přesně určené. Překážkou okamžité migrace
je chybějící prostorová/evidenční vrstva a potřeba sladit DDL s runtime
odstraňováním legacy FK. Produkční DB, registry i `.env` zůstaly beze změn.

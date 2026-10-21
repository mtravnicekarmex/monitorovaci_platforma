# Audit závislostí schématu qgis po obnově GIS

Datum: 2026-10-12. Rozsah: pouze čtecí audit skutečné PGDATABASE z kořenového
`.env`. Žádné DDL, změny dat, FK, search_path, konfigurace map ani procesů.

## Závěr

2026-10-12 uživatel zvolil lokální referenční tabulku jako preferovaný směr
náhrady pěti historických FK. Postup je v
[dílčím plánu](VODOMERY_LOCAL_REFERENCE_PLAN.md); čtecí baseline hotový,
databázové změny a konkrétní FK akce zatím neschválené a neprovedené.

**qgis zatím nelze považovat za odpojené testovací schéma.** Pět validovaných
cizích klíčů z provozního `monitoring` stále odkazuje na `qgis."vodoměry"`.
Jejich ne-null odkazy zahrnují 2 999 246 řádků. Schéma je také v databázovém
`search_path`. Mazání není provedeno ani připraveno k provedení.

Uživatel v této relaci potvrdil správné zobrazování map v dashboardu po
dokončené obnově GIS. Tím je potvrzena vizuální kontrola zobrazení; samostatný
podrobný průchod všemi kombinacemi filtrů nebyl zaznamenán. Obnova geometrie
66/66, indexů 9/9, triggerů 4/4 a pohledů 20/20 zůstává dokončená. Scheduler
byl samostatně schváleně spuštěn v 08:42:44 Europe/Prague a tento audit jej
nezastavoval. Odstranění `qgis` je samostatná navazující práce podle DEC-177.

## Prokázané provozní vazby

Všech pět FK používá `identifikace` → `qgis."vodoměry".identifikace`.

| Zdroj v monitoring | Řádky celkem | Řádky s FK hodnotou | Různých navázaných identifikací | ON DELETE |
|---|---:|---:|---:|---|
| Mereni_vodomery_vse | 2 609 706 | 2 609 706 | 58 | RESTRICT |
| vodomery_anomaly_events | 200 535 | 200 535 | 58 | CASCADE |
| vodomery_anomaly_profiles | 189 000 | 189 000 | 58 | CASCADE |
| vodomery_expected_zero | 5 | 5 | 5 | CASCADE |
| vodomery_alert_rules | 7 | 0 | 0 | CASCADE |

`vodomery_alert_rules` má strukturální vazbu i při aktuálně prázdných
hodnotách FK. Jde o vazby na identifikaci místa/registru; samy nedokazují
historickou totožnost fyzického měřidla podle sériového čísla.

`DROP SCHEMA ... CASCADE` by odstranil i závislé FK v `monitoring` a jejich
kontrolu integrity. Není to totéž jako smazání řádků registru: jejich
`ON DELETE CASCADE` může odstranit navázané řádky v příslušných tabulkách.
Žádná z těchto operací nebyla provedena.

Rekurzivní průchod `pg_depend`, doplněný hranami pravidlo → pohled, nenalezl
další externí aplikační objekt nad rámec pěti FK a jejich interních RI triggerů.
Přímý soupis obsahoval 44 kandidátů: 10 hran pro pět FK (sloupec a PK index),
32 vlastních TOAST tabulek a dvě vazby vlastního defaultu `qgis.manometry.id`.
TOAST a vlastní default nejsou další nezávislí provozní konzumenti.

## Rozlišení názvů a runtime helper

Nové připojení běžným aplikačním účtem má:

`dashboard, evidence, postgis, dbo, monitoring, mssql, qgis, revize, web_search`.

`pg_db_role_setting` potvrzuje nastavení přímo na aktuální databázi pro
všechny role; dvě další databázová nastavení obsahují stejnou položku.
Jejich identity ani další konfigurační hodnoty nebyly zveřejněny.

V této cestě se sedm existujících nekvalifikovaných názvů skutečně rozliší
do `qgis`: `PRONÁJEM`, `kalorimetry`, `manometry`, `plynoměry`, `vodoměry`,
`vodovod`, `vodovodní uzávěry`. Toto prokazuje možnost implicitní závislosti,
nikoli skutečné spuštění dotazu na každý z těchto názvů.

`moduly/mereni/vodomery/database/runtime_schema.py:13` obsahuje
`drop_legacy_identifikace_fk()`. Odstraňuje FK do **evidence.vodoměry**,
nikoli do qgis.vodoměry. Je volán z ukládání měření, predikcí, událostí,
expected-zero a alerting cest. Pouhý přesun registru do `evidence` proto
vyžaduje rozhodnutí o FK politice a revizi tohoto helperu: po přesunu by mohl
FK začít odstraňovat. Při auditu nebyl helper importován ani spuštěn.

## Co nyní qgis nepoužívá podle prověřených podkladů

- Všech 29 uložených mapových zdrojů: 28 v `evidence`, jeden v `revize`,
  žádný v `qgis`. Čerstvě obnovené mapové pohledy nemají katalogovou vazbu
  do `qgis`.
- Katalog pohledů/pravidel: žádná incoming ani outgoing vazba pohledu na qgis.
- Uživatelské triggery: žádná vazba tabulka/funkce do qgis. Interní FK
  triggery existují a jsou zachycené výše.
- Textový průchod 779 funkcí/procedur a jejich lokálních `search_path`:
  žádný nalezený odkaz `qgis`; doplňková kontrola nekvalifikovaných sedmi
  názvů ve funkcích mimo PostGIS rovněž bez nálezu.
- Zdrojový průchod Python/SQL/PowerShell/PHP/JSON/JS/TS/BAT nenalezl
  provozní explicitní SQL odkaz `qgis.*` mimo obnovovací/auditní skripty.
  AST kontrola Python literalů našla dva kandidáty nekvalifikovaného
  `kalorimetry`: ruční revize doložila popisek API a HTML/CSS, nikoli SQL.
  Žádná chyba Python AST parsování.
- Třídy s příponou `_QGIS` mají ORM schéma `evidence`; samotný název třídy
  není odkaz do schématu qgis. U měřidlových tabulek je ale rozdíl mezi ORM
  očekáváním a skutečným katalogem (viz inventář bez counterpart níže).
- Výskyty `qgis` v `moduly/apps/qgis_web/config.php:18` a
  `config/app_config.json:9` označují databázového uživatele, nikoli schéma.
  Produkční launcher tento PHP projekt nespouští. Z toho nelze dovozovat
  neexistenci jiné externí instalace tohoto projektu.

Mapa umožňuje dynamické zdroje: `_validate_source_columns()` v
`services/api/services/map_layers.py:441` kontroluje sloupce, ale nemá
allowlist schémat. Současná konfigurace je bez qgis; k zabránění novým
závislostem potřebuje samostatně schválenou změnu validace.

## Inventář a zachování dat

`qgis` obsahuje 32 tabulek (1 918 řádků), 26 sekvencí a 37 indexů; žádný
pohled v tomto schématu. Z 25 stejnojmenných dvojic s `evidence` má 15
rozdílnou společnou neprostorovou projekci. Porovnání používá SHA-256
multiset jednotlivých JSON projekcí, respektuje počet duplicit a ukládá jen
výsledek; není porovnáním celé struktury ani geometrie v různých SRID.
Shodná společná projekce sama neautorizuje odstranění tabulky.

Sedm tabulek nemá stejnojmenný protějšek v evidence:

| Tabulka qgis | Řádky |
|---|---:|
| PRONÁJEM | 113 |
| kalorimetry | 14 |
| manometry | 3 |
| plynoměry | 28 |
| vodoměry | 59 |
| vodovod | 123 |
| vodovodní uzávěry | 101 |

Každá z 32 tabulek potřebuje rozhodnutí zachovat/převést, archivovat nebo
odstranit. Stejný identifikátor ani podobná tabulka v `dbo` nebo `mssql`
automaticky neprokazuje nahraditelnost registru. Geometrie qgis používá
SRID 5514, kdežto stejnojmenné evidence tabulky zpravidla 3857.

## Ověření, podklady a hranice

Hlavní snapshot 08:53:27 Europe/Prague, doplňkový snapshot 08:55:32;
opakovaný opravený soupis sloupců ve v2. Počty navázaných řádků jsou
snapshot a mohou po dalších scheduler cyklech růst.

- Skript: `scripts/database/audit_qgis_dependencies.py`; opakovatelné spuštění
  s novým `--output artifacts/mereni/<novy-nazev>.json`, existující výstup
  se nepřepisuje. Výstup mimo artifacts a ne-JSON je odmítnut před DB přístupem.
- Podklady: `artifacts/mereni/qgis_dependency_audit_2026_10_12_v2.json` a
  `artifacts/mereni/qgis_dependency_supplement_2026_10_12.json`.
- Běžný účet, `default_transaction_read_only=on`, REPEATABLE READ READ ONLY,
  statement_timeout 20 s, lock_timeout 2 s, rollback. Těla funkcí a hodnoty
  tabulek pouze v paměti; výstupy jen katalog a agregáty. Žádný aplikační
  import s ensure/create_all účinky, žádné testovací zápisy.
- Jeden živý snapshot měl 9 ostatních spojení, žádný viditelný dotaz
  obsahující qgis, žádný cizí relační lock qgis a žádný skrytý dotaz.
  To není důkaz nulového dlouhodobého využití: FK mohou qgis používat bez
  textu qgis v dotazu a krátké dotazy nemusí být ve snapshotu zachycené.
- Externí QGIS projekty, ruční SQL, klienti mimo repozitář, libovolné
  dynamické SQL a skutečná cesta existujících poolovaných session zůstávají
  mimo úplný důkaz. Katalogy neprokazují absenci těchto konzumentů.

## Další postup bez implementace

### Kandidát mssql.Zarizeni_vodomery pro FK

Na pokyn uživatele posouzeno read-only 09:44:16 Europe/Prague. Objekt
`mssql."Zarizeni_vodomery"` je PostgreSQL FOREIGN TABLE (relkind=f) přes
`ogr_fdw`, nikoli lokální tabulka. V PostgreSQL nemá PK, UNIQUE ani index.
Přímé FK na tento objekt nejsou podporované: kontrola PostgreSQL připouští
referencovaný objekt pouze typu běžná nebo partitioned table.
Primární technický podklad: [PostgreSQL ATAddForeignKeyConstraint](https://doxygen.postgresql.org/tablecmds_8c.html).

Datové pokrytí naopak vyhovuje: 64 řádků, 64 různých neprázdných
identifikací, žádná duplicitní identifikace; všech 59 klíčů qgis pokryto,
pět dalších. Všech pět monitoring FK tabulek má nula chybějících klíčů
i řádků vůči tomuto zdroji. Vzdálené změny po snapshotu nejsou touto
kontrolou garantované. Podklad:
`artifacts/mereni/qgis_fk_mssql_candidate_20261012.json`.

Možný další návrh je lokální PostgreSQL referenční tabulka se stabilními
identifikacemi a PK/UNIQUE, doplňovaná z tohoto zdroje. FK by mířily na ni;
musí být předem vyřešené pořadí synchronizace vůči importu měření, chování
při nedostupnosti MSSQL a uchování historických klíčů při vyřazení zařízení.
Pouhá synchronizace sama nezaručuje transakční integritu vůči vzdálenému
registru. Není schválená ani vytvořená žádná nová tabulka/synchronizace/FK.

### Upřesnění uživatele a ověření evidence.v_VODOMĚRY

Uživatel potvrdil, že současná logika vodoměrů používá
`evidence."v_VODOMĚRY"`. Následný read-only snapshot 09:21:24 Europe/Prague
ověřil přímé katalogové zdroje tohoto pohledu:
`evidence.vodovodni_uzly`, `mssql."Zarizeni_vodomery"` a
`monitoring.posledni_mereni_vodomery`. Žádný odkaz na qgis.

Pohled má 64 řádků, 64 různých neprázdných identifikací a žádné duplicity
identifikace. Pokrývá všech 59 klíčů qgis.vodoměry a má pět dalších.
Všechna aktuální ne-null identifikace v pěti FK tabulkách mají protějšek
v pohledu: nula chybějících klíčů/řádků. Počty měření mezitím rostly
na 2609808 a událostí na 200555; nejde o nesoulad se starším snapshotem.
Evidence: `artifacts/mereni/qgis_vodomery_view_coverage_20261012.json`.

Tím se upřesňuje první bod níže: nejde o návrh nahradit současnou čtecí
logiku pohledu registrem qgis. Zbývá vyřešit pět historických fyzických FK,
jejich integritní náhradu či vědomé odstranění a případnou archivaci původního
registru. Běžný pohled není přímým cílem PostgreSQL FK; shodné pokrytí klíčů
nenahrazuje rozhodnutí o integritě a historické identitě. Není důvod
automaticky přesouvat qgis.vodoměry do evidence jen kvůli těmto FK.
Žádný přesun, odstranění FK ani změna pohledu nebyly provedené.

1. Nejprve rozhodnout budoucí registr `vodoměry` a zachování jeho identity,
   FK a 58 navázaných identifikací; koordinovat helper odstraňující FK.
2. Rozhodnout osud všech tabulek podle úplného inventáře a datových rozdílů.
3. Prověřit externí konzumenty a připravit přesun potřebných objektů na kopii.
4. Připravit kontrolované odstranění qgis z search_path a zákaz nových
   dynamických zdrojů; změny konfigurace a API vyžadují vlastní schválení.
5. Znovu prokázat odstranění potřebných závislostí a ověřit runtime/mapy;
   teprve poté řešit samostatně schválené odstranění schématu bez CASCADE.

Tento dokument aktualizuje stav po obnově; historické audity z 2026-10-06
a 2026-10-07 se nepřepisují.

## Doplnění 2026-10-14: rozhodnutí o historických tabulkách

Uživatel potvrdil, že `qgis."PRONÁJEM"` byl mezistupeň vývoje nahrazený
současnou logikou pronájmu, a označil zbývajících šest tabulek bez
stejnojmenného protějšku v `evidence` za bezpečně nahrazené. Jde o rozhodnutí
o zachování historických dat, nikoli o nové zjištění automatického převodu.

Čtecí kontrola `PRONÁJEM` z 2026-10-14: 113 řádků; všech 113 má jednoznačnou
shodu s `evidence."MÍSTNOSTI"` podle budovy, patra a označení místnosti,
17 již nemá stejné `mistnost_id`. `plocha` se liší u všech 113 a `nájemce`
u 21. Repozitář ani databázové triggery/funkce neodhalily průběžnou plnicí
pipeline pro historickou tabulku. Současná dashboardová mapa pronájmu čte
`evidence."MÍSTNOSTI"`. Případného externího klienta tím nelze vyloučit.

Před odstraněním schématu uživatel požaduje čerstvou ověřenou zálohu celé
`PGDATABASE`. Způsob zálohování a týdenní automatizace se teprve posuzují.
Tento doplněk nemění historický stav FK a `search_path` z 2026-10-12;
jejich aktuální stav se musí před odstraněním znovu ověřit. Žádná záloha,
změna schématu ani řízení scheduleru zde nebyly provedeny.

## Doplnění 2026-10-14: čerstvá kontrola před odstraněním

Read-only audit `artifacts/mereni/qgis_dependency_audit_2026_10_14_pre_removal.json`
proběhl po vytvoření a ověření dvojité zálohy `before_qgis`. V aktuální
`PGDATABASE` našel 32 tabulek qgis, nula FK směřujících do nebo ze schématu,
nula závislých pohledů, uživatelských triggerů, funkčních textových odkazů,
aktivních mapových zdrojů a cizích relačních locků. Z 34 přímých katalogových
vazeb tvoří 32 vlastní TOAST tabulky a dvě vlastní výchozí hodnoty; žádná
nepředstavuje externí aplikační objekt. Zdrojové odkazy označené jako
`qgis.*` jsou v migračních, kontrolních a testovacích souborech vodoměrů,
nikoli v běžné runtime cestě aplikace.

Tři databázová nastavení `search_path` stále obsahují `qgis`; jedno platí
pro aktuální `PGDATABASE` a dvě pro jiné databáze. Efektivní cesta současného
připojení proto stále obsahuje qgis a sedm nekvalifikovaných názvů se do něj
rozlišuje. Před odstraněním aktualizovat jen nastavení příslušné k
`PGDATABASE`, ověřit nové aplikační relace a dostupnost map; cizí databázová
nastavení neposuzovat jako součást této změny. Audit sám nemůže vyloučit
externí QGIS projekty ani libovolné dynamické SQL. K odstranění schématu
zatím nedošlo. Pokud bude servisní okno později, pořídit v něm další čerstvou
zálohu `before_qgis` bezprostředně před DDL.

### Krok `search_path` připraven 2026-10-14

Nový read-only preflight potvrdil přesnou hodnotu databázového nastavení
`dashboard, evidence, postgis, dbo, monitoring, mssql, qgis, revize, web_search`
pro všechny role v aktuální `PGDATABASE`. Dvě další databáze mají stejnou
hodnotu; zásah proto musí kontrolovat identitu databáze, nikoli jen obsah
`search_path`. Aplikační role není vlastníkem databáze, členem vlastníkovy
role ani superuživatelem. Má sice `CREATEDB`, ale tato pravomoc ke změně
nastavení cizí databáze nestačí. PostgreSQL `ALTER DATABASE ... SET`
vyžaduje vlastníka databáze nebo superuživatele.

Izolované `SET LOCAL search_path` potvrdilo očekávané pořadí schémat bez qgis
a snížilo počet nekvalifikovaných názvů tabulek, které se vyhodnocují do
qgis, ze sedmi na nulu. Trvalé nastavení změněno nebylo. Pro oprávněného
operátora jsou připraveny identitou a původní hodnotou hlídané soubory
`artifacts/mereni/qgis_search_path_apply_20261014.sql` a
`artifacts/mereni/qgis_search_path_rollback_20261014.sql`. Spouštět pouze
apply soubor připojený do `PGDATABASE` jako vlastník či superuživatel, se
zastavením při první chybě. Úspěch znamená `expected_catalog_setting_present`
rovno `true`; následně je třeba ověřit nové připojení a běh aplikace.
Tato operace nemaže schéma qgis ani nemění dvě ostatní databáze.
Oba vygenerované SQL soubory byly prověřeny v nově vytvořené izolované
databázi vlastněné aplikační rolí: apply, nová relace, rollback i další nová
relace splnily očekávané kontroly. Testovací databáze byla poté odstraněna.

### Ověření po změně `search_path` 2026-10-14

Operátor spustil hlídaný SQL blok jako superuživatel v `PGDATABASE` a uvedl
`expected_catalog_setting_present=true`. Následné nezávislé nové připojení
aplikační rolí potvrdilo katalogovou hodnotu
`dashboard, evidence, postgis, dbo, monitoring, mssql, revize, web_search`
a stejný seznam účinných schémat bez qgis. Počet nekvalifikovaných názvů
tabulek vyhodnocených do qgis klesl ze sedmi na nulu. Dvě ostatní databáze
si ponechaly původní nastavení s qgis. Běžící API na portu 8000 odpovědělo
`/health/live` i `/health/ready` HTTP 200; dashboard na portu 8001 odpověděl
`/_stcore/health` HTTP 200. Služby nebyly restartovány, takže existující
poolovaná DB spojení mohou do svého obnovení držet starou cestu. Schéma qgis
nebylo odstraněno ani změněno. Další krok vyžaduje nový kontrolní bod před
samostatným DDL odstraněním schématu.

### Závěrečná brána před odstraněním 2026-10-14

Čerstvý read-only audit
`artifacts/mereni/qgis_dependency_audit_2026_10_14_final_gate.json`
potvrdil 32 tabulek, nula FK, závislých pohledů, uživatelských triggerů,
funkčních textových odkazů, aktivních mapových zdrojů i zámků na relacích
qgis. Katalog ukazuje jen 32 vlastních TOAST vazeb a dvě vlastní výchozí
hodnoty. Aktuální databáze už nemá qgis v účinném `search_path`; dvě jiné
databáze své starší nastavení stále mají. Schéma vlastní aplikační DB role;
v qgis je také 26 vlastněných sekvencí a 37 indexů, bez rozšíření a funkcí.
V okamžiku kontroly nebylo žádné připojení rolí qgis ani se jménem aplikace
obsahujícím qgis. To není důkaz, že neexistuje externí QGIS projekt nebo
klient, který se připojuje jen občas.

Další samostatný běh `before_qgis` vytvořil 346 347 138 bajtů velký archiv
ve dvou umístěních. Nezávislá kontrola potvrdila shodné manifesty, velikosti
a SHA-256, bez částečných souborů. TOC nejnovějšího archivu obsahuje všech
32 definic qgis tabulek i 32 odpovídajících položek TABLE DATA.
API live/ready a dashboard health po záloze odpověděly HTTP 200.

Zdrojový strom obsahuje starší `moduly/apps/qgis_web` s přímým DB připojením
a SQL vrstvami. Není směrován aktuálním Caddyfile a na tomto počítači nebyla
zjištěna běžící služba IIS; jeho případné nasazení jinde ani externí QGIS
projekty však lokální kontrola neumí vyloučit. V této části jsou také
natvrdo uložené DB přihlašovací údaje, které je třeba řešit odděleně bez
jejich publikace v provozních výstupech.

Pro samostatně schválené odstranění je připraven pouze kandidátní soubor
`artifacts/mereni/qgis_schema_drop_candidate_20261014.sql`: hlídá databázi,
aktuální inventář tabulek, search_path, rozšíření a cizí zámky; v jedné
transakci explicitně maže 32 tabulek s `RESTRICT` a nakonec schéma také s
`RESTRICT`. Nepoužívá `CASCADE`, při chybě se má celá transakce vrátit.
Soubor dosud nebyl spuštěn. Před jeho případným spuštěním je nutné potvrdit,
že externí klienti nepotřebují objekty qgis, a při delším odstupu zopakovat
čerstvou zálohu i audit.

### Schéma qgis odstraněno 2026-10-14

Uživatel výslovně schválil připravený postup. Opakovaný read-only audit
`artifacts/mereni/qgis_dependency_audit_2026_10_14_approved_drop_gate.json`
potvrdil nezměněný inventář 32 tabulek a nulové FK, závislé pohledy,
uživatelské triggery, aktivní mapové zdroje a zámky qgis. Bezprostředně
před DDL vznikl další `before_qgis` archiv o velikosti 346 551 852 bajtů.
Obě kopie prošly nezávislou kontrolou manifestu, velikosti a SHA-256;
TOC obsahoval všech 32 definic qgis tabulek a 32 položek TABLE DATA.

Schválený soubor `artifacts/mereni/qgis_schema_drop_candidate_20261014.sql`
byl proveden proti `PGDATABASE` jako vlastník schématu. V jedné transakci
proběhlo 32 explicitních `DROP TABLE ... RESTRICT` a závěrečné
`DROP SCHEMA qgis RESTRICT`, bez `CASCADE`. Výstup ověřil
`qgis_schema_absent=true`; nová nezávislá relace potvrdila absenci schématu,
čistý `search_path` a zachování dvou qgis nastavení v jiných databázích.
Následný audit
`artifacts/mereni/qgis_dependency_audit_2026_10_14_after_drop.json`
vykázal nula qgis relací, katalogových závislostí, FK, pohledů, triggerů,
mapových zdrojů a chyb.

Kontrolní čtení po DDL potvrdilo pohled `evidence."v_VODOMĚRY"` se 64 řádky,
`evidence."MÍSTNOSTI"` se 114 řádky a pět monitoring FK na
`evidence.vodomery_identifikace`. API `/health/live` a `/health/ready` i
dashboard `/_stcore/health` odpověděly HTTP 200; posluchače portů 8000,
8001 a 2019 zůstaly dostupné. Scheduler ani služby se při tomto kroku
nezastavovaly ani nerestartovaly. Lokální kontroly nevylučují dosud
nepozorovaného externího klienta. Staré přihlašovací údaje v PHP mapové
části zůstávají samostatným bezpečnostním nálezem.
Historický soubor `06_rollback_after_switch.sql`, který umí generovat
`moduly/mereni/vodomery/reference_plan.py`, odkazuje na odstraněné
`qgis."vodoměry"` a po této změně není použitelnou produkční cestou zpět.
Případná obnova starých objektů patří nejprve do izolované databáze ze
zachovaného archivu a vyžaduje samostatný migrační plán.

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

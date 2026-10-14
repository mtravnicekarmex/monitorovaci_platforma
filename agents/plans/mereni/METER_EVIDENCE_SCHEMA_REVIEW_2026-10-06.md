# Prověření schémat evidence a qgis pro měřidla

Datum: 2026-10-06

Aktualizace 2026-10-07: PostGIS 3.6.1 je nyní prokázaně nainstalované ve
schématu `postgis`; dřívější nález jeho absence je historický snapshot.
Aktuální stav a širší schématová politika jsou v
[celoprojektovém auditu](../database/PROJECT_SCHEMA_AUDIT_2026-10-07.md).

Navazuje na [audit identity](METER_IDENTITY_AUDIT_2026-10-06.md).

## Požadovaný stav

Uživatel potvrdil, že PostgreSQL evidenční zdroje mají být ve schématu
`evidence`. Návrh stabilní identity a výměn nemá vracet aplikaci na `qgis`.
Měření a plánovaná evidence výměn zůstávají v doméně `monitoring`;
samostatné MSSQL registry jsou další zdroj s vlastním migračním kontraktem.

## Co bylo nově ověřeno

Přímé read-only katalogové dotazy používají stejné sestavení připojení
jako aplikace v `core/db/connect.py`.

- AutoConfig vybral kořenový projektový `.env`.
- `HOST`, `PGPORT`, `PGDATABASE`, `USER`, `PASSWORD` v auditním procesu
  nebyly přepsány proměnnými prostředí.
- Vyhodnocené hodnoty souhlasí s kořenovým `.env` a rozparsovanou engine URL.
- `current_database()` odpovídá databázi z tohoto `.env`.
- Engine nemá `schema_translate_map`.
- Auditní role má USAGE obou schémat a SELECT nalezených tabulek.
- Katalog `pg_class` a přímé `to_regclass()` potvrdily skutečné umístění
  objektů. Nejde jen o výsledek SQLAlchemy inspectoru nebo chybu velikosti písmen.

Přihlašovací údaje, adresy ani hodnoty konfigurace nejsou v podkladech
vypsané. Propojení na prostředí **běžícího API/scheduleru** dosud není
prokázané: provozní proces může mít vlastní prostředí, checkout nebo
jiné připojení. Shoda auditního procesu s `.env` sama toto nedokazuje.

## Rozlišení fyzických tabulek, ORM a mapových pohledů

| Vrstva | Požadovaný/nakonfigurovaný objekt | Výsledek v auditním připojení |
|---|---|---|
| ORM vodoměrů | `evidence.vodoměry` | Nenalezen; tabulka existuje v `qgis` |
| ORM plynoměrů | `evidence.plynoměry` | Nenalezen; tabulka existuje v `qgis` |
| ORM kalorimetrů | `evidence.kalorimetry` | Nenalezen; tabulka existuje v `qgis` |
| ORM elektroměrů | `evidence.elektroměry` | Nenalezen; stejnojmenný registr nenalezen ani v `qgis` |
| Aktivní uložená mapová konfigurace | `evidence.v_VODOMĚRY` | Nenalezen |
| Aktivní uložená mapová konfigurace | `evidence.v_PLYNOMĚRY` | Nenalezen |
| Síťové uzly | `evidence.vodovodni_uzly`, `plynovodni_uzly`, `topeni_uzly` | Existují |

`evidence.vodoměry` a `evidence.v_VODOMĚRY` jsou dva různé kontrakty.
Nesmí se bez kontroly zaměnit registr zařízení za mapový/evidenční pohled.
Všechny uložené mapové zdroje míří do `evidence` nebo `revize`, žádný do
`qgis`. V auditním připojení se nenalezlo 16 nakonfigurovaných zdrojových
objektů map celkem. To rozšiřuje otázku shody prostředí za samotné měřidlo;
není to samo o sobě důkaz aktuálního výpadku provozního dashboardu.

## Skutečné vazby a proč může ORM rozdíl dosud tolerovat

Pět PostgreSQL FK bylo ověřeno přímo přes OID cílové tabulky:

1. `monitoring.Mereni_vodomery_vse -> qgis.vodoměry`.
2. `monitoring.vodomery_anomaly_profiles -> qgis.vodoměry`.
3. `monitoring.vodomery_expected_zero -> qgis.vodoměry`.
4. `monitoring.vodomery_anomaly_events -> qgis.vodoměry`.
5. `monitoring.vodomery_alert_rules -> qgis.vodoměry`.

FK není přesměrován tím, že ORM změní text schématu nebo že se změní
`search_path`. Vazba je databázová a musí být řešena explicitní migrací.

Zdrojové třídy `*_Zarizeni_QGIS` deklarují `evidence`. Textový průzkum
nenašel jejich přímé použití v dotazech mimo modely; vodoměrný model má
navíc ORM relationship `zarizeni`. Běžné seznamy a detaily zařízení
čtou MSSQL registry. Čtení samotných normalizovaných měření nemusí
načíst jejich ORM relationship a neověřuje existenci cílového evidenčního
registru. To je vysvětlení, jak může rozpor přetrvávat; nebyl proveden
výkonový ani kompletní runtime důkaz všech aplikačních cest.

`ensure_destination_table()` ověřuje existenci měřicí tabulky, ale
samotné checkfirst/create neznamená přesměrování už existujících FK.
Vodoměrný helper `drop_legacy_identifikace_fk()` navíc hledá cílové
schéma `evidence`, takže skutečné legacy FK do `qgis` nevybere.
Žádný z těchto helperů nebyl při auditu spuštěn.

Mapová služba naproti tomu používá PostgreSQL a schéma/tabulku podle
konfigurace. Uložené mapové nastavení tedy nelze vysvětlit prostým čtením
MSSQL místo PostgreSQL.

## Další nalezené závislosti

V katalogu nebyl nalezen pohled závislý na tabulkách `qgis` přes
`pg_rewrite/pg_depend`. Textová kontrola funkcí ale našla
`evidence.trg_fill_topeni_potrubi` s textovou zmínkou QGIS. Následný
podrobný audit 2026-10-06 potvrdil, že je pouze v komentáři a není odkazem
na schéma `qgis`; funkce kvůli této zmínce nevyžaduje změnu.
Textově skládané SQL, externí QGIS projekty nebo klienty nelze tímto
katalogovým průzkumem vyčerpávajícím způsobem vyloučit.

Schémata `qgis` a `evidence` současně obsahují i jiné evidenční objekty.
Proto není vhodnou opravou globální přejmenování schématu nebo plošný přesun
všech tabulek; nejprve určit kontrakt a původ dat každého dotčeného objektu.

## Postup dalšího řešení

1. Potvrdit, zda provozní API/scheduler používá právě kontrolovaný DB cíl.
   Porovnat v provozním DB klientu existenci stejných objektů, bez sdílení
   přihlašovacích údajů. Případný jiný cíl auditovat samostatně.
2. Vyjasnit, zda `evidence.v_*` byly vytvořené v jiném prostředí, zda jejich
   migrace nebyla dokončená, nebo zda je aktuální databáze po obnově.
   Tyto možnosti jsou hypotézy, nikoli dosud zjištěná příčina.
3. Určit cílový evidenční kontrakt: fyzický registr, pohled nad zdrojem,
   nebo vazba na síťové uzly. Zohlednit současné MSSQL `fid` a aktuálnost
   dat; nezkopírovat staré QGIS registry automaticky do nové evidence.
4. Teprve po shodě prostředí a kontraktu připravit konkrétní migrační
   seznam objektů, FK, mapových pohledů a paritních kontrol.
5. Obnovit/migrovat cílové objekty a vazby v samostatně přezkoumaném kroku.

Žádná oprava DB nebo aplikace zatím nebyla provedena. Směr `evidence`
je zachovaný; otevřená je příčina a rozsah skutečné nesrovnalosti.

## Podklady

- `artifacts/mereni/schema_origin_checks_2026_10_06.py`
- `artifacts/mereni/schema_origin_checks_2026_10_06.json`
- `core/db/connect.py`
- `services/api/services/device_map.py`
- `services/api/services/map_layers.py`
- `moduly/mereni/vodomery/database/runtime_schema.py`

## Navazující provozní audit

Na 2026-10-06 uživatel výslovně určil přiložený kořenový `.env` jako
konfiguraci provozní databáze k důkladnému auditu. Tento cíl byl znovu
načten přímo z konfigurace a zpracován v
[provozním auditu a migračním návrhu](POSTGRES_EVIDENCE_DEPENDENCY_AUDIT_2026-10-06.md).
Nejde už o otevřenou otázku, kterou databázi auditovat; případné rozdíly
prostředí již běžících procesů budou součástí kontroly nasazení.

Podrobný průzkum navíc zjistil chybějící PostGIS/prostorové sloupce,
rozdíly 15 z 25 dvojic tabulek a souběh přesunu FK s runtime helpery.
Dosavadní tabulky nebyly přesunuty ani opravovány.

# Audit schémat řízení a dashboardu

Datum: 2026-10-07. Stav: read-only audit; náprava a odstranění `qgis` zatím neprovedeny.

Před obnovou ze zálohy byl doplněný
[podrobný soupis struktury a klíčů](GIS_RECOVERY_BASELINE_2026-10-07.md).
Rozsah obnovy `geom` zůstává podmíněný porovnáním původní struktury,
indexů, pohledů a ostatních schémat se zálohou.

## Závěr a pravidlo

Aplikační data tohoto projektu patří pouze do schémat `dashboard`, `dbo`,
`evidence`, `monitoring`, `mssql`, `revize`, `web_search`. Uživatelské
`evodence` je v kontextu předchozí domluvy interpretováno jako `evidence`.
`qgis` je určené k odstranění; žádná nová aplikační závislost do něj nepatří.

Současný stav toto pravidlo ještě nesplňuje. Nestačí zkontrolovat názvy v ORM:
existují skutečné FK do `qgis`, `qgis` v efektivním `search_path` a dynamické
mapové zdroje bez omezení schématu. Přítomnost povolených schémat neprokazuje
správnost jejich obsahu ani úplnost potřebných tabulek a pohledů.

PostgreSQL katalogy a infrastruktura rozšíření mají jiný účel než aplikační
data. Nalezené `postgis` obsahuje instalované rozšíření PostGIS, nikoli další
aplikační evidenci. Nesmí se odstranit jen proto, že není v seznamu sedmi
datových schémat. Zpřístupnění jeho typů a funkcí je součástí prostorového
kontraktu, nikoli povolení libovolných mapových zdrojů v tomto schématu.

## Ověřený rozsah

Připojení je sestavené přímo z uživatelem určeného kořenového `.env`, bez
výpisu hodnot a bez změny konfigurace. PostgreSQL dotazy běžely v READ ONLY
transakcích s timeouty a rollbackem. MSSQL operace byly katalogové SELECT;
nastavený timeout nezměnil aplikační data. Nebyly spuštěné aplikační ensure
funkce, migrace ani scheduler.

- Zdrojová kontrola: Python AST a kvalifikované relační odkazy v SQL v
  `core`, `services`, `moduly`, `scripts`, `app`, `local_monitoring_agents`
  a `monitoring_agent`; 486 kandidátních odkazů, žádná chyba parsování.
- PostgreSQL: 9 schémat, 153 relačních objektů, 68 FK, 9 vazeb pohledů,
  23 uživatelských triggerů, 88 vazeb vlastněných sekvencí, 29 skupin
  mapových zdrojů. Kontrola prefixů v 804 funkcích: 28 v `evidence`,
  776 v infrastruktuře `postgis`.
- MSSQL: 31 relačních objektů, 2 FK, 30 výrazových závislostí, žádná synonyma.
- Lokální skript a metadata:
  `artifacts/mereni/schema_policy_audit_2026_10_07.py` a sousední JSON.
  Artefakt neobsahuje hesla, těla DB funkcí ani provozní řádky zařízení.

Statická kontrola nevykonává všechny větve aplikace. Dynamicky sestavené SQL,
nekvalifikované názvy, skutečně běžící procesy a externí klienti vyžadují
další ověření. Prefixové kandidáty mimo seznam tvoří aliasy, pseudorecordy
`NEW`/`EXCLUDED`, CSS a dokumentační názvy souborů; nejsou důkazem jiného
datového schématu. Nebyl nalezen přímý kvalifikovaný SQL odkaz na `qgis`
v prověřovaných aplikačních zdrojích. Názvy tříd s příponou QGIS samy
neprokazují databázovou závislost.

## Konkrétní nálezy

| Schéma PostgreSQL | Relační objekty | Význam |
|---|---:|---|
| dashboard | 2 | povolené |
| dbo | 8 | povolené |
| evidence | 38 | povolené, neúplný očekávaný kontrakt |
| monitoring | 65 | povolené, pět FK do qgis |
| mssql | 0 | schéma existuje, žádný relační objekt v tomto soupisu |
| revize | 3 | povolené |
| web_search | 2 | povolené |
| qgis | 32 | historické tabulky, nutné rozhodnout zachování dat |
| postgis | 3 | objekty rozšíření: spatial_ref_sys a dva katalogové pohledy |

### 1. FK a data brání odstranění qgis

Na `qgis.vodoměry` odkazují z `monitoring`:

- `Mereni_vodomery_vse`;
- `vodomery_anomaly_profiles`;
- `vodomery_expected_zero`;
- `vodomery_anomaly_events`;
- `vodomery_alert_rules`.

V načtených vazbách pohledů ani uživatelských triggerů nebyla nalezena vazba
do `qgis`. Vlastněné sekvence nemají vazbu napříč schématy. Textová kontrola
28 funkcí `evidence` po odstranění komentářů nezjistila prefix `qgis`;
nejde o úplný důkaz pro libovolné dynamické SQL.

Předchozí porovnání 25 stejnojmenných tabulek `qgis`/`evidence` zjistilo
15 rozdílných společných datových projekcí. Není možné bez posouzení
přesunout všechny tabulky, přepsat `evidence` nebo smazat duplicity.
Sedm tabulek `qgis` navíc nemá stejnojmenný protějšek v `evidence`.
Všech 32 tabulek potřebuje evidované rozhodnutí: zachovat/převést, archivovat,
nebo odstranit. Rozdíly sériových čísel a historické identity měřidel se
posuzují jednotlivě; nevyplněné `node_id` zůstává vědomým přechodovým stavem.

Převod původního objektu `vodoměry` do `evidence` musí být koordinovaný s
runtime helpery `drop_legacy_identifikace_fk`: po přesunu by začaly uvedené
FK nacházet a odstraňovat. Nejdříve rozhodnout cílové chování těchto vazeb.
Podrobnosti a datové rozdíly jsou v
[měřidlovém auditu](../mereni/POSTGRES_EVIDENCE_DEPENDENCY_AUDIT_2026-10-06.md).

### 2. search_path zahrnuje qgis

Efektivní cesta auditního připojení:

`dashboard, evidence, postgis, dbo, monitoring, mssql, qgis, revize, web_search`.

Nekvalifikovaný název tak může podle dostupných objektů skončit v `qgis`.
Po nápravě odstranit tuto položku z příslušného nastavení role/databáze a
ověřit nové připojení i skutečné aplikační procesy. Před změnou prověřit
nekvalifikované dotazy a kolize názvů; pouhá změna cesty nenahradí migraci.

### 3. Dynamické mapové zdroje nejsou omezené

Uložené zdroje `dashboard.Map_Layers` jsou nyní jen v `evidence` a `revize`.
Celkem 16 nakonfigurovaných a mapově aktivních zdrojů neexistuje, včetně
`evidence.v_VODOMĚRY`, `evidence.v_PLYNOMĚRY` a
`revize.v_mapa_terminy_zarizeni`.

`services/api/services/map_layers.py::_validate_source_columns` kontroluje
existenci a sloupce, nikoli příslušnost schématu do povoleného seznamu.
`device_map.py` následně používá schéma z konfigurace. Quoting identifikátorů
řeší syntaxi SQL; nezajišťuje architektonické omezení zdrojů.

Navržená náprava: sdílená politika datových schémat, validace při vytváření
a úpravě konfigurací a také při čtení/použití již uložených konfigurací.
Neplatný zdroj musí mít konkrétní viditelnou chybu. Nenahrazovat chybějící
pohled automatickým fallbackem do `qgis`.

### 4. Dashboardová kontrola není audit závislostí

`services/api/services/system_health.py::EXPECTED_POSTGRES_SCHEMAS` má
šest schémat; proti uživatelskému pravidlu chybí `mssql`.
Dotaz ověřuje přítomnost vybraných schémat a počty tabulek, nikoli
nepovolené FK, mapové zdroje nebo rozlišení objektů přes `search_path`.
Zelený výsledek současné kontroly proto není důkazem splnění pravidla.

### 5. Aktuální prostorový stav se liší od snapshotu 2026-10-06

Nový katalog potvrzuje **PostGIS 3.6.1 ve schématu `postgis`**. Typ
`geometry` i `ST_Transform` jsou dostupné kvalifikovaně a díky aktuálnímu
`search_path` také nekvalifikovaně. Všechny tři relační objekty `postgis`
jsou členy rozšíření.

Uložený audit z 2026-10-06 zaznamenal pouze `plpgsql`, bez prostorových typů
a funkcí. Uživatel 2026-10-07 vysvětlil, že při úklidu odstranil schéma
`public`, v němž bylo původně instalované PostGIS. Podle jeho popisu tím
zmizela GIS data napříč databází; nyní obnovuje data a PostGIS nově
nainstaloval do samostatného schématu `postgis`. Přesný příkaz odstranění
ani úplný rozsah ztráty nebyly tímto auditem ověřené. Nový nález nahrazuje
starý závěr pro aktuální stav. **Není nyní potřeba navrhovat instalaci PostGIS.**
Stále nebyl nalezen prostorový sloupec v tabulkách `qgis`, `evidence` ani
`revize`. Chybějící geometrie a mapové pohledy zůstávají samostatný problém.

### 6. MSSQL vyžaduje rozlišení schématu a databáze

Všechny nalezené uživatelské relační objekty a oba FK jsou v `dbo`.
Z 30 výrazových závislostí je 29 rozlišených do `dbo`; jedna vazba
`dbo.PosledniMereni` na nekvalifikované `Mista_Elektro` nemá rozlišený
`referenced_id` a zůstává otevřená.

Část definic obsahuje explicitní jméno databáze, ale všechna tato jména
odpovídají aktuální databázi; žádný nalezený odkaz nevede na jinou databázi
nebo server. Samotný tříčástný název tedy není prokázaná externí závislost.
Schéma `mssql` v PostgreSQL není totéž co engine SQL Server.

## Postup odbavení

- [x] Zapsat cílový seznam a rozšířit audit za hranice měřidel.
- [x] Načíst katalogové závislosti obou DB a uložené mapové konfigurace.
- [x] Ověřit aktuální umístění PostGIS a aktualizovat dřívější závěr.
- [ ] Po uživatelem prováděné obnově ověřit prostorové sloupce, geometrie,
  SRID a závislé pohledy/funkce proti podkladům před odstraněním `public`.
  Dosavadní audit popisuje stav po ztrátě GIS dat, nikoli úplný původní stav.
  Převod schémat a odstranění `qgis` zařadit až po této kontrole obnovy.
- [ ] Prověřit nekvalifikované/dynamické SQL a identitu běžících služeb;
  rozlišit projektové konzumenty od externích klientů.
- [ ] Rozhodnout zachování dat u všech 32 tabulek `qgis`, včetně 25 dvojic.
- [ ] Rozhodnout FK politiku měřidel a koordinovat runtime helpery.
- [ ] Připravit společnou validaci schémat a opravit kontrolu dashboardu;
  změnu API chování doprovodit aktualizací `agents/API.MD` a odpovídajícími
  autorizačními/regresními kontrolami podle projektového kontraktu.
- [ ] Připravit konkrétní migraci do `evidence`, obnovu mapových pohledů
  a doložených geometrických dat; ověřit na izolované kopii včetně rollbacku.
- [ ] Po schváleném nasazení ověřit počty, klíče, datové rozdíly, FK,
  scheduler, API, dashboard a nové `search_path` bez `qgis`.
- [ ] Před odstraněním doložit nulové potřebné závislosti, dokončená datová
  rozhodnutí a ověřitelnou zálohu/obnovu. Mazání nepřipravovat přes CASCADE.

Odstranění `qgis` ani databázové změny nejsou tímto auditem provedené.

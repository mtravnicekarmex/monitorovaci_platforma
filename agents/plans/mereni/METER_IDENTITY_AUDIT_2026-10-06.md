# Audit identity měřidel a závislostí na identifikaci

Datum: 2026-10-06

Navazuje na [implementační plán](METER_IDENTITY_AND_REPLACEMENT_PLAN.md), krok 1.

Stav: dokončená první mapa zdrojových závislostí a databázový průzkum.
Rozpory jsou zaznamenané; historická přiřazení a návrh migrace nejsou uzavřené.

## Rozsah a způsob ověření

Audit využil současný checkout a MSSQL/PostgreSQL připojení podle
`core/db/connect.py` v projektovém interpreteru. Závěry o skutečném schématu
platí pro tyto kontrolované databáze, nikoli automaticky pro jinou stanici
či jiné prostředí. Shodu tohoto připojení s cílem budoucího nasazení je
potřeba potvrdit před přípravou produkčního DDL.

- Čtení systémových katalogů, PK/FK, unikátních klíčů a indexů.
- PostgreSQL transakce byly `READ ONLY`, s limitem dotazu 10 s a čekání na
  zámek 2 s. MSSQL používal pouze SELECT/katalogová čtení, timeout dotazu
  10 s, čekání na zámek 2 s a rollback po čtení.
- Žádné DDL, úpravy měření, registry, importy ani runtime schema helpers
  nebyly spuštěny. Nebyly měněny procesy nebo odesílány zprávy.
- Výstupy obsahují schéma a agregáty; nezveřejňují jednotlivá měření,
  seznamy zařízení, příjemce, přihlašovací údaje ani connection URL.
- Snapshoty nejsou jednou společnou transakcí přes obě DB; počty odpovídají
  době čtení a měření může mezitím přibývat.

Lokální podklady pod `artifacts/mereni/`:

- `identity_audit_2026_10_06.json`: katalog a agregované datové kontroly.
- `identity_audit_2026_10_06.py`: katalog a základní agregáty registrů.
- `identity_data_checks_2026_10_06.py`: návaznost měření a uzlů.
- `identity_quality_checks_2026_10_06.py`: kvalita sériových čísel a existující `fid`.
- `identity_source_files_2026_10_06.txt`: soubory nalezené textovým průzkumem;
  jde o širší vyhledávací index, ne o důkaz, že každý soubor vyžaduje migraci.

Skripty jsou podklady této relace, nikoli provozní migrační nástroje.
Základní katalogový skript přepisuje JSON; při opakování spustit následně
datové i kvalitativní kontroly, které jej doplní.

## 1. Registry zařízení a existující stabilní klíč

Ve všech čtyřech MSSQL tabulkách `dbo.Zarizeni_*` je skutečným PK
`identifikace`. Každá současně obsahuje `fid BIGINT NOT NULL IDENTITY(1,1)`
s unikátním indexem. V kontrolovaném snapshotu je `fid` vyplněné a unikátní
u všech zařízení. Čtyři areálové ORM modely toto `fid` zatím nemapují.

| Médium | Zařízení MSSQL | Vyplněné unikátní `fid` | Prázdné `node_id` | Prázdné sériové číslo | Skupiny duplicitních neprázdných sériových čísel |
|---|---:|---:|---:|---:|---:|
| Vodoměry | 64 | 64 | 0 | 0 | 0 |
| Plynoměry | 30 | 30 | 0 | 2 | 0 |
| Elektroměry | 110 | 110 | 110 | 10 | 0 |
| Kalorimetry | 14 | 14 | 13 | 0 | 1 |

U vodoměrů existují také unikátní omezení na sériové číslo a `node_id`.
Nulový počet duplicitních uzlů u ostatních médií je datový nález, nikoli
důkaz existence stejného DB omezení.

**Dopad na návrh:** před přidáním dalšího automatického ID posoudit existující
`fid` jako stabilní identitu zdrojového záznamu. Samotný číselný `fid` není
globální klíč: jednotlivé tabulky mají samostatné identity. Kandidátem je
vazba `(zdrojový registr, fid)` a případná společná globální identita.
Neměnnost `fid` při dosavadních opravách, mazání/znovuzaložení nebo externích
importech audit zatím neprokázal. `fid` navíc identifikuje dnešní řádek
registru; automaticky neidentifikuje všechna historická fyzická měřidla
skrytá pod jeho označením.

## 2. Skutečné DB schéma se liší od ORM

### PostgreSQL

Modely zařízení uvádějí `evidence.vodoměry`, `evidence.plynoměry`,
`evidence.elektroměry` a `evidence.kalorimetry`. V kontrolovaném katalogu
se tyto objekty v `evidence` nenašly ani jako tabulky, ani jako pohledy.
Existují tabulky `qgis.vodoměry`, `qgis.plynoměry` a `qgis.kalorimetry`,
všechny s PK `identifikace`; odpovídající `qgis.elektroměry` se nenašla.
Tři nalezené QGIS registry nemají `node_id`.

První průběžná hypotéza, že názvy v `evidence` mohou být pohledy na QGIS
registry, se tedy nepotvrdila. Nelze stav modelů vydávat za nasazené schéma.

Skutečné FK vodoměrů vedou do `qgis.vodoměry`:

- `monitoring.Mereni_vodomery_vse`: `ON UPDATE CASCADE`, `ON DELETE RESTRICT`.
- `vodomery_anomaly_profiles`, `vodomery_expected_zero`,
  `vodomery_anomaly_events`, `vodomery_alert_rules`: `ON DELETE CASCADE`,
  bez `ON UPDATE CASCADE`.

Změna identifikace v QGIS registru tedy není jednotně kaskádovaná do všech
závislostí; některé FK mohou aktualizaci blokovat. Mazání a znovuzaložení
není bezpečná náhrada přejmenování, protože může smazat odvozenou historii.
Helper `vodomery/database/runtime_schema.py` hledá legacy FK do `evidence`,
takže nelze předpokládat, že řeší skutečné FK do `qgis`.

Normalizovaná měření plynu, elektřiny a tepla mají PK `id`; v kontrolovaném
schématu nemají FK z `identifikace` na registr zařízení. To nezbavuje
aplikaci závislosti na textu: využívají jej filtry, unikátní klíče a výpočty.

### MSSQL

- `Mereni_elektromery`: skutečný PK `recid`, FK na
  `Zarizeni_elektromery.identifikace`, aktivní a důvěryhodný,
  `ON UPDATE/DELETE NO ACTION`.
- `Mereni_plynomery`: skutečný PK `recid`; FK deklarovaný ORM se nenašel.
- `Mereni_vodomery` a `Mereni_Kalorimetr`: skutečný PK se nenašel,
  přestože ORM deklaruje `recid` jako PK; nenalezen ani deklarovaný FK na zařízení.

Jedinečnost zdrojových `recid` u tabulek bez PK nebyla tímto průzkumem
prokázána. Je samostatnou podmínkou při backfillu a ověřování importních kurzorů.

Katalog dále ukázal pohledy posledních a měsíčních stavů, archivní
`x_Mista_*`/`x_Mereni_*` tabulky a procedury `MereniReport`, `MereniReport2Mes`,
které obsahují odkaz na `identifikace`. Jejich externí volající a dynamické
SQL nejsou vyčerpávajícím způsobem ověřené; před odstraněním staré kompatibility
je zahrnout do migračního seznamu.

## 3. Shoda dnešních registrů mezi DB

| Médium | MSSQL | PostgreSQL QGIS | Společná označení | Jen MSSQL | Jen QGIS | Rozdílné sériové číslo společných označení |
|---|---:|---:|---:|---:|---:|---:|
| Vodoměry | 64 | 59 | 59 | 5 | 0 | 0 |
| Plynoměry | 30 | 28 | 26 | 4 | 2 | 11 |
| Elektroměry | 110 | nenalezen | — | — | — | — |
| Kalorimetry | 14 | 14 | 14 | 0 | 0 | 0 |

Rozdíl 11 sériových čísel plynoměrů přetrval i po pomocné normalizaci
číselného formátu. Je to rozpor registrů, nikoli potvrzení 11 výměn.
Není doložený jednotný synchronizační kontrakt, který by dovoloval převést
MSSQL a QGIS řádky na jedno fyzické zařízení pouze podle textového označení.

## 4. Historie sériových čísel v normalizovaných měřeních

Všechna označení z normalizovaných měření čtyř médií existují v dnešním
MSSQL registru. Tato textová shoda ale neprokazuje fyzickou identitu.

| Médium | Označení v měření | Více neprázdných čísel před očištěním | Více čísel bez prázdných hodnot, nul a rozdílů číselného formátu | Označení s překrývajícími se min/max okny různých očištěných čísel |
|---|---:|---:|---:|---:|
| Vodoměry | 58 | 26 | 1 | 0 |
| Plynoměry | 18 | 9 | 0 | 0 |
| Elektroměry | 92 | 4 | 4 | 2 |
| Kalorimetry | 14 | 14 | 12 | 5 |

U vodoměrů má 25 označení také prázdné/NULL číslo. U plynoměrů má 9
označení číslo nula; u kalorimetrů má nulu také 9 označení. Prosté
`COUNT(DISTINCT seriove_cislo)` proto nadhodnocuje kandidáty na výměnu.

Očištění je pouze diagnostické. Číslo nula se nepovažuje za důkaz identity;
pomocné sjednocení číselného zápisu není schváleným pravidlem pro sériová
čísla, u kterých mohou mít vedoucí nuly význam.

Aspoň jedno očištěné historické číslo se liší od dnešního MSSQL zařízení
u 48 vodoměrných, 18 plynoměrných, 6 elektroměrných a 14 kalorimetrických
označení. Nutno prověřit význam a původ těchto čísel ve zdrojových datech.
Zatím nelze rozhodnout, zda jde o fyzické výměny, staré mapování, chyby
evidence nebo odlišnou identitu zdroje.

Překryv min/max oken znamená pouze překryv obálek historických záznamů;
neprokazuje současné měření dvěma zařízeními. Ani nepřekrývající se okna
sama neurčují přesný čas výměny.

**Migrační pravidlo:** nevytvořit automatický backfill
`identifikace -> současné fid/meridlo_id` pro celou historii. Nejprve
rozlišit doložené fyzické instalace a nevyřešené případy. Datum výměny
nesmí být odvozené pouze z první změny sériového čísla nebo poklesu stavu.

## 5. Měřicí místa a historie větví

- V MSSQL jsou nyní všechna neprázdná `node_id` vodoměrů, plynoměrů a
  kalorimetrů nalezena v příslušné PostgreSQL síti.
- Všech 64 vodoměrů odkazuje na typ uzlu `vodoměr`.
- Z 30 plynoměrů odkazuje 29 na `plynoměr` a jeden na `šoupě`.
  Tento případ vyžaduje věcnou kontrolu; nepřepisovat ho automaticky.
- Jediný přiřazený kalorimetr odkazuje na typ `kalorimetr`.
- Napříč čtyřmi MSSQL registry se jeden neprázdný číselný `node_id`
  opakuje. Samotné číslo tedy nelze použít jako globální identitu místa
  bez rozlišení sítě/média.
- `evidence.vodovodni_uzly` nemá sloupec `identifikace`; historické
  mapování míst nelze získat textovým joinem přímo na tuto tabulku.

V `historie_vetve.py` je 46 různých označení ve statických seznamech
(včetně seznamů budov); všechna existují v MSSQL i QGIS vodoměrném registru.
Tato kontrola ověřuje existenci dnešních názvů, nikoli časovou platnost
instalací nebo jejich význam při starších výměnách.

Tabulka `monitoring.historie_vetvi_scvk` měla 514 řádků pro 40 označení;
všech 514 řádků mělo `source_node_id IS NULL`. Historie větví je tedy
dosud textově identifikovaná. Rozdíl 46 vs. 40 sám není porucha parity:
Python kontrola zahrnuje i seznamy budov, které nejsou intervalovou historií.
Úplná parita intervalů nebyla součástí tohoto databázového auditu.

Závěr: před přejmenováním starého zařízení připravit explicitní vazbu
historie větve na měřicí místo a interval instalace. Skutečný význam
stávajících názvů a historické přiřazení musí potvrdit věcná kontrola.

## 6. Samostatná SČVK identita

`dbo.Zarizeni_vodomery_SCVK` v PostgreSQL používá PK `id`, unikátní
`seriove_cislo`; měření je navázáno přes sériové číslo. Import
`SCVK/SCVK_to_database.py` vyhledává zařízení podle sériového čísla.

Registry obsahují 8 zařízení pro 7 různých neprázdných identifikací;
jedno označení tedy již sdílí více fyzických záznamů. U 461 423 spojených
měření se identifikace měření shodovala s identifikací zařízení nalezeného
přes sériové číslo. To ověřuje konzistenci této cesty, nikoli její
jednoznačné spojení s areálovým registrem nebo časem skutečné výměny.

Návrh musí zachovat existující SČVK fyzickou identitu a zavést explicitní
mapování na společné měřicí místo. Samotné `identifikace` by dva záznamy sloučilo.

## 7. Mapa závislostí v aplikaci

| Oblast | Ověřené příklady zdrojů | Dopad přejmenování/migrace |
|---|---|---|
| ORM a registry | `moduly/mereni/{medium}/database/models.py` | PK, FK, relationship a typy identit; skutečné schéma ověřovat odděleně |
| Import a přepočet | čtyři `*_db_vse.py`, `reset_detection.py` | Filtry, seskupení a výběr předchozího stavu podle identifikace; převod historie musí respektovat fyzické hranice |
| SČVK a SOFTLINK | `SCVK/SCVK_to_database.py`, `SOFTLINK/SOFTLINK_to_database.py` | SČVK sériový klíč; SOFTLINK mapuje provider ID na dnešní označení a sériové číslo |
| BINARY elektřina | `elektromery/database/binary_ts_import.py` | Konfigurace zdroje i měření obsahují identifikaci; zachovat provider/source identity |
| Predikce | `prediction/storage.py`, jednotlivé prediction/active-profile moduly | Sdílené snapshoty mají klíče `medium_key + identifier + forecast period`; rozhodnout, které údaje patří místu a které zařízení |
| Anomálie a outliery | `database/models.py`, `alerting.py`, `outlier_review_apply.py`, `expected_zero.py` | Identifikace v profilech, stavech, review a delivery záznamech; nesloučit či nepřevést historii alertů automaticky |
| Oprávnění | `dashboard/database/models.py`, `services/api/services/dashboard_auth.py` | `Streamlit_Users.seznam_zarizeni` je JSON seznam označení bez FK; `require_device_access` porovnává řetězec |
| Seznam zařízení | `dashboard/device_list_shared.py`, `services/api/services/device_admin.py` | Editace dnes vynechává PK; API načítá záznam podle aktuálního PK; auto-PK helper rozpoznává jen `id`/`fid` |
| API a detail | `services/api/routes/vodomery.py`, `plynomery.py`, `kalorimetry.py`, services čtyř médií | Parametry, odpovědi a filtry obsahují identifikaci; zajistit kompatibilitu a nezměnit rozsah oprávnění |
| Mapa | `services/api/services/device_map.py`, `dashboard/database/models.py` | Konfigurace map má identifier column a filtry povolených zařízení; vazby prověřit při změně klíče |
| Větve, reporty, fakturace | `vodomery/branch_history.py`, `SCVK/historie_vetve.py`, `reporting/*branch_report.py`, `SCVK/fakturace_pdf.py`, `plynomery/branches.py` | Označení v členství, hierarchiích a alokacích; spojování historie místa musí být periodické |

V importech již existuje heuristická detekce záporného rozdílu a
`reset_detected`; nová evidence výměn bude změnou tohoto chování.
Připojení potvrzených výměn se nesmí zaměnit za pouhé přejmenování sloupce.

Predikční unikátní klíče skutečně obsahují `identifier`, stejně jako
normalizovaná měření používají klíče `identifikace + date + zdroj` a
`source_recid + zdroj`. Druhý z těchto klíčů zůstává důležitým zdrojovým
vodítkem; první je nutné přezkoumat při rozdělení fyzických zařízení.

## 8. Další kroky před uzavřením auditu

1. Potvrdit cílovou DB/stanici a vyjasnit rozdíl `evidence` vs. `qgis`.
2. Ověřit životní cyklus existujících `fid` a jejich využití externími
   nástroji; rozhodnout o zdrojové a globální identitě v návrhu kroku 2.
3. Rozlišit historické serialy, zejména 1 vodoměrné, 4 elektroměrné a
   12 kalorimetrických označení s více očištěnými hodnotami, i odlišné
   serialy mezi měřením a dnešním registrem.
4. Vyjasnit 11 rozporů sériových čísel plynoměrů mezi registry a rozdílné
   seznamy zařízení. Nedoplňovat fyzickou identitu odhadem.
5. Vyřešit plynoměr napojený na `šoupě`, chybějící místa elektřiny/tepla
   a potvrdit historickou vazbu vodoměrných označení na místa.
6. Ověřit zdrojové `recid` u tabulek bez skutečného PK a externí používání
   DB pohledů/procedur před přípravou jejich migrační kompatibility.

První krok plánu zůstává otevřený v části historických identit a významu
míst. Databázový a zdrojový průzkum je hotový v uvedeném rozsahu; žádná
databázová oprava ani finální volba identity z těchto nálezů automaticky neplyne.

## 9. Upřesnění uživatele a následné prověření

Na 2026-10-06 uživatel schválil použití existujícího `fid` k dalšímu návrhu;
konkrétní globální mapování a migrační provedení se ještě posoudí.
Historické serialy budou řešené případ od případu. Nevyplněná `node_id`
jsou vědomý přechodový stav, nikoli nově odhalená provozní porucha;
nutná úplnost se stanoví pro konkrétní zapojované měřicí místo.

Uživatel potvrdil `evidence` jako požadované PostgreSQL evidenční schéma.
Následné přímé ověření původu konfigurace a katalogu je v
[rozboru schémat](METER_EVIDENCE_SCHEMA_REVIEW_2026-10-06.md).
Auditní připojení odpovídá kořenovému `.env`, role má přístup obou schémat
a fyzické vazby do `qgis` se potvrdily. Shoda s prostředím již běžícího
provozního procesu dosud prokázaná není.

Uživatel následně určil přiložený `.env` jako provozní DB cíl.
[Důkladný provozní audit](POSTGRES_EVIDENCE_DEPENDENCY_AUDIT_2026-10-06.md)
obsahuje úplnější závislosti a podmínky převodu do `evidence`. Předběžná
textová zmínka QGIS v topenářské funkci byla vyvrácena jako závislost:
jde jen o komentář.

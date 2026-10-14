# Vodoměry: datový a integrační kontrakt lokální reference

Datum: 2026-10-12. Verze návrhu: 1.
Součást [VODOMERY-REFERENCE-001](VODOMERY_LOCAL_REFERENCE_PLAN.md), krok 2.

Stav: krok 2 uzavřen 2026-10-12. Uživatel výslovně potvrdil všech pět
ON DELETE RESTRICT / ON UPDATE RESTRICT FK a pravidlo přejmenování:
výměna zařízení nemění identifikaci místa; oprava označení vyžaduje
samostatnou řízenou migraci. Směr přijat v DEC-179, potvrzení v DEC-180.
Dokument není migrační skript ani souhlas s produkčními změnami.
Produkční kód a DB nezměněny. Lokální helpery a izolované FK/synchronizační/
souběhové důkazy kroku 3 dokončeny 2026-10-12; integrace je další krok 4.

## 1. Lokální reference

Skutečná tabulka PostgreSQL `evidence.vodomery_identifikace`:

| Sloupec | Typ a omezení | Význam |
|---|---|---|
| identifikace | varchar(250), PRIMARY KEY, současná výchozí deterministická kolace | Přesný referenční klíč; postupně označení odběrného místa |
| first_seen_at | timestamptz NOT NULL | První přijetí klíče do lokální reference |
| last_seen_at | timestamptz NULL | Poslední přijetí snapshotu, ve kterém zdroj klíč obsahoval |
| source_present | boolean NOT NULL | Přítomnost v posledním přijatém úplném snapshotu |

Timestampy nastavuje helper výslovně jedním UTC časem přijetí snapshotu;
zobrazení Europe/Prague. `last_seen_at >= first_seen_at`, pokud není NULL.
Pro `source_present=true` musí být `last_seen_at` vyplněné. Čas prvního
přijetí není datum instalace ani první historické měření.

Pro klíč potvrzený zdrojem je při prvním vložení first_seen_at = last_seen_at
a source_present = true. Při zmizení se last_seen_at nemění. Při návratu se
last_seen_at obnoví a source_present = true; first_seen_at zůstane.

Pouze při doložené migraci historického klíče, který ve zdroji už není,
je last_seen_at = NULL a source_present = false. First_seen_at pak znamená
přijetí při migraci; původ musí být doložen migračním manifestem. Žádné
automatické vkládání libovolných identifikací z měření nebo formuláře.

Prázdný klíč a okolní whitespace se odmítají, neodstraňují. Délka nejvýše
250 znaků; typ musí být text. Zachovat velikost písmen, diakritiku a přesnou
hodnotu; žádné převody na číslo, casefold, Unicode normalizace či slučování.
Konkrétní SQL CHECK pro whitespace musí odpovídat validátoru a být ověřen
v kroku 3; neprezentovat samotný btrim jako kontrolu všech whitespace.

PK postačí pro tento malý registr; další indexy bez prokázané potřeby
nepřidávat. Bez geometrie, fotografie, sériového čísla, fid nebo node_id.
Referenci nelze používat jako důkaz historické identity fyzického zařízení.

## 2. Pět FK a životnost klíče

Všechny míří na `evidence.vodomery_identifikace(identifikace)`.
Návrh: **ON DELETE RESTRICT, ON UPDATE RESTRICT, NOT DEFERRABLE**.
FK kontroluje existenci, ne source_present; i nepřítomný historický klíč
zůstává platným cílem pro doložené doplnění historie.

| Monitoring tabulka | Nový název FK | NULL identifikace |
|---|---|---|
| Mereni_vodomery_vse | fk_vodomery_mereni_ident_reference | nepovolené |
| vodomery_anomaly_profiles | fk_vodomery_profiles_ident_reference | nepovolené |
| vodomery_anomaly_events | fk_vodomery_events_ident_reference | nepovolené |
| vodomery_expected_zero | fk_vodomery_expected_zero_ident_reference | nepovolené |
| vodomery_alert_rules | fk_vodomery_alert_rules_ident_reference | povolené, zachovat současný význam obecného pravidla |

Změna proti dnešku: čtyři CASCADE při smazání reference nahradit RESTRICT;
u měření nahradit ON UPDATE CASCADE zákazem změny referovaného klíče.
U zbývajících čtyř měnit NO ACTION na RESTRICT; zachovat okamžité ověření.
Tak se při odstranění či přejmenování používané reference nesmaže ani
nepřepíše historie. Úmyslná oprava označení musí mít samostatný plán
mapování historie, nikoli automatický cascade update při výměně měřidla.
Význam akcí potvrzuje [dokumentace PostgreSQL](https://www.postgresql.org/docs/18/ddl-constraints.html#DDL-CONSTRAINTS-FK).

FK chrání jen používané klíče. Úplný zákaz běžného mazání, přepisování
identifikace a TRUNCATE reference zajistí runtime rozhraní a odpovídající
práva; samotný RESTRICT nechrání dosud nereferovaný řádek. Synchronizace
tyto operace nikdy neprovádí. Ruční údržba zůstává samostatný zásah.

Výměna fyzického zařízení nepřejmenovává místo ani nemaže jeho klíč.
Přejmenování ve zdroji se bez doloženého mapování projeví jako zmizení
starého a vznik nového klíče; synchronizace je nesmí automaticky ztotožnit.

## 3. Přijetí zdrojového snapshotu

Jediný zdroj klíčů: `mssql."Zarizeni_vodomery"`. Načíst celý neomezený
soupis jedním dokončeným čtením, bez stránkování, TOP/LIMIT, filtru pouze
na aktuálně měřená zařízení nebo joinu omezujícího počet klíčů.
Přímá ORM MSSQL cesta a ogr_fdw projekce se před integrací musí porovnat;
nekombinovat dvě různá čtení jako jeden snapshot.

Před PG zápisem ověřit úspěšné dokončení čtení, očekávaný sloupec/type,
alespoň jeden řádek, délku/whitespace/NULL a unikátnost přesných klíčů.
Duplicity odmítnout, nepoužívat DISTINCT, který by skryl závadu zdroje.
Úspěšný SQL dotaz nedokazuje obchodní úplnost zdroje; kontrola změn níže
chrání proti jeho nečekané redukci.

Při prvním naplnění je nutný čerstvý schválený baseline a porovnání všech
původních referovaných klíčů. Dnešních 64 není napevno povolený budoucí počet.
Historické klíče chybějící ve zdroji vyžadují doložené migrační zařazení.

Následné snapshoty porovnat se sadou naposledy source_present=true:

- Beze změny nebo pouze přírůstky: přijmout po validaci. Klíče upsertovat,
  obnovit last_seen_at a atomicky uložit stav synchronizace.
- Jakýkoli úbytek dříve přítomných klíčů, i při stejném či větším počtu:
  snapshot označit review_required a nepoužít pro změnu reference.
  Žádný libovolný procentní práh, který by dovolil tichou ztrátu jednoho místa.
- Doložený úbytek lze přijmout explicitním operátorským potvrzením konkrétního
  snapshotu. Potvrzení vázat na hash celé sady, konkrétní zmizelé klíče a
  aktuální revizi stavu; při změně snapshotu/revize znovu provést review.
  Teprve potom source_present=false pro chybějící klíče, nikdy DELETE.
- Timeout, neúplné čtení, empty, vadný klíč nebo duplicita: rejected/unavailable;
  reference, first_seen_at, last_seen_at a poslední přijatý snapshot beze změny.

Pro hash setu použít deterministické řazení přesných UTF-8 klíčů a
jednoznačné délkové rámování, SHA-256; žádné spojení jen oddělovačem.
Hash/count slouží pro shodu návrhu s apply, nikoli jako důkaz správnosti zdroje.

## 4. Stav, souběh, retry a oprávnění

Navržená samostatná tabulka `evidence.vodomery_identifikace_sync`, jeden
řádek `source_name = 'mssql.Zarizeni_vodomery'`. Stav v PostgreSQL musí být
společný všem writerům, nikoli neověřená globální cache v jednom procesu.

Pole: source_name PK, revision bigint NOT NULL (monotónní revize přijatých
snapshotů), last_attempt_at timestamptz, last_success_at timestamptz NULL,
status (`never_synced`, `accepted`, `review_required`, `rejected`, `unavailable`),
last_error_code NULL nebo omezený bezpečný kód, accepted_key_count,
accepted_key_hash NULL před prvním přijetím. Časy/count/revize mají CHECK
na konzistenci a nezápornost; velikosti kódů a hash validovat v helperu/DDL.

Reference + úspěšný stav + revize se mění atomicky v jedné krátké PG
transakci. Nejde o distribuovanou transakci s MSSQL. Neúspěšný pokus může
zapsat pouze stav pokusu, nikdy posunout last_success_at nebo přijatý hash.
Není-li ani PG dostupné, neúspěch oznámit bezpečným aplikačním logem;
nepředstírat, že je stav uložený. Logy obsahují kód/count/čas, ne raw payload
či připojovací údaje. V této fázi nepřidávat API, dashboard ani doručování.

Před vzdáleným čtením načíst lokální revizi; při zápisu ji ověřit a zajistit
krátkou serializaci aktualizace stavového řádku běžnou transakcí. Při
konfliktu zahodit starý návrh a načíst čerstvý snapshot, ne aplikovat starší
sadu. Žádné vzdálené čtení za drženým PG zápisovým zámkem. Souběh ověřit
v kroku 3; automatické DML zámky vysvětlit před produkčním apply.

Jeden synchronizační pokus na vstupní běh, bez nekonečného retry uvnitř
transakce. Transportní/revizní chybu lze zkusit při dalším běhu; datovou
závadu nelze léčit opakováním zápisu. Timeouty sladit s existujícím běhovým
rozpočtem v kroku 4, žádná změna scheduler intervalu v tomto návrhu.

Runtime potřebuje USAGE evidence/mssql, SELECT zdroje a reference/stavu,
INSERT reference, UPDATE pouze last_seen_at/source_present, INSERT/UPDATE
stavového řádku. Žádné DELETE/TRUNCATE ani UPDATE identifikace/first_seen_at.
Migrace zvlášť potřebuje vlastnictví/DDL a REFERENCES cíle. Skutečné granty,
zděděná práva a vlastnictví ověřit před apply; dnešní účet může mít širší
práva, omezení nelze slíbit pouhým popisem. Nevytvářet automaticky nové role.

## 5. Integrační pořadí a importní postup

1. Explicitní migrace vytvoří reference/stav, naplní a ověří je. Runtime
   při absenci či nekompatibilitě skončí viditelnou chybou, bez auto-DDL nové
   reference a bez jejího doplnění ze svévolných dat writeru.
2. Vstup importu připraví/přijme zdrojový snapshot před zápisem měření.
   Vstupy pro profily, události, expected-zero a pravidla kontrolují lokální
   referenci. Pro nové neznámé klíče vyžadují úspěšnou synchronizaci;
   historické operace se známými klíči nejsou závislé na source_present=true.
3. Import ověří všechny nové kandidátní identifikace před filtrem, který je
   může zahodit, a před zápisem zvyšujícím source_recid. Neznámý klíč zablokuje
   celý importní běh před commitem; nevkládat pozdější recid stejného zdroje.
4. Při zamítnutém snapshotu/výpadku zůstávají lokální FK a historie funkční.
   To neopravňuje obejít stávající scheduler DB preflight. Samotný import se
   bez přijatelného zdrojového snapshotu neprohlásí za úspěšný; odvozené
   operace nad známou historií lze provést v mezích stávajícího běhového režimu.
5. Po commitu měření zůstává dosavadní navazující workflow; reference helper
   nesmí posílat oznámení. Testy používají vypnutou/falešnou delivery.

Ověřený kód dnes: `get_last_imported_recid()` používá MAX(source_recid) pro
zdroj, `filter_valid_rows()` trimuje identifikace a vyřazuje neznámé proti
MSSQL; `vodomery_db_import()` zapisuje AREAL i SCVK uvnitř jednoho
session.begin a oznámení až po něm. Tichý filtr může způsobit přeskočení
vyřazeného recid, pokud se uloží pozdější řádky. Nová ochrana klíčů musí být
před tímto filtrem; změny jiných pravidel validity měření nejsou součástí.

ORM dnes deklaruje původní evidence.vodoměry i relationship na starý model;
přepsání jen databázového FK nestačí. Krok 4 musí upravit cíle a vztahy,
ověřit chybějící-tabule create cesty a všechny manuální/API writery.
`drop_legacy_identifikace_fk()` má přesný filtr evidence + vodoměry;
nový cíl vodomery_identifikace mu neodpovídá. Zachování nových FK však
ověřit regresí, nepovažovat čtení helperu za úplný runtime důkaz.

## 6. Scénáře pro krok 3

| Scénář | Požadovaný výsledek |
|---|---|
| Stejný snapshot opakovaně | Žádná duplicita/změna first_seen_at, aktuální last_seen_at |
| Jeden nový platný klíč | Přijat před měřením, bez změny historie |
| NULL/blank/whitespace/duplicitní zdroj | Celý snapshot odmítnut, reference beze změny |
| Klíč zmizí, i při stejném počtu | review_required, žádné automatické označení absence |
| Potvrzený přesný úbytek | source_present=false, klíč a všech pět navázaných dat zachovány |
| Klíč se vrátí | source_present=true, původní first_seen_at a historie zachovány |
| Výpadek zdroje | Zachován poslední přijatý stav; last_success_at se neposune |
| Neznámé měření před vyšším recid | Žádný commit běhu, opakování stále načte problematický recid |
| Známý historický klíč source_present=false | FK platí; doložený backfill není blokován absencí |
| Smazání/přejmenování použité reference | FK odmítne operaci, žádný cascade DELETE/UPDATE |
| NULL obecného alert pravidla | Nadále povolené |
| Dva souběžné snapshoty | Starší návrh se nepřepíše přes novější revizi |
| Nový cíl při legacy helperu/ORM init | Nové FK zůstanou, nevznikne starý FK |

## 7. Výstup kroku 2

Struktura, synchronizační pravidla, retry, práva a pořadí jsou připravené
pro implementační review. Uživatel 2026-10-12 výslovně potvrdil konkrétní
změnu pěti referenčních akcí v části 2 a řízené pravidlo přejmenování.
Krok 2 je uzavřen; následují lokální helpery a testy kroku 3.
Produkční apply zůstává samostatně schvalovaný krok 5; úplná mapa writerů,
skutečná oprávnění a kompatibilita ORM se ověří v kroku 4.

Podklady: snapshoty uvedené v dílčím plánu z 2026-10-12 a čtení
database/models.py, runtime_schema.py, vodomery_db_vse.py, expected_zero.py,
alerting.py a vodomery_prediction.py. Zdrojové funkce nebyly spuštěné.

# Vodoměry: příprava runtime integrace lokální reference

Datum: 2026-10-12. Krok 4 VODOMERY-REFERENCE-001.
Kontrakt: [verze 1](VODOMERY_LOCAL_REFERENCE_CONTRACT.md).

Stav: zdrojový kandidát a regresní/čtecí ověření připravené. Aktivace
VODOMERY_REFERENCE_ENABLED=false (výchozí hodnota). Žádná .env změna,
produkční DDL/DML, restart či provozní spuštění nového importu provedeno.
Granty nových tabulek, migrace a aktivace musí být samostatně odbavené
v kroku 5. Stávající runtime procesy nebyly řízené tímto krokem.

## Mapa writerů a hranic transakcí

| Cesta | Vstup a transakce | Připravená ochrana |
|---|---|---|
| Scheduler quarter_hour_job, minute_job; manuální krok vodomery_db_import | Společný vodomery_db_import, AREAL i SCVK uvnitř jednoho session.begin, oznámení po commitu | Synchronizace před writer transakcí; každý import_measurements kontroluje přesné klíče před filtrem a insert batch |
| Přímý import_measurements / filter_valid_rows | Caller-owned session; tato funkce necommitne | Lokální guard před mutací/trimem/filtry; neznámý klíč vyvolá chybu, nesmí se vložit pozdější recid |
| expected-zero admin API PUT / dashboard | replace_expected_zero_devices, vlastní session/commit | Příprava neznámých klíčů před writer session, opětovná lokální kontrola před delete/add konfigurace |
| alert-rules admin API POST/PATCH / dashboard | upsert_alert_rule, vlastní session/commit | Stejná příprava/kontrola; NULL obecného pravidla zachován |
| Event engine detect_events_from_scores | Vlastní session, původní engine checkpoint a zpracování skóre | Kontrola identifikací new_scores před tvorbou událostí a posunem hlavního batch checkpointu |
| Ruční outlier review / následný rebuild událostí | apply_outlier_review_update, review row lock, vše commitne společně | Guard review identifikace před změnou review; _rebuild_events_for_ident kontroluje před delete/rebuild |
| rebuild_profiles, jednotlivý model i týdenní výběr | Vlastní session; _rebuild_candidate_model -> plugin build, commit po výpočtech | Kontrola pokrytí měření lokální referencí před změnou profilů; žádné vytváření klíčů z historie |
| SQL profily podle identifikací / prediction adapter | _insert_profiles_for_strategy; VodomeryPredictionAdapter.replace_profiles, caller/adapter session | Guard před insert či delete/replace; nový klíč musí být předem synchronizovaný, starý nepřítomný je platný |

AREAL source_recid přichází přímo z MSSQL dbo.Mereni_vodomery, SCVK
z PostgreSQL dbo.Mereni_vodomery_SCVK. MAX(source_recid) je samostatný
pro zdroj. Nový guard zachovává tuto strukturu a zabraňuje tichému
odfiltrování neznámého klíče; neřeší jiné existující filtry kvality/duplicit.
Při chybě SCVK se díky stávající společné transakci necommitne ani AREAL.
Event engine má původní samostatnou inicializaci/bootstrapping a údržbu
processed příznaků; tyto mechanismy nebyly nahrazené referenční integrací.

Manuální odstranění pravidel nebo výměna expected-zero konfigurace je
změna konfigurace consumeru, nikoli mazání referenčního klíče. Toto
rozlišení nebrání explicitním opravám konfigurace. Reference se nikdy
automaticky nemaže ani nepřejmenovává.

## Source a runtime adaptér

`reference_runtime.py` má explicitní opt-in přes
`VODOMERY_REFERENCE_ENABLED` (python-decouple, bool, default false).
Bez aktivace neotevírá nové referenční spojení ani nespouští synchronizaci.
Gate nemění scheduler preflight, schedule ani doručování.

Při aktivaci import nejprve načte referenční revizi a dokončí PG čtecí
transakci. Potom jedním neomezeným MSSQL SELECT načte přesné klíče,
bez DISTINCT/filter/limit; pyodbc query timeout 20s. Po validaci otevře
krátkou PG transakci pro reference_store CAS + upsert. Úspěšná synchronizace
commitne před měřeními, nikoli atomicky s MSSQL ani s následujícím importem.
Přijaté klíče proto mohou zůstat i po pozdější chybě měření; jsou doložené
zdrojem a tato změna není výmysl z measurement payloadu.

Neúspěch zapíše jen bezpečná metadata pokusu a pak odmítne import.
Žádné automatické initial fill, schvalování úbytků, nekonečný retry ani
CREATE reference při runtime. Revizní konflikt vyžaduje další čerstvý běh.
Manuální známé/historické klíče využijí lokální referenci bez vzdáleného
čtení; neznámé vyžadují stejnou úplnou synchronizaci před writer transakcí.
Úbytek klíčů musí operátor schválit mimo běžnou runtime cestu.

Před synchronizací se kontroluje skutečných pět validovaných cílových
RESTRICT/RESTRICT FK a nepřítomnost původních qgis vazeb. Je to podmínka
aktivace, nikoli automatická migrace. Chybějící consumer table se nově
nesmí vytvořit s původním FK; require_initialized_reference musí nejdřív
prokázat explicitně migrovaný/naplněný registr.

## ORM a runtime schéma

Pět aktivních ORM FK má nové cíle/názvy podle kontraktu. Nový
VodomeryIdentifikace mapuje pouze čtyři lokální referenční sloupce.
Mereni_vodomery.odberne_misto je viewonly reference. Starý mapový
Vodomer_areal_Zarizeni_QGIS vztah zůstává pro kompatibilitu viewonly,
s explicitním joinem a bez delete-orphan/cascade měření. Žádný nový
FK do původní evidence.vodoměry vzniknout nemá.

Následné rozhodnutí 2026-10-19 (DEC-185): po odstranění schématu `qgis`
a ověření absence aplikačních consumerů byla kompatibilní ORM třída pro
`evidence.vodoměry` i oba její viewonly vztahy odstraněny. Předchozí věta
popisuje stav této původní integrace, nikoli aktuální zdrojový stav.

Nalezená další latentní ORM deklarace VodomeryAlertSubscription má rovněž
opravený referenční cíl, ale není šestým členem produkční migrace. Není
v reviewed inventory pěti živých qgis FK a nebyla k ní vytvořena žádná
tabulka/vazba. Jakékoli budoucí create/activate této komponenty vyžaduje
vlastní kontrolu; schválení pěti FK ji automaticky nenasazuje.

Následné rozhodnutí 2026-10-19 (DEC-190): tato nenasazená třída byla
odstraněna z aktivních ORM metadata. Její návrh je zachován v
`../vodomery/VODOMERY_ALERT_SUBSCRIPTIONS_CANDIDATE.md`; produkční tabulka,
FK ani odesílání tím nevznikly. Předchozí věty popisují původní integraci.

drop_legacy_identifikace_fk má stále přesný filtr evidence + vodoměry;
nové vodomery_identifikace nemaže. Kandidát nevytváří novou referenci
pomocí create_all ani nemění staré produkční FK při importu Python modulu.
Stávající ensure cesty ostatních tabulek/časových sloupců zůstávají
existujícím workflow, nebyly použité pro produkční migrační apply.

## API a view

Čtecí a mapové rozhraní evidence.v_VODOMĚRY zachováno. Žádný nový endpoint,
payload field nebo právo. Při aktivaci nového guardu vrací expected-zero
PUT a alert-rules POST/PATCH na referenční odmítnutí bezpečné HTTP 400.
API inventář a autorizační regrese upravené společně. Operátorská
reference/synchronizační diagnostika není přidaná do produktového UI.

## Čtecí ověření a oprávnění

Čerstvý readonly důkaz 2026-10-12 11:55:14 UTC:
artifacts/mereni/vodomery_reference_integration_privileges_20261012.json.
Přímý MSSQL soupis i ogr_fdw projekce: 64 platných klíčů, shodné sady,
nula rozdílů. Aktivace false, oba cíle v produkci neexistují.
Role není superuser; má evidence USAGE/CREATE, monitoring USAGE, source
SELECT a SELECT/INSERT/UPDATE/DELETE i dostupnost owner role pro všech
pět současných consumerů. Audit nevypsal uživatele, role, klíče ani credentials.

Granty/vlastnictví nových cílů nelze ověřit před jejich vytvořením.
V kroku 5 proto vytvořit podle odsouhlasené ownership/ACL politiky a
ověřit INSERT, sloupcový UPDATE last_seen/source_present a REFERENCES pro
FK migraci. Runtime nepoužívá DELETE/TRUNCATE/UPDATE identifikace reference;
pokud bude runtime účet jejím vlastníkem nebo zdědí širší práva, samotný
sloupcový GRANT nezaručí zákaz ostatních operací. Nepředstírat izolaci práv
a nevytvářet bez dohody nové role. Tato podmínka je production apply gate.

## Validace a nasazovací hranice

446 testů prošlo: všechny test_vodomery*.py a API authorization regrese.
Důkaz: artifacts/mereni/vodomery_reference_integration_tests_20261012.xml.
Nové testy ověřují disabled no-I/O, konec read transakce před source fetch,
failure metadata před odmítnutím, source timeout/full read, guard před
filtry/insert, ORM bez delete-orphan, FK readiness a manuální historii.
Existující profily/eventy/outlier review/API/reporty zůstaly v regresi.
Testy nepoužily produkční writery ani skutečnou delivery.

Nasazovací identitu místního kandidáta zachycuje
artifacts/mereni/vodomery_reference_integration_candidate_manifest_20261012.json.
Jde o hashe aktuálních celých souborů v pracovním stromu, nikoli o claim
nového Git commitu nebo samostatnou autorizaci nasazení; zachované uživatelské
změny ve sdíleném stromu musí zůstat součástí deployment review.

Krok 4 source preparation je dokončen. Krok 5 začíná review konkrétního
apply runneru/fill/grantů, čerstvého preflightu/zálohy a zámků. Aktivace
proměnné a případný restart/start scheduleru/API jsou samostatné provozní
kroky až po migraci a post-write ověření. Žádný restart se zde neprovedl.

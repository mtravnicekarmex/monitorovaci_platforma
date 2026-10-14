# Dílčí plán: lokální reference identifikací odběrných míst vodoměrů

Datum: 2026-10-12.
Položka: `VODOMERY-REFERENCE-001`, součást `SCHEMA-CONSISTENCY-001`;
navazuje na `METER-REPLACEMENT-001`.

Stav: uživatelem zvolený směr a uložení plánu schváleny. Krok 1 čtecího
baseline dokončen. Krok 2 uzavřen 2026-10-12 po výslovném potvrzení
referenčních akcí a pravidla přejmenování. Krok 3 dokončen 2026-10-12,
krok 4 zdrojové integrace připraven/ověřen 2026-10-12. Další je řízený krok 5.
Aktuální stav 2026-10-12 19:16 Europe/Prague: produkční referenční tabulka
a všech pět validovaných FK jsou aktivní. Původní FK na qgis vodoměry byly
odstraněny; schéma qgis zůstává zachováno. Příznak reference je zapnutý,
první plánovaný import i celý čtvrthodinový běh uspěly. Nezávislý čtecí
důkaz `artifacts/mereni/vodomery_reference_first_live_cycle_verified_20261012.json`
potvrdil sync revizi 2 a všech 64 přijatých identifikací. Další vyřazení
schématu qgis je samostatný krok po kontrole ostatních závislostí.
Krok 5 probíhá: 2026-10-12 vytvořené obě lokální reference tabulky,
64 klíčů a jeden sync řádek/revision 1. První nový FK na měření přidán
15:08:37 Europe/Prague, readonly ověření 15:12:23 prošlo. Nové FK 1/5,
validované 0/5, staré FK 5/5; data nezměněná. Druhý FK na anomaly profiles
přidán 15:18:51 a readonly ověřen 15:19:19; nové FK nyní 2/5,
validované 0/5, staré 5/5. Aktivace false, bez restartu.
Třetí FK na anomaly events přidán 15:22:50 a readonly ověřen 15:23:05;
nové FK nyní 3/5, validované 0/5, staré 5/5, všechny počty řádků stejné.
Čtvrtý FK na expected-zero přidán 15:25:05 a readonly ověřen 15:25:16;
nové FK nyní 4/5, validované 0/5, staré 5/5, všechny počty řádků stejné.
Pátý FK na alert-rules přidán 15:27:11 a readonly ověřen 15:27:24;
ADD fáze dokončená, nové FK 5/5, validované 0/5, staré 5/5,
všechny počty řádků stejné, aktivace false, bez restartu.
První validace na Mereni_vodomery_vse provedena 15:29:12 a readonly ověřena
15:29:37: validované nové FK 1/5, staré 5/5, všechny počty řádků stejné.
Druhá validace na vodomery_anomaly_profiles provedena 15:32:22 a readonly
ověřena 15:32:34: validované nové FK 2/5, staré 5/5, počty řádků stejné.
Třetí validace na vodomery_anomaly_events provedena 15:34:18 a readonly
ověřena 15:34:30: validované nové FK 3/5, staré 5/5, počty řádků stejné.
Čtvrtá validace na vodomery_expected_zero provedena 15:38:18 a readonly
ověřena 15:38:31: validované nové FK 4/5, staré 5/5, počty řádků stejné.
Pátá validace na vodomery_alert_rules provedena 15:42:42 a readonly ověřena
15:42:58: všech pět nových FK validních, staré 5/5, počty řádků stejné.
První původní FK na měření odstraněn 15:44:57 a readonly ověřen 15:45:49;
nové FK 5/5 validní, původní zbývají 4/5, počty řádků stejné,
qgis vodoměry 59 řádků zachovány, aktivace false, bez restartu.
Druhý původní FK na profilech odstraněn 16:34:11 a readonly ověřen 16:35:02;
nové FK 5/5 validní, původní zbývají 3/5, všechny počty řádků stejné,
qgis vodoměry 59 řádků zachovány, aktivace false, bez restartu.
Třetí původní FK na events odstraněn 16:37:17 a readonly ověřen 16:37:26;
nové FK 5/5 validní, původní zbývají 2/5, všechny počty řádků stejné,
qgis vodoměry 59 řádků zachovány, aktivace false, bez restartu.
Čtvrtý původní FK na expected-zero odstraněn 16:39:37 a readonly ověřen
16:39:47: nové FK 5/5 validní, původní zbývá 1/5, počty řádků stejné,
qgis vodoměry 59 řádků zachovány, aktivace false, bez restartu.
Pátý původní FK odstraněn 16:41:21; závěrečný readonly postflight 16:43:53
prošel: pět nových FK validních, staré 0/5, nuloví sirotci, počty/sloupce stejné,
reference/owner/granty ověřeny, 29 mapových zdrojů čitelných. Aktivace false,
bez restartu; qgis registry 59 řádků zachován. Další je konkrétní příprava
aktivace reference a potřebných procesních restart/start kroků k samostatným souhlasům;
podrobnosti a důkazy v VODOMERY_LOCAL_REFERENCE_PRODUCTION_RUNBOOK.md.
Schválení tohoto plánu není souhlas s produkčními zásahy.

## Účel a význam identity

Nahradit pět historických FK do `qgis."vodoměry"` skutečnou lokální
referencí v PostgreSQL, doplňovanou ze současné evidence MSSQL. Zachovat
integritu měření i historii a odstranit tento konkrétní blokátor vyřazení qgis.
Ostatních 31 tabulek qgis, search_path a externích konzumentů se tento
dílčí plán automaticky nezbavuje.

Uživatel 2026-10-12 upřesnil cílovou sémantiku: **identifikace se postupně
stane označením odběrného místa; jednotlivá fyzická zařízení se k tomuto
místu budou přiřazovat v čase.** Lokální reference není registr fyzických
vodoměrů a její řádek se automaticky nemění při výměně zařízení.

V první fázi ponechat existující hodnoty identifikace a jejich FK rozhraní.
Současná historická označení nejsou automaticky důkazem jednoho stabilního
místa; nejasná přejmenování/opakované použití řešit jednotlivě. Neprovádět
hromadné trimování, změnu velikosti písmen nebo slučování klíčů.

Budoucí stabilní `odberne_misto_id`, `meridlo_id`, MSSQL `fid`, síťové
`node_id`, historie označení a časové instalace se uzavřou v nadřazeném
[plánu výměn](../mereni/METER_IDENTITY_AND_REPLACEMENT_PLAN.md).
V tomto dílčím kroku se jejich historické vazby nevymýšlejí ani nebackfillují.

## Výchozí stav a důkazy

- `mssql."Zarizeni_vodomery"` je foreign table přes ogr_fdw, nelze na ni
  připojit PostgreSQL FK. Snapshot 09:44:16: 64 unikátních/neprázdných
  identifikací, všech 59 qgis klíčů i všechny používané FK klíče pokryté.
- `evidence."v_VODOMĚRY"` zůstává současným čtecím/mapovým rozhraním.
  Čerpá z evidence.vodovodni_uzly, mssql.Zarizeni_vodomery a
  monitoring.posledni_mereni_vodomery, bez závislosti na qgis.
- Pět FK je validovaných. Současné chování:

| Tabulka monitoring | ON UPDATE | ON DELETE |
|---|---|---|
| Mereni_vodomery_vse | CASCADE | RESTRICT |
| vodomery_anomaly_events | NO ACTION | CASCADE |
| vodomery_anomaly_profiles | NO ACTION | CASCADE |
| vodomery_expected_zero | NO ACTION | CASCADE |
| vodomery_alert_rules | NO ACTION | CASCADE |

- `drop_legacy_identifikace_fk()` aktuálně odstraňuje jen vazby
  `identifikace` → evidence.vodoměry. Novou referenci nesmí odstraňovat.
  Ověřit také ORM deklarace a runtime vytváření chybějících tabulek.
- Nový čtecí snapshot 10:15:34: navržená evidence.vodomery_identifikace
  neexistuje. Všechny dotčené identifikace mají varchar(250), výchozí
  deterministickou kolaci; pouze vodomery_alert_rules povoluje NULL.
  Zdroj 64 řádků: nula NULL/prázdných/duplicitních identifikací a nula
  okolních mezer; fid i node_id bez NULL/duplicit v tomto snapshotu.
  To nezaručuje neměnnost fid/node_id při budoucí výměně nebo obnově zdroje.

Podklady v `artifacts/mereni/`:
`qgis_fk_mssql_candidate_20261012.json`,
`qgis_vodomery_view_coverage_20261012.json`,
`vodomery_reference_preflight_20261012.json`.
Celkový [audit qgis](QGIS_RETIREMENT_AUDIT_2026-10-12.md).

## Návrh kontraktu k uzavření v kroku 2

Pracovní název skutečné lokální tabulky: **evidence.vodomery_identifikace**.
Název nekolizuje s dnešním runtime helperem a neoznačuje fyzické zařízení.

| Pole | Návrh významu |
|---|---|
| identifikace | varchar(250), PK, zachovaná kolace a přesné současné hodnoty |
| first_seen_at | timestamptz, první přijetí klíče referenční synchronizací; není datum instalace |
| last_seen_at | timestamptz, poslední úspěšné pozorování ve zdroji |
| source_present | boolean, přítomnost v posledním schváleně úplném zdrojovém snapshotu; není stav fyzického zařízení |

Stav/čas poslední úspěšné a neúspěšné synchronizace evidovat samostatně;
neurčovat zdraví synchronizace jen ze stáří jednotlivých klíčů.
UTC pro uložení, Europe/Prague pro operatorní zobrazení dle projektové
časové sémantiky. Nevytvářet vlastní paralelní časový kontrakt.

Do této fáze nepřidávat kopie fotografií, geometrie, aktuálních sériových
čísel, credentials, recipientů ani celého zařízení. Source fid/node_id
nepovýšit bez dalšího na identitu místa; případné mapování až v nadřazeném plánu.

Pět navržených FK míří na identifikace nové lokální tabulky. Zachovat
současnou nullabilitu zdrojových sloupců. Změna ON DELETE na RESTRICT/NO ACTION
je ochrana historie. Konkrétní akce byly samostatně uzavřené 2026-10-12:
všech pět ON DELETE RESTRICT / ON UPDATE RESTRICT; výměna zařízení nemění
identifikaci místa a přejmenování vyžaduje řízenou migraci. Viz kontrakt a DEC-180.

## Synchronizace a ochrana historie

- Načíst identifikace ze zdroje a ověřit úplnost, unikátnost, neprázdnost
  a přesné zacházení s klíči před zápisem lokálního stavu.
- Doplnit nové klíče idempotentním upsert, existující zachovat. Zápis
  probíhá jen do nové reference a jejího stavu, nikoli do MSSQL/view/qgis.
- Před zápisem neznámých měření musí být jejich klíče již lokálně přijaté.
  Nevytvářet klíč automaticky pouze z libovolného příchozího měření:
  tím by se obešla ochrana před překlepem/neznámým zdrojem.
- Doplnění klíčů a konkrétní PG zápis měření mohou být v jedné lokální
  transakci; vzdálené MSSQL není součástí této atomické transakce.
- Nepřítomnost klíče smí změnit source_present až po prokázaně úplném,
  úspěšném a přijatém snapshotu. Prázdný/neobvykle zmenšený soupis,
  neúplné čtení, duplicity nebo změna struktury vyžadují viditelnou chybu
  či operátorskou revizi; nesmějí hromadně vyřadit reference.
- Source_present=false není důkaz ukončení odběrného místa ani výměny.
  Nesmí mazat klíč nebo historická měření/profily/události/pravidla.
- Při výpadku zachovat poslední platný lokální stav, neznačit vše jako
  nepřítomné. Neznámé klíče odmítnout/odložit bez ztráty importního checkpointu.
  Známé klíče splňují FK; současný scheduler DB preflight zůstává samostatnou
  provozní politikou, jeho změna není součástí tohoto souhlasu.
- Případná kontrola zákazu nových měření pro nepřítomné klíče je samostatné
  pravidlo nad existencí FK; musí dovolit schválené historické doplnění.
- Nepřejmenovávat klíče při každé výměně vodoměru, nerecyklovat označení
  pro jiné místo bez historického mapování a samostatné revize.

## Postup odbavení a podmínky dokončení

### 1. Čtecí baseline — dokončeno 2026-10-12

- [x] Typ zdroje, rozsah/unikátnost identifikací a pokrytí současných FK.
- [x] Typy, kolace, nullabilita, existence navrženého cíle, referenční akce.
- [x] Základní source map: import ensure_destination_table, profiles
  rebuild_profiles, events ensure_event_tables, expected-zero a alerting ensure.
  Všechny cesty používají runtime drop_legacy_identifikace_fk; nebyly spuštěné.
- [x] Vazba na aktuální view a budoucí sémantiku odběrného místa.

Výsledek: současná data umožňují pokračovat návrhem, nikoli nasazením.
Kompletní mapa všech writerů a jejich transakčních/checkpoint hranic se
ověří při návrhu integrace v kroku 4; tento baseline ji nenahrazuje.

### 2. Uzavření datového a integračního kontraktu — dokončeno 2026-10-12

- [x] Uzavřít název/pole, referenční akce, rename/retention a viditelnost stavu.
- [x] Stanovit kritéria úplného snapshotu, odmítnutí neobvyklého poklesu a retry.
- [x] Rozhodnout požadované pořadí inicializace/synchronizace před druhy writerů;
  úplná implementační mapa entrypointů zůstává krok 4.
- [x] Stanovit požadovaná minimální práva a pravidla kompatibility helperů/ORM;
  skutečné granty a runtime chování zůstávají k ověření.
- [x] Oddělit referenci existujícího místa od časové identity fyzických zařízení.

Výsledek: konkrétní kontrakt a scénáře k revizi před implementací.

[Kontrakt verze 1](VODOMERY_LOCAL_REFERENCE_CONTRACT.md) pokrývá všechny
uvedené body: konkrétní tabulky/pole, ochranu historie, review každého úbytku
klíčů, revize při souběhu, pořadí před writery a minimální práva.
Uživatel 2026-10-12 výslovně potvrdil ON DELETE RESTRICT a ON UPDATE RESTRICT
pro všech pět FK a pravidlo řízeného přejmenování; tím se uzavírá návrhový krok 2.
Potvrzení není souhlas s produkční migrací. Nové zjištění: import filtruje neznámé
identifikace a checkpoint používá MAX(source_recid), proto návrh blokuje celý
importní commit s neznámým klíčem, aby vyšší recid nezpůsobilo jeho přeskočení.

### 3. Lokální helpery, dry-run a izolované ověření — dokončeno 2026-10-12

- [x] Připravit explicitní migrační/verify/rollback SQL kandidáty a synchronizační dry-run.
  Žádný automatický produkční create_all nebo FK migration při importu modulu.
- [x] Ověřit nový klíč, duplicity, NULL, chybný/empty/partial snapshot,
  opakování, výpadek, souběh a návrat zdroje; žádné tiché přepsání klíčů.
- [x] Na izolované kopii prověřit FK/retention, historické backfill a rollback
  — 2026-10-12, 13 kontrol prošlo; důkaz vodomery_reference_pg_rehearsal_20261012.json.
  Testování zápisů do kopie vyžaduje vymezený a schválený cíl.

Výsledek: přezkoumatelné helpery a důkazy; žádné produkční nasazení.

2026-10-12: připravený čistý planner, souborový dry-run, šest chráněných
SQL kandidátů create/add/validate/remove/verify/rollback a explicitně gated
syntetický rehearsal runner. Lokální testy a obě větve CLI smoke prošly;
viz [důkazy a meze kroku 3](VODOMERY_LOCAL_REFERENCE_REHEARSAL.md).
2026-10-12 po explicitním souhlasu proveden izolovaný PostgreSQL test v
gis_rehearsal_20261008: všech 13 kontrol FK/backfill/rollback prošlo, testovací
schema po rollbacku neexistuje. Bez produkčního zápisu či zásahu do runtime.
Navazující DB adaptér reference_store a rollback-only ověření synchronizace
prošly 21 DB kontrolami. Finální lokální sada: 41 testů passed. Po samostatném
souhlasu s odděleným odstraněním testovací části proveden skutečný souběh
dvou klientů v novém schématu kopie: zastaralý writer odmítnut, stav vítěze
ověřen, obě tabulky a schéma odstraněny a úklid potvrzen.
Důkazy: vodomery_reference_store_pg_rehearsal_20261012.json,
vodomery_reference_concurrency_pg_rehearsal_20261012.json a
vodomery_reference_store_final_unit_tests_20261012.xml pod artifacts/mereni.
SQL jsou kandidáty, ne kompletní apply runner s fill/ACL/backup gates;
tyto produkční náležitosti a runtime napojení zůstávají kroky 4/5.

### 4. Příprava aplikace a runtime integrace — source candidate dokončen 2026-10-12

- [x] Zmapovat writer entrypointy včetně manuálních/API cest;
  určit transakční hranice, opakování a checkpointy.
- [x] Připravit opt-in synchronizaci před novými klíči a kompatibilní modely.
- [x] Ověřit přesný filtr legacy helperu a opravit ensure/ORM cesty, které
  nevytvářejí znovu chybný FK do původní evidence.vodoměry.
- [x] Zachovat autorizaci, modely výpočtů, view a mapové rozhraní;
  případné změny API doprovodit inventářem a autorizačními testy.
- [x] Připravit nasazovací identitu a vymezit samostatně schvalovaný restart/start.

Výsledek: source candidate a cílené regresní testy před DB přepnutím.

Podrobná [mapa integrace a ověření](VODOMERY_LOCAL_REFERENCE_INTEGRATION.md).
446 regresních testů passed; přímý MSSQL a foreign zdroj mají stejných 64
platných klíčů. Role/consumer oprávnění ověřená read-only, oba nové cíle
zatím neexistují; jejich skutečné ownership/ACL/REFERENCES musí být ověřené
po schváleném vytvoření v kroku 5. Opt-in VODOMERY_REFERENCE_ENABLED=false,
.env nezměněný, žádná aktivace, produkční migrace ani restart.

### 5. Řízená produkční migrace — příprava/preflight hotové 2026-10-12, apply čeká

- [ ] Čerstvý audit, konkrétní souhlasy se zámky, záloha a provozní režim.
  HOST stále běží; žádné odpojování klientů/gate ani CASCADE.
- [x] Samostatně schválit vytvoření a počáteční naplnění lokální reference
  — provedeno 2026-10-12 15:04:03, nezávislý postflight 15:04:19 passed.
  Porovnat source + původní referované klíče; neznámé historické klíče
  neztratit ani neoznačit jako aktuální bez doložení původu.
- [ ] Přidat nové FK vedle starých pod odlišnými názvy, případně NOT VALID;
  VALIDATE samostatně prověřit nad všemi historickými řádky.
- [ ] Po ověření nových FK samostatně odstranit pět původních qgis FK.
  DDL a VALIDATE mají automatické zámky a vlastní timeout/recovery plán.
- [ ] Po commitu ověřit obsah, nullabilitu, FK akce a další skutečný import.

Výsledek: pět funkčních validovaných lokálních FK, nula ztracených řádků,
ověřená synchronizace; source candidate musí být nasazen ve správném pořadí.

Konkrétní [produkční runbook](VODOMERY_LOCAL_REFERENCE_PRODUCTION_RUNBOOK.md)
a gated migrační helper připravené. 68 lokálních testů prošlo a nový runner
ověřen na syntetické kopii celým průchodem i návratem. Čerstvý readonly
preflight 12:27:29 UTC: 64/59 source/old klíčů, žádná chybějící reference,
všech pět původních FK validních, cíle chybí. Backup preflight prošel,
nová záloha ještě nevytvořená. Scheduler běží; první další provozní krok
je samostatně schválené scheduler-only stop, potom nová záloha.
Vlastník je shodný s runtime účtem: sloupcové GRANT neomezují jeho implicitní
owner práva; navržená politika a zámky musí být součástí create-fill review.

Aktualizace 2026-10-12 po souhlasu se stopem/zálohou: scheduler byl již
nepřítomný, nové elevated dvojí ověření 14:37:54 prokázalo tento stav
a zachování API/dashboard/Caddy. Žádný proces nebyl tímto pokusem ukončen;
příčina dřívějšího skončení nezjištěná. Čerstvá záloha plně ověřená
14:40:09, nový after-backup preflight 14:40:46 ready. Důkazy v runbooku.
DDL/DML ještě neprovedené; další samostatný souhlas je create-fill
včetně ownership/grant policy a zámků nových objektů.

Aktualizace 2026-10-12 15:04: po potvrzeném UAC provedeno schválené
create-fill, 64 klíčů/jeden sync-state řádek/revize 1. Nezávislý readonly
postflight ověřil exact hash, sloupce, původního vlastníka, efektivní granty
a PUBLIC revoke. Pět consumer row counts a staré FK beze změny; nové FK
zatím nepřítomné. Aktivace false, scheduler neobnoven. Důkazy v runbooku.
Další dávka: samostatně schválené add-fk monitoring.Mereni_vodomery_vse.

### 6. Závěrečné ověření a předání qgis retirement

- [ ] Ověřit runtime, nové zařízení/místo, outage a historické doplnění,
  reporty, anomálie a mapy bez ztráty dat nebo doručování při testu.
- [ ] Ověřit pět nových FK bez qgis a aktualizovat schema audit.
- [ ] Dokumentovat skutečné migrace a návratové hranice po jednotlivých commitech.
- [ ] Ostatní tabulky qgis/search_path/external clients řešit nadřazeným plánem;
  odstranění celého schématu není automatickou součástí této migrace.

## Budoucí výměny měřidel

Odběrné místo uchová souvislou historii spotřeby. Fyzický vodoměr bude mít
samostatnou identitu a časově platnou instalaci na místě. Návrh instalací
musí uchovat začátek/konec platnosti, odečty, audit oprav a pravidla souběhu;
nepočítat rozdíl kumulativního stavu přes hranici dvou zařízení.

První reference neřeší historické přiřazení zařízení, SČVK slučování ani
výměnu všech médií. Nepřiřazovat historická měření dnešnímu zařízení pouze
podle shodné identifikace nebo aktuálního fid/node_id.

## Pravidla průběhu

Odbavovat po krocích; uzavřený checkbox musí mít datum a důkaz. Rozlišovat
návrh, lokální zdroj, kopii a produkci. Uživatel schválil uložení plánu a
čtecí pokračování, nikoli změnu FK akcí, produkční DDL/DML nebo restart.
Další zásah se předkládá konkrétně včetně automatických zámků a návratu.

Záznam 2026-10-12: směr zvolen, plán uložen, čtecí krok 1 dokončen.
Krok 2 uzavřen 2026-10-12 po potvrzení referenčních akcí a přejmenování;
lokální helpery a izolované důkazy kroku 3 dokončeny 2026-10-12.
Krok 4 source candidate připraven/ověřen 2026-10-12. Další je krok 5
konkrétní migrace, fill/ACL/backup gates a samostatné provozní souhlasy.
Žádná produkční implementace dosud provedena.

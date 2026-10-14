# Vodoměry: řízený produkční postup, krok 5

Datum: 2026-10-12. Stav: create-fill schválen a proveden 15:04:03 Europe/Prague;
nezávislý postflight prošel. První nový FK přidán 15:08:37 Europe/Prague
a nezávisle ověřen 15:12:23. Druhý FK přidán 15:18:51 a ověřen 15:19:19;
Třetí FK přidán 15:22:50 a ověřen 15:23:05 Europe/Prague;
Čtvrtý FK přidán 15:25:05 a ověřen 15:25:16 Europe/Prague;
Pátý FK přidán 15:27:11 a ověřen 15:27:24 Europe/Prague;
nové FK 5/5, původní FK 5/5. ADD fáze dokončená. První validace na měření
provedena 15:29:12 a ověřena 15:29:37 Europe/Prague. Druhá validace na profilech
provedena 15:32:22 a ověřena 15:32:34. Třetí validace na events provedena
15:34:18 a ověřena 15:34:30 Europe/Prague. Čtvrtá validace na expected-zero
provedena 15:38:18 a ověřena 15:38:31. Pátá validace na alert-rules provedena
15:42:42 a ověřena 15:42:58 Europe/Prague; validované FK 5/5. VALIDATE fáze dokončená.
První původní FK (měření) odstraněn 15:44:57, readonly ověřen 15:45:49;
Druhý původní FK (profily) odstraněn 16:34:11 a readonly ověřen 16:35:02;
Třetí původní FK (events) odstraněn 16:37:17 a readonly ověřen 16:37:26;
Čtvrtý původní FK (expected-zero) odstraněn 16:39:37 a readonly ověřen 16:39:47;
Pátý původní FK (alert-rules) odstraněn 16:41:21; závěrečný readonly postflight
16:43:53 Europe/Prague prošel. Původní FK 0/5, všech pět nových FK validních.
Scheduler byl po aktivaci reference spuštěn 19:11:22 Europe/Prague,
API je opět dostupné. První plánovaný import v 19:16 prošel včetně
synchronizace 64 identifikací na revizi 2 a dokončení celého quarter_hour_job;
čtecí důkaz je `artifacts/mereni/vodomery_reference_first_live_cycle_verified_20261012.json`.
Uživatel požádal
o pokračování krokem 5; konkrétní provozní zásahy se schvalují jednotlivě
dle DEC-178 a dílčího plánu.

## Provedené schválené provozní kroky 2026-10-12

### Aktivace a řízený návrat runtime

Čtecí preflight v 19:00 potvrdil 64 nezměněných klíčů MSSQL a všech pět
validních nových FK: artifacts/mereni/vodomery_reference_activation_preflight_fresh_20261012.json.
Po neúspěšném prvním volání .NET File.Replace s null backup cestou byl
helper opraven a vyzkoušen na syntetických souborech. Předchozí pokusy
prokazatelně .env nezměnily. V 19:03:13 byla nastavena jediná hodnota
VODOMERY_REFERENCE_ENABLED=true; soukromá záloha .env leží mimo repo.
Agregovaný důkaz v artifacts/mereni/vodomery_reference_activation_20261012_170313_773.json.
Nezávislé čtení reference_enabled() vrátilo true.

Windows procesní inspekce prokázala čtyřčlenný launcher/interpreter strom API.
Cílený restart API proběhl, ale ukončení čekajícího shellu ukončilo i nový
proces. API bylo ihned obnoveno samostatným běžícím start_api_dashboard.bat api
v exec session 57787. Aktuálně /health/live=ok na portu 8000/PID 13792,
dashboard PID 6140 a Caddy PID 12180 zachovány. Tuto session nezavírat Ctrl+C;
trvalost API po ukončení session je potřeba dále zkontrolovat.

Řízený scheduler-only start potvrzen 19:11:22: artifacts/mereni/
gis_scheduler_start_20261012_171122_965.json. PID 19308, čerstvý heartbeat,
jeden ověřený scheduler, všechny tři listenery zachovány. Předchozí stop
evidence je neplatná. První následný quarter_hour_job doběhl 19:16:38
Europe/Prague se stavem success; vodomery_db_import doběhl 19:16:24 se
stavem success. Read-only verify_vodomery_reference_live_cycle.py potvrdil
aktivaci, sync revizi 2 bez chyby, 64 přesných klíčů, pět platných FK,
neklesající počet měření (2 612 100 řádků) a oba dokončené běhy po startu.
API /health/live=ok, scheduler running, dashboard/Caddy listenery zachovány.
Schéma qgis nebylo smazáno; jeho vyřazení vyžaduje samostatnou kontrolu.

### Řízené spuštění scheduleru schváleno; UAC zrušeno před spuštěním

Uživatel po FK migraci požádal o řízený start scheduleru. Sdělena současná
konfigurace: VODOMERY_REFERENCE_ENABLED=false, bez automatické aktivace nové sync.
Existující start_gis_scheduler.ps1 vyžaduje úplnou elevated kontrolu identit,
jeden scheduler tree, čerstvý heartbeat a zachování tří listenerů.
Windows zrušil UAC před spuštěním helperu; žádný nový start artifact/heartbeat,
žádný procesní zásah. Souhlas s řízeným startem platí; OS viditelnost čeká na
upřesnění. Neopakovat schvalování operace, neobcházet identitní kontroly.
Po úspěšném startu zneplatnit dosavadní stop evidence. Aktivace nové reference,
API source deployment a skutečný reference-aware import zůstávají samostatně pending.

### Pátý drop-old-fk dokončen; produkční FK migrace ověřena 2026-10-12

Po schválení odstraněn pouze vodomery_alert_rules_identifikace_fkey na
monitoring.vodomery_alert_rules. Commit 16:41:21 Europe/Prague:
artifacts/mereni/vodomery_reference_drop_old_fk_alert_rules_approved_20261012.json a .jsonl.
Závěrečný nezávislý repeatable-read/read-only postflight 16:43:53 prošel:
artifacts/mereni/vodomery_reference_final_postflight_20261012.json.
Všech pět nových FK validních RESTRICT/RESTRICT/NOT DEFERRABLE; všechny původní
FK odstraněné, žádný FK v DB necílí na qgis."vodoměry". Nula sirotků ve všech
pěti tabulkách, počty řádků i typ/nullabilita/collation identifikace stejné.
Reference 64 přesných klíčů/revision 1/jeden sync řádek, owner ověřený,
sloupce a efektivní granty/PUBLIC revoke ověřeny. Původní qgis registry 59 řádků
zachovaný. Všechny evidence view a 29 konfigurovaných mapových zdrojů čitelné
(SELECT LIMIT 0, bez nové geometrické či vizuální validace); water view čte 64 řádků.
První rozšířený postflight měl passed=false kvůli chybné nové podmínce alespoň
20 view v evidence: historických 20 obnovených view bylo napříč schématy.
Všechna skutečně nalezená evidence view byla čitelná. Tento chybný artifact
vodomery_reference_final_fk_readonly_verified_20261012.json zachován;
podmínka opravena, nový úspěšný důkaz zachován samostatně. Produkce se neopakovala.
Aktivace false, scheduler nerestartován, API/dashboard/Caddy nebyly restartované.
Další příprava: konkrétní aktivace VODOMERY_REFERENCE_ENABLED=true a odděleně
potřebné procesní restart/start s ověřením kontraktu a dalšího importu/checkpointů.
Tyto provozní kroky dosud neschválené; qgis schema/search_path retirement stále zvlášť.

### Čtvrtý drop-old-fk dokončen 2026-10-12

Po schválení odstraněn pouze vodomery_expected_zero_identifikace_fkey
na monitoring.vodomery_expected_zero. Commit 16:39:37 Europe/Prague:
artifacts/mereni/vodomery_reference_drop_old_fk_expected_zero_approved_20261012.json a .jsonl.
Nezávislý readonly postflight 16:39:47 prošel:
artifacts/mereni/vodomery_reference_fourth_drop_readonly_verified_20261012.json.
Původní FK zbývá pouze na alert-rules; všech pět nových FK validních,
přesný target/actions zachován. Všechny počty consumer řádků stejné,
expected-zero 5; qgis."vodoměry" nadále 59 řádků. Reference 64 klíčů/
revision 1/jeden sync řádek; aktivace false, bez restartu, pinned source nezměněn.
Další samostatná dávka k approval: DROP pouze vodomery_alert_rules_identifikace_fkey
na monitoring.vodomery_alert_rules. Validovaný fk_vodomery_alert_rules_ident_reference
zůstává RESTRICT/RESTRICT; qgis tabulka i data zachována. Automatické ACCESS
EXCLUSIVE na consumeru může krátce blokovat čtení i zápisy/API;
lock_timeout 2s, statement_timeout 20s. Kontrola scheduleru před commitem
prodlužuje transakci. Žádná aktivace/restart; potom závěrečný readonly postflight.

### Třetí drop-old-fk dokončen 2026-10-12

Po schválení a OS UAC potvrzení odstraněn pouze
vodomery_anomaly_events_identifikace_fkey na monitoring.vodomery_anomaly_events.
Commit 16:37:17 Europe/Prague:
artifacts/mereni/vodomery_reference_drop_old_fk_events_approved_20261012.json a .jsonl.
Nezávislý readonly postflight 16:37:26 prošel:
artifacts/mereni/vodomery_reference_third_drop_readonly_verified_20261012.json.
Původní FK měření/profilů/events nepřítomné, zbývající dva intaktní; všech
pět nových FK validních, přesný target/actions zachován. Všechny počty consumer
řádků stejné, events 200596; qgis."vodoměry" nadále 59 řádků.
Reference 64 klíčů/revision 1/jeden sync řádek; aktivace false, bez restartu.
Pinned runner/candidate nezměněny. Další samostatná dávka k approval:
DROP pouze vodomery_expected_zero_identifikace_fkey na monitoring.vodomery_expected_zero.
Validovaný fk_vodomery_expected_zero_ident_reference zůstává RESTRICT/RESTRICT;
qgis tabulka i data zachována. Automatické ACCESS EXCLUSIVE na consumeru může
krátce blokovat čtení i zápisy/API; lock_timeout 2s, statement_timeout 20s.
Kontrola scheduleru před commitem prodlužuje transakci. Žádná aktivace/restart.

### Druhý drop-old-fk dokončen 2026-10-12

Po již uděleném souhlasu a následném potvrzení OS UAC dokončeno čekající
spuštění bez opakování operace: odstraněn pouze
vodomery_anomaly_profiles_identifikace_fkey na monitoring.vodomery_anomaly_profiles.
Commit 16:34:11 Europe/Prague:
artifacts/mereni/vodomery_reference_drop_old_fk_profiles_approved_20261012.json a .jsonl.
Nezávislý readonly postflight 16:35:02 prošel:
artifacts/mereni/vodomery_reference_second_drop_readonly_verified_20261012.json.
Původní FK měření/profilů nepřítomné, ostatní tři intaktní; všech pět nových
FK validních, přesný target/actions zachován. Všechny počty consumer řádků
stejné, profily 189000; qgis."vodoměry" nadále 59 řádků.
Reference 64 klíčů/revision 1/jeden sync řádek; aktivace false, bez restartu.
Pinned runner/candidate nezměněny. Další samostatná dávka k approval:
DROP pouze vodomery_anomaly_events_identifikace_fkey na monitoring.vodomery_anomaly_events.
Validovaný fk_vodomery_events_ident_reference zůstává RESTRICT/RESTRICT;
qgis tabulka i data zachována. Automatické ACCESS EXCLUSIVE na consumeru může
krátce blokovat čtení i zápisy/API; lock_timeout 2s, statement_timeout 20s.
Kontrola scheduleru před commitem prodlužuje transakci. Žádná aktivace/restart.

### První drop-old-fk dokončen 2026-10-12

Po schválení odstraněn pouze Mereni_vodomery_vse_identifikace_fkey na
monitoring."Mereni_vodomery_vse". Commit 15:44:57 Europe/Prague:
artifacts/mereni/vodomery_reference_drop_old_fk_mereni_approved_20261012.json a .jsonl.
Nezávislý readonly postflight 15:45:49 prošel:
artifacts/mereni/vodomery_reference_first_drop_readonly_verified_20261012.json.
Původní FK měření nepřítomný, ostatní čtyři původní FK intaktní; všech pět
nových FK validních, přesný target/actions zachován. Všechny počty consumer
řádků stejné, měření 2610286; qgis."vodoměry" nadále 59 řádků.
Reference 64 klíčů/revision 1/jeden sync řádek; aktivace false, bez restartu.
Pinned runner/candidate nezměněny. Verifier rozšířen o explicitní
--removed-old-table; odmítá očekávání odstranění před validací celé pětice.
Další samostatná dávka k approval: DROP pouze
vodomery_anomaly_profiles_identifikace_fkey na monitoring.vodomery_anomaly_profiles.
Validovaný fk_vodomery_profiles_ident_reference zůstává RESTRICT/RESTRICT;
qgis tabulka i všechna data zachována. Automatické ACCESS EXCLUSIVE na consumeru
může krátce blokovat čtení i zápisy/API; lock_timeout 2s, statement_timeout 20s.
Kontrola scheduleru před commitem prodlužuje transakci. Žádná aktivace/restart.

### Pátý validate-fk dokončen 2026-10-12; VALIDATE fáze uzavřená

Po schválení a potvrzení OS UAC validován fk_vodomery_alert_rules_ident_reference
na monitoring.vodomery_alert_rules. Commit 15:42:42 Europe/Prague:
artifacts/mereni/vodomery_reference_validate_fk_alert_rules_approved_20261012.json a .jsonl.
Nezávislý readonly postflight 15:42:58 prošel:
artifacts/mereni/vodomery_reference_fifth_validation_readonly_verified_20261012.json.
Všech pět nových FK convalidated=true, přesný target/actions zachován;
všech pět původních FK intaktních. Počty všech consumer tabulek stejné,
alert-rules 7. Reference 64 klíčů/revision 1/jeden sync řádek; aktivace false,
bez restartu, pinned runner/candidate nezměněny.
Další samostatná dávka k approval: DROP pouze původního
Mereni_vodomery_vse_identifikace_fkey na monitoring."Mereni_vodomery_vse".
Validovaný fk_vodomery_mereni_ident_reference zůstává jediným identifikace FK
této tabulky; RESTRICT/RESTRICT podle uzavřeného kontraktu. Nová reference
i qgis tabulka/data zachovány, žádné CASCADE, aktivace ani restart.
Automatický ACCESS EXCLUSIVE na konkrétním consumeru může krátce blokovat
čtení i zápisy/API; lock_timeout 2s, statement_timeout 20s. Kontrola identity
scheduleru před commitem prodlužuje transakci. Timeout vrací tuto DROP dávku.

### Čtvrtý validate-fk dokončen 2026-10-12

Po schválení a potvrzení OS UAC validován fk_vodomery_expected_zero_ident_reference
na monitoring.vodomery_expected_zero. Commit 15:38:18 Europe/Prague:
artifacts/mereni/vodomery_reference_validate_fk_expected_zero_approved_20261012.json a .jsonl.
Nezávislý readonly postflight 15:38:31 prošel:
artifacts/mereni/vodomery_reference_fourth_validation_readonly_verified_20261012.json.
Čtyři nové FK convalidated=true, pouze alert-rules dosud NOT VALID.
Pět původních FK intaktních, všechny počty consumer řádků stejné, expected-zero 5.
Reference 64 klíčů/revision 1/jeden sync řádek; aktivace false, bez restartu.
Pinned runner/candidate nezměněny. Další samostatná dávka k approval:
VALIDATE fk_vodomery_alert_rules_ident_reference na monitoring.vodomery_alert_rules,
historie 7 řádků, původní FK zachovaný. Automatické SHARE UPDATE EXCLUSIVE
na consumeru a ROW SHARE na referenci, běžné DML kompatibilní.
Lock_timeout 2s, statement_timeout 20s; timeout vrací jen tuto validaci.

### Třetí validate-fk dokončen 2026-10-12

Po schválení validován fk_vodomery_events_ident_reference na
monitoring.vodomery_anomaly_events. Commit 15:34:18 Europe/Prague:
artifacts/mereni/vodomery_reference_validate_fk_events_approved_20261012.json a .jsonl.
Nezávislý readonly postflight 15:34:30 prošel:
artifacts/mereni/vodomery_reference_third_validation_readonly_verified_20261012.json.
Měření, profily a events convalidated=true; zbývající dva nové FK NOT VALID.
Pět původních FK intaktních, všechny počty consumer řádků stejné, events 200596.
Reference 64 klíčů/revision 1/jeden sync řádek; aktivace false, bez restartu.
Pinned runner/candidate nezměněny. Další samostatná dávka k approval:
VALIDATE fk_vodomery_expected_zero_ident_reference na monitoring.vodomery_expected_zero,
historie 5 řádků, původní FK zachovaný. Automatické SHARE UPDATE EXCLUSIVE
na consumeru a ROW SHARE na referenci, běžné DML kompatibilní.
Lock_timeout 2s, statement_timeout 20s; timeout vrací jen tuto validaci.

### Druhý validate-fk dokončen 2026-10-12

Po schválení validován fk_vodomery_profiles_ident_reference na
monitoring.vodomery_anomaly_profiles. Commit 15:32:22 Europe/Prague:
artifacts/mereni/vodomery_reference_validate_fk_profiles_approved_20261012.json a .jsonl.
Nezávislý readonly postflight 15:32:34 prošel:
artifacts/mereni/vodomery_reference_second_validation_readonly_verified_20261012.json.
Měření i profily convalidated=true, ostatní tři nové FK NOT VALID;
pět původních FK intaktních. Počty všech consumer tabulek stejné,
profily 189000. Reference 64 klíčů/revision 1/jeden sync řádek.
Aktivace false, bez restartu, pinned runner/candidate nezměněny.
Další samostatná dávka k approval: VALIDATE fk_vodomery_events_ident_reference
na monitoring.vodomery_anomaly_events, historie 200596 řádků.
Původní FK zůstává; automatické SHARE UPDATE EXCLUSIVE na consumeru a ROW SHARE
na referenci, běžné DML kompatibilní. Lock_timeout 2s, statement_timeout 20s;
timeout vrací jen tuto validaci.

### První validate-fk dokončen 2026-10-12

Po výslovném schválení validován fk_vodomery_mereni_ident_reference na
monitoring."Mereni_vodomery_vse". Commit 15:29:12 Europe/Prague:
artifacts/mereni/vodomery_reference_validate_fk_mereni_approved_20261012.json a .jsonl.
Nezávislý readonly postflight 15:29:37 prošel:
artifacts/mereni/vodomery_reference_first_validation_readonly_verified_20261012.json.
convalidated=true pro měření, ostatní čtyři nové FK stále NOT VALID;
pět původních FK intaktních. Počty všech consumer tabulek stejné,
měření 2610286. Reference 64 klíčů/revision 1/jeden sync řádek.
Aktivace false, bez restartu, pinned runner/candidate nezměněny.
Čtecí verifier rozšířen o explicitní --validated-table (podmnožina added).
Další samostatná dávka k approval: VALIDATE fk_vodomery_profiles_ident_reference
na monitoring.vodomery_anomaly_profiles, historie 189000 řádků.
Původní FK zůstává. Automatické SHARE UPDATE EXCLUSIVE na consumeru a ROW SHARE
na referenci; běžné DML kompatibilní, některé DDL/údržba mohou čekat.
Lock_timeout 2s, statement_timeout 20s; timeout vrací jen tuto validaci.

### Pátý add-fk dokončen 2026-10-12; ADD fáze uzavřená

Po souhlasu s pokračováním přidán na monitoring.vodomery_alert_rules
fk_vodomery_alert_rules_ident_reference do evidence.vodomery_identifikace(identifikace),
RESTRICT/RESTRICT / NOT DEFERRABLE / NOT VALID, vedle původního FK.
Commit 15:27:11 Europe/Prague:
artifacts/mereni/vodomery_reference_add_fk_alert_rules_approved_20261012.json a .jsonl.
Nezávislý readonly postflight 15:27:24 prošel:
artifacts/mereni/vodomery_reference_fifth_fk_readonly_verified_20261012.json.
Všech pět nových FK má přesný target/actions a convalidated=false, všech
pět původních FK intaktních. Počty všech consumer tabulek nezměněné,
alert-rules 7. Reference 64 klíčů/revision 1/jeden sync řádek; aktivace false,
bez restartu. Pinned runner/candidate nezměněny.
Další samostatná dávka k approval: VALIDATE CONSTRAINT
fk_vodomery_mereni_ident_reference na monitoring."Mereni_vodomery_vse".
Čte historii 2610286 řádků a referenci, nemění obsah ani původní FK.
Automatický SHARE UPDATE EXCLUSIVE na consumeru, při kontrole FK také
ROW SHARE na referenci; běžné SELECT/INSERT/UPDATE/DELETE tyto zámky neblokují,
některé DDL/údržba mohou čekat. Lock_timeout 2s, statement_timeout 20s.
Při timeoutu rollback pouze této validace; limity nezvyšovat bez souhlasu.

### Čtvrtý add-fk dokončen 2026-10-12

Po souhlasu s pokračováním přidán na monitoring.vodomery_expected_zero
fk_vodomery_expected_zero_ident_reference do evidence.vodomery_identifikace(identifikace),
RESTRICT/RESTRICT / NOT DEFERRABLE / NOT VALID, vedle původního FK.
Commit 15:25:05 Europe/Prague:
artifacts/mereni/vodomery_reference_add_fk_expected_zero_approved_20261012.json a .jsonl.
Nezávislý readonly postflight 15:25:16 prošel:
artifacts/mereni/vodomery_reference_fourth_fk_readonly_verified_20261012.json.
Čtyři nové FK mají přesný target/actions a convalidated=false, pět původních
FK intaktních, nový alert-rules FK dosud nepřítomný. Počty všech pěti consumer
tabulek nezměněné, expected-zero 5. Reference 64 klíčů/revision 1/jeden sync
řádek; aktivace false, bez restartu. Pinned runner/candidate nezměněny.
Další samostatná dávka k approval: ADD NOT VALID na monitoring.vodomery_alert_rules,
fk_vodomery_alert_rules_ident_reference, stejný target/actions, původní FK zachovaný.
Automatické SHARE ROW EXCLUSIVE na consumeru i referenci, lock_timeout 2s,
statement_timeout 20s. Nullable identifikace zachovaná. Potom samostatné validace.

### Třetí add-fk dokončen 2026-10-12

Po výslovném souhlasu s další tabulkou přidán na monitoring.vodomery_anomaly_events
fk_vodomery_events_ident_reference do evidence.vodomery_identifikace(identifikace),
RESTRICT/RESTRICT / NOT DEFERRABLE / NOT VALID, vedle původního FK.
Commit 15:22:50 Europe/Prague:
artifacts/mereni/vodomery_reference_add_fk_events_approved_20261012.json a .jsonl.
Nezávislý readonly postflight 15:23:05 prošel:
artifacts/mereni/vodomery_reference_third_fk_readonly_verified_20261012.json.
Všechny tři nové FK mají přesný target/actions a convalidated=false;
pět původních FK intaktních, ostatní dva nové nepřítomné. Počty všech pěti
consumer tabulek nezměněné, events 200596. Reference 64 klíčů/revision 1/
jeden sync řádek; aktivace false, bez restartu. Pinned runner/candidate nezměněny.
Další samostatná dávka k approval: ADD NOT VALID na monitoring.vodomery_expected_zero,
fk_vodomery_expected_zero_ident_reference, stejný target/actions, původní FK zachovaný.
Automatické SHARE ROW EXCLUSIVE na consumeru i referenci, lock_timeout 2s,
statement_timeout 20s. Validace až po všech pěti ADD dávkách.

### Druhý add-fk dokončen 2026-10-12

Uživatel schválil pokračování další tabulkou. Na monitoring.vodomery_anomaly_profiles
přidán fk_vodomery_profiles_ident_reference do evidence.vodomery_identifikace(identifikace),
RESTRICT/RESTRICT / NOT DEFERRABLE / NOT VALID, vedle původního FK.
Commit 15:18:51 Europe/Prague, evidence:
artifacts/mereni/vodomery_reference_add_fk_profiles_approved_20261012.json a .jsonl.
Nezávislý readonly postflight 15:19:19 prošel:
artifacts/mereni/vodomery_reference_second_fk_readonly_verified_20261012.json.
Oba nové FK mají přesný target/actions a convalidated=false; pět původních
FK intaktních, zbývající tři nové nepřítomné. Všech pět počtů řádků nezměněných,
profily 189000; reference 64 klíčů/revision 1/jeden sync řádek. Aktivace false,
bez scheduler restartu. Čtecí verifier nyní přijímá explicitní --added-table
pro již provedené dávky; původní první postflight artifact zachován.
Další samostatná dávka k approval: ADD NOT VALID na monitoring.vodomery_anomaly_events,
fk_vodomery_events_ident_reference, stejné target/actions, původní FK zachovaný.
Automatické SHARE ROW EXCLUSIVE na consumeru i referenci, lock_timeout 2s,
statement_timeout 20s. Validace zůstává až po všech pěti ADD dávkách.

### První add-fk dokončen 2026-10-12

Po výslovném souhlasu uživatele přidán na monitoring."Mereni_vodomery_vse"
fk_vodomery_mereni_ident_reference do evidence.vodomery_identifikace(identifikace),
ON UPDATE RESTRICT / ON DELETE RESTRICT / NOT DEFERRABLE / NOT VALID.
Commit 15:08:37 Europe/Prague, journal a výsledek:
artifacts/mereni/vodomery_reference_add_fk_mereni_approved_20261012.jsonl a .json.
Nezávislý read-only/repeatable-read postflight 15:12:23 prošel:
artifacts/mereni/vodomery_reference_first_fk_readonly_verified_20261012.json.
Definice/target/actions/nevýchozí validace ověřeny; všech pět původních FK
intaktních, ostatní čtyři nové FK nepřítomné. Počty všech consumer tabulek
nezměněné, měření 2610286; reference 64 klíčů/revision 1/jeden sync řádek.
Aktivace false, scheduler nerestartován. Připravený zvýšený launcher
scripts/database/invoke_water_reference_phase.ps1 zachovává stejné gates,
vyžaduje konkrétní action/table/confirm a nový výstup.
Další samostatná dávka k approval: add-fk pro monitoring.vodomery_anomaly_profiles,
fk_vodomery_profiles_ident_reference se stejným target/actions/NOT VALID,
vedle původního FK. Automatické SHARE ROW EXCLUSIVE na consumeru i referenci,
lock_timeout 2s, statement_timeout 20s. Validace až po všech pěti ADD dávkách.

Uživatel výslovně schválil scheduler-only stop i novou zálohu. Původní stop
helper odmítl zastaralý heartbeat před zastavením procesu. Následná elevated
kontrola nezjistila scheduler vůbec; všechny čitelné Python identity
zkontrolované dvakrát. Nevydáváme to za provedený kill: proces už byl nepřítomný,
příčina předchozího skončení není tímto auditem zjištěná.

Důkaz skutečného klidového stavu:
artifacts/mereni/water_scheduler_already_absent_20261012_123754_725.json,
14:37:54 Europe/Prague, mode=already_absent_verified, stop_performed=false.
API 8000/PID 4316, dashboard 8001/PID 6140 a Caddy 2019/PID 12180 zachovány.
Readonly DB kontrola ukázala sedm idle spojení a nula otevřených transakcí.

Záloha dokončená 14:40:09 Europe/Prague, 343023403 bytes, SHA-256
3a73bcb43dea86f26bc6bba134b666d1d866df81d8bcce0905eda6df738dc4c6.
TOC, checksum a úplné dekódování ověřené, owners/ACL/comments/sequences retained.
Privátní manifest mimo repository:
C:/Users/tra/AppData/Local/monitorovaci_platforma/recovery/gis_recovery_final_20261009/production_before_gis_20261012_123935.manifest.json.
Agregovaný log: artifacts/mereni/water_reference_backup_20261012_123934_782.jsonl.
Backup helper znovu ověřil živou nepřítomnost scheduleru po dekódování.

Nový čtecí preflight po záloze:
artifacts/mereni/vodomery_reference_preflight_after_backup_20261012.json,
14:40:46 Europe/Prague, apply_ready=true, klíče/ownership/FKs stejné.
Tento plan a jeho hash používat místo dřívějšího running-runtime preflightu.
Aktivace zůstává false, žádné produkční DDL/DML, FK změna nebo restart.
Další krok: samostatně schválené create-fill dvou tabulek/64 klíčů a sync řádku.

Následný souhlas uživatele s create-fill přijat 2026-10-12. První elevated
spuštění zrušil Windows UAC před startem helperu; readonly kontrola potvrdila
neexistenci obou cílů. Pokus v běžné relaci zachoval všechny původní gates
a odmítl neúplně čitelné procesní identity před DB spojením
(scheduler_reappeared_or_identity_unreadable, commit_state=not_started).
Žádný create-fill journal ani cílová tabulka zatím nevznikly; nejde o
nejasný committed výsledek. Souhlas s operací platí, k provedení je potřebná
zvýšená relace s potvrzeným OS dialogem. Není povolené vypnout live-stop guard.
Readonly postflight helper verify_vodomery_reference_create_fill.py je připraven
pro ověření obsahu, vlastnictví, PUBLIC ACL a efektivních grantů po commitu.

### Create-fill dokončen 2026-10-12

Uživatel potvrdil pokračování s platným souhlasem. Nový UAC pokus tentokrát
potvrzen a create-fill provedeno v běžně gated zvýšené relaci. Obě tabulky
vytvořené a naplněné: 64 klíčů, jeden sync řádek, revision=1, všechny klíče
source_present=true. Ownership původního registry vlastníka i navržené
granty pro runtime ověřené; PUBLIC přístup k oběma novým tabulkám odebraný.
Limit role izolace uvedený níže zůstává platný (owner = runtime).

Commit: artifacts/mereni/vodomery_reference_create_fill_approved_20261012.json,
15:04:03 Europe/Prague. Nezávislé repeatable-read/read-only ověření:
artifacts/mereni/vodomery_reference_create_fill_readonly_verified_20261012.json,
15:04:19 Europe/Prague, passed=true. Exact key hash/sloupce/owner/granty sedí,
počty všech pěti consumer tabulek stejné jako after-backup baseline,
původní FK intaktní, nové FK nepřítomné. Aktivace false, žádný restart.
Předchozí zrušený pokus neprovedl DB zápis a nezpochybňuje tento nový důkaz.

Další konkrétní dávka k samostatnému schválení:
add-fk na monitoring."Mereni_vodomery_vse", nový
fk_vodomery_mereni_ident_reference → evidence.vodomery_identifikace(identifikace),
ON DELETE RESTRICT / ON UPDATE RESTRICT / NOT DEFERRABLE / NOT VALID.
Původní FK zůstane; VALIDATE je následující samostatný zásah.
Automatické SHARE ROW EXCLUSIVE zámky na measurement tabulce i referenci
blokují konkurenční zápisy, dovolují běžné SELECT. lock_timeout 2s,
statement_timeout 20s; žádná explicitní ochranná DB lock/gate.

## Konkrétní podklady

- Helper: scripts/database/migrate_vodomery_reference.py.
- Aktuální preflight: artifacts/mereni/vodomery_reference_production_preflight_verified_20261012.json,
  2026-10-12 12:27:29 UTC je předchozí baseline; aktuální after-backup plan výše.
  Při změně helperu/candidate vzniká nový plan/hash.
- SHA-256 helperu: 3dd55990e1f024ac52b2d464c617610f2d9d8e8276a548fc86146eaf518fc3f5.
- Source candidate manifest: artifacts/mereni/vodomery_reference_integration_candidate_manifest_20261012.json.
- Lokální bezpečnostní/planner/runtime testy: 68 passed,
  artifacts/mereni/vodomery_reference_production_gates_verified_20261012.xml.
- Pozitivní izolovaný průchod skutečnou phase logikou (syntetické namespace,
  stejná schválená kopie, kompletní rollback):
  artifacts/mereni/vodomery_reference_production_runner_rehearsal_20261012.json.
  Create/fill/owner/grants, pět add/validate/drop-old/restore-old/remove-new
  operací a původní FK/data roundtrip prošly. Při přípravě opraveny chyby
  mapování quoted namespace a source-name dat v testovacím adaptéru;
  odmítnuté pokusy končily rollbackem, žádný produkční apply.

Preflight potvrzuje 64 platných zdrojových klíčů, všech 59 původních qgis
klíčů pokrytých, nula neznámých odkazů v pěti tabulkách. Současné počty:
Mereni_vodomery_vse 2610286, profily 189000, události 200596,
expected-zero 5, alert-rules 7 (NULL identifikace u obecných pravidel).
Všech pět starých FK validních, nové FK i oba cíle zatím chybí.
Počty jsou čtecí snapshot, ne tvrzení o zastaveném scheduleru.

Zálohovací preflight prošel: existující chráněná externí složka,
portable pg_dump/pg_restore 18.2 a čitelnost dumpovaných tabulek. Nová
záloha ještě není vytvořená. Zálohovací helper zachová owners/ACL/comments/
sequences, ověří TOC, SHA-256 a úplné dekódování archivu bez restore do DB.

## Vlastnictví a oprávnění k revizi před create-fill

Návrh: oba nové cíle převezmou existujícího vlastníka qgis.vodoměry;
preflight prokázal dostupnost owner role, CREATE v evidence a shodu vlastníka
s runtime účtem. Nevytvářet role ani měnit ownership/ACL existujících objektů.

Pouze na nových tabulkách REVOKE ALL FROM PUBLIC. Runtime dostane SELECT,
INSERT a REFERENCES reference, UPDATE pouze last_seen_at/source_present;
stavová tabulka SELECT/INSERT/UPDATE. Nekopírovat libovolné staré write ACL
a nezpřístupňovat registry veřejně. API/view zůstávají na stávajícím připojení.

Protože runtime účet je současně vlastník, **tyto granty mu neodeberou
implicitní vlastnická práva DELETE/TRUNCATE/změny klíče**. Helper tyto
operace nedělá, FK chrání používané klíče, ale úplná izolace rolí tím není
zaručená. Pokud je požadovaná DB-enforced separace i pro nereferované klíče,
musí být před vytvořením navržená samostatná role/ownership politika;
taková změna není součástí tohoto automatického návrhu.

Create-fill se schvaluje včetně této politiky. Po vytvoření ověřit skutečné
ownership, ACL a oprávnění, nejen popis GRANT. Žádný grant do existující
evidence.v_VODOMĚRY nebo starých consumer tabulek se tímto helperem nemění.

## Sekvence provozních operací

1. Samostatně schválit **scheduler-only stop**. Použít existující
   scripts/database/stop_gis_scheduler.ps1 -Stop -Confirm STOP_SCHEDULER_ONLY
   v zvýšené lokální relaci. Helper prokáže čerstvou identitu, idle scheduler,
   dostatečný čas do dalšího jobu, zastavení správného process tree a zachování
   API/dashboard/Caddy listenerů. HOST/PostgreSQL zůstává běžet.
2. Samostatně schválit novou úplnou zálohu přes backup_gis_production.py backup,
   --confirm BACKUP_PGDATABASE a nové --stop-evidence. Výstup mimo repo
   v existující chráněné LOCALAPPDATA recovery složce. Dump má vlastní
   read-only transakci a ACCESS SHARE zámky; lock-wait 2s. Žádný restore.
3. Samostatně schválit **create-fill**: dvě nové lokální tabulky, 64 ověřených
   klíčů a jeden sync-state řádek, ownership a granty výše. Vše v jedné krátké
   transakci, source načtený před DDL/zápisovým zámkem. žádné consumer DML.
4. Samostatně schválit **add-fk pro jednu konkrétní tabulku**; opakovat pětkrát.
   Nový pojmenovaný FK je NOT VALID vedle původního a ihned chrání nové zápisy.
5. Samostatně schválit **validate-fk pro jednu tabulku**; opakovat pětkrát.
   Ověří historii, přesný target/actions a počet řádků před/po.
6. Až jsou všechny nové FK validované, samostatně schválit **drop-old-fk pro
   jednu tabulku**; opakovat pětkrát. Zachovat všechna data, nové FK a qgis tabulku.
7. Nezávislý readonly postflight: pět validovaných RESTRICT/RESTRICT FK bez
   qgis, nulové sirotky, nullabilita, obsah/reference state, ownership/ACL,
   stávající view/map sources. Teprve potom předložit konkrétní aktivaci
   VODOMERY_REFERENCE_ENABLED a potřebný procesní restart/start samostatně.
   Další skutečný import a checkpointy musí být ověřené po aktivaci.

Během tohoto okna neprovádět manuální water-meter write operace z API,
dashboardu ani externího SQL klienta. API zůstává dostupné; nepřidávat
connection gate, ochranné LOCK TABLE, odpojování klientů nebo query cancel.
Pokud vznikne jiný writer či změna preflightu, nepokračovat naslepo.
UAC je lokální zvýšení pro ověření identity scheduleru, nikoli autorizace
DB migrace. Stará stop evidence se po restartu nepoužívá.

## Automatické zámky a limity

- CREATE/PK/ownership/ACL se týká pouze nových objektů; nepřepisuje consumer data.
- ADD FOREIGN KEY: SHARE ROW EXCLUSIVE na consumeru i referenci.
- VALIDATE FK: SHARE UPDATE EXCLUSIVE na consumeru; čte historii a cílovou
  referenci. Nejde o lock-free operaci; čtení a běžné DML mají jiné
  kompatibility než ADD/DROP.
- DROP CONSTRAINT: ACCESS EXCLUSIVE na konkrétním consumeru; může krátce
  blokovat i jeho čtení, včetně některých API požadavků.

Ověřeno podle [PostgreSQL ALTER TABLE](https://www.postgresql.org/docs/18/sql-altertable.html).
Pracovní limity jednotlivého příkazu: lock_timeout=2s, statement_timeout=20s.
Při timeoutu rollback pouze dané fáze; před zvýšením limitu znovu projednat
rozsah/zámky. Validaci nad 2,6 miliony měření nelze garantovat do 20s.
Externí kontrola stopevidence před commitem také prodlužuje dobu transakce.
Žádná explicitní ochranná DB lock strategie není povolená.

## Gating helperu a příkazy

Každý apply vyžaduje --plan, --plan-sha256, --stop-evidence, --backup-manifest,
správný --confirm a kromě create-fill také --table ze schválené pětice.
Příslušná potvrzení:

| Operace | Confirm |
|---|---|
| create-fill | CREATE_FILL_VODOMERY_REFERENCE |
| add-fk | ADD_VODOMERY_REFERENCE_FK |
| validate-fk | VALIDATE_VODOMERY_REFERENCE_FK |
| drop-old-fk | DROP_OLD_VODOMERY_FK |
| restore-old-fk | RESTORE_OLD_VODOMERY_FK |
| remove-new-fk | REMOVE_NEW_VODOMERY_FK |

Potvrzovací hodnotu nepoužívat bez souhlasu s konkrétní operací/tabulkou.
Souborový hash spojuje approval s přesnými podklady; sám není approval.
Runner před DB spojením ověřuje plán, vlastní hash a candidate manifest,
správné připojení, živý scheduler stop a novou plně ověřenou zálohu po stopu.
Znovu kontroluje stop před commitem. Create-fill odmítá existující cíle,
změnu klíčů či ownership; běžný apply není implicitní resume.
Nové výstupy jsou pouze pod artifacts a nesmějí přepsat existující soubor.
Před apply se otevře journal; chyba po commitu může mít commit_state=committed
nebo vyžadovat ověření. Nikdy neopakovat nejasný výsledek bez readonly auditu.

## Návratové hranice

Selhání uvnitř jedné transakce vrací její DDL/DML. Předchozí committed fáze
zůstávají; není globální rollback celé migrace. Oba registry se automaticky
nemažou ani při přerušení.

Před odebráním starých FK lze po samostatném schválení odstranit nový FK,
jen pokud všech pět původních FK dál existuje a je validních. Po přepnutí
restore-old-fk nejdřív přidá a validuje původní vazbu v jedné transakci.
Nový FK pak smí remove-new-fk odstranit až po ověření všech pěti starých.
Pokud consumer mezitím obsahuje klíč absentní v qgis, restore validace selže;
data se nemažou a nový FK zůstává. Pro navazující datum/identity opravy
je nutná samostatná data migration, nikoli CASCADE nebo oprava naslepo.

Schema qgis, search_path a ostatní objekty se tímto krokem neodstraňují.

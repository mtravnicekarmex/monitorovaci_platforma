# SESSION_NOTES.md

Purpose: short current project baseline and handoff for
`monitorovaci_platforma`. Detailed historical entries are stored in
`archive/`.

## Current baseline

Date: 2026-09-09

- Production surfaces are the scheduler from `main.py`, FastAPI from
  `services/api/main.py`, Streamlit from `moduly/apps/dashboard/login.py`, and
  Caddy using the tracked root `Caddyfile`.
- `frontend_next/` remains experimental and is not the production dashboard.
- Durable operating rules are in `../../AGENTS.md`.
- Durable architecture and product decisions are in
  `../decisions/DECISIONS.md`.
- Work status is tracked in `../work/ACTIVE.md`, `../work/BACKLOG.md`,
  `../work/BLOCKED.md`, and `../work/COMPLETED.md`.
- Plans retain stable thematic paths under `../plans/`; lifecycle state does
  not move a plan between directories.

## Active handoff

### 2026-12-09 – Dávková oprava přenastavených čítačů plynoměrů

- Po potvrzení správce byly porovnány zdrojové odečty AREAL a opravena
  měření Bk_P1 a K_P1 z 1. prosince, K_P5 ze 4. prosince a L2-L3_P1
  až P5 a P8 od 7. prosince. První odečet po každém zásahu má
  `reset_detected=true`, `platne=true` a `delta=NULL`. Další intervaly
  vycházejí z po sobě jdoucích fyzických odečtů. Přesné hranice zachovává
  import i opakované sestavení při revizi v `plynomery_db_vse.py`.
- V jedné transakci se uzavřelo 271 čekajících položek a opravily se i dva
  předchozí verdikty o odběru při samotném skoku. Při kontrole z nového
  spojení čekalo 0 položek plynu, 11 vody a 0 tepla. Přepočet dotčených
  skóre a událostí zachoval všech 111 existujících záznamů o doručení
  výstrah pro těchto devět měřidel.
- Předchozí řádky jsou ve dvou ověřených kopiích v chráněných adresářích
  záloh pod názvem `plynomery_counter_adjustments_before_20261209T080634Z.json.gz`.

### 2026-12-09 – Kontrola stavů v reportech vodoměrných větví

- Odeslaný denní report za 2026-12-08 obsahoval u Bk_V2 po návratu
  z nulových odečtů celou hodnotu čítače v jediném intervalu. Ověřený
  přepočet činí 0,018 m³ místo 64,088 m³.
- Denní, týdenní i měsíční sestavení používá [kontrolu podle stavů](../architecture/MEASUREMENTS.md#vodomery).
  Opravené PDF za 2026-12-08 je v `artifacts/reports/`. Produkční plánovač
  načte změnu při příštím standardním restartu.
- Prošlo 324 cílených testů. Kontrola zahrnula text opraveného PDF, sestavení
  za týden od 2026-11-30 a za listopad 2026 i přenos opravy z 2026-12-08
  do obou souhrnných sestav. Opakované odeslání ani zápis do databáze neproběhly.

### 2026-11-27 – Nasazený formát místností s podtržítkem

- Podle DEC-258 byla provedena [migrace](../plans/database/MISTNOST_ID_PREZNACENI_2026-11-27.md).
  Zůstalo 123 položek číselníku, včetně dvou venkovních. Všech 11 vrstev
  s postupným zadáním zařízení přijímá čekající umístění. Číselník a 17
  vrstev mají generovaný kód.
- Záloha má dvě ověřené kopie. Nácvik, kontrola po commitu, kontrola mapových
  služeb a 343 cílených testů prošly. Kontrola lokálních formulářů v projektu
  QGIS vyžaduje přístup k používanému projektu.

### 2026-11-27 – Automatické párování postupně zakreslených místností

- Po záloze se dvěma ověřenými kopiemi byla nasazena
  `scripts/database/resolve_pending_room_locations.sql` podle DEC-257.
  NULL nahradilo 22 kódů u racků, 26 u plynovodních a 54 u vodovodních
  uzlů. Kontrola z nového spojení ověřila všechny vazby i zachování ostatních
  údajů ve třech vrstvách a kontrolovaných návazných tabulkách a pohledech.
- Nácvik s rollbackem ověřil postupné vložení a přejmenování místnosti.
  Ve dvou spojeních na zkušebních tabulkách prošla obě pořadí zápisu při
  READ COMMITTED i opakování transakce při REPEATABLE READ. Prošlo 69 cílených
  testů a ověření pozdějšího přiřazení přes SQLAlchemy s rollbackem.

### 2026-11-27 – Plán přeznačení místností

- [Migrační plán](../plans/database/MISTNOST_ID_PREZNACENI_2026-11-27.md) podle DEC-256.
  Čtecí projekce nad 29 tabulkami nenašla kolizi formátu s podtržítkem.
  Zahrnuty jsou také vazby přes rack a místnosti v uzlech topení.
- Před implementací zbývá posoudit 102 řádků mimo číselník ve třech tabulkách
  s `mistnost_id` a další umístění zdvihací plošiny. Produkční schéma a data
  stále používají původní označení.

### 2026-11-27 – Vzduchové přípojky VZT

- Po ověření dvou kopií zálohy a zkoušce s rollbackem byla nasazena
  `scripts/database/create_vzt_rozvody_uzly.sql` podle DEC-255. Nová vrstva
  je prázdná. Všechny tři jednotky mají čtyři vzduchové přípojky zatím NULL.
- Nové spojení potvrdilo čtyři cizí klíče, zachování dosavadních hodnot VZT,
  pohledu i rozvodů. Zkouška ověřila oba významy místnosti, stav klapky,
  odmítnutí dvojího obsazení uzlu, odpojení a nové přiřazení. Přes SQLAlchemy
  prošel zápis s rollbackem. Prošlo 40 testů mapových služeb a hygieny repozitáře.

### 2026-11-24 – Revize mapy databáze a modelů SQLAlchemy

- Obě části [mapy databáze](../inventories/database.md) jsou obnovené z živých
  katalogů. PostgreSQL má 123 běžných a 5 zahraničních tabulek, MSSQL 16 tabulek.
  Export PostgreSQL zachovává připojenou část MSSQL. Mapa uvádí odloženou kontrolu
  obou vazeb z konců chladivového potrubí na uzly při dokončení transakce.
- Revize 17 modulů našla chybějící model `evidence."VZT ROZVODY"` a dvě
  nerozřešitelné vazby rolet na místnost. Po opravě prošlo čtení přes všech
  127 aplikačních modelů PostgreSQL a 16 modelů MSSQL. Sloupce, jejich typy,
  povinnost vyplnění a fyzické primární klíče odpovídají katalogům.
  `postgis.spatial_ref_sys` je výjimka podle DEC-222.
- Modely chlazení označují hodnoty vyplňované triggery. Pro přímý zápis přes
  ORM se jejich načtení odkládá za dokončení příkazu. U již načteného zařízení,
  které přepočet ovlivnil zápisem do jiné tabulky, lze použít `Session.refresh()`.
  Kontrola obou okruhů, osmi uzlů a čtyř úseků potvrdila shodu konců,
  větví, směrů a dostupnosti s výpočtem. Všech 16 triggerů chlazení je aktivních.
- Modely rozvodů doplňují katalogová omezení pro uzly, větve a směry. Modely
  měření doplňují serverové výchozí hodnoty a generování identity u revizí
  odlehlých hodnot kalorimetrů. Prošlo 80 cílených testů. Audit databáze byl čtecí.
- Rozdíly mimo nové vrstvy: pět zahraničních tabulek PostgreSQL a čtyři tabulky
  MSSQL používají identitu mapperu bez fyzického primárního klíče. Celkem 19
  pojmenovaných kontrol PostgreSQL nemá stejně pojmenovaný protějšek v ORM
  (identifikace a synchronizace vodoměrů, historie větví SČVK, mapové vrstvy
  a revize). Katalog MSSQL navíc vynucuje sedm unikátních kombinací sloupců
  u šesti tabulek zařízení a míst měření, které jejich modely nedeklarují.

### 2026-11-24 – Automatický přepočet chladivové sítě

- Po ověření dvou kopií zálohy a zkouškách s rollbackem byla nasazena migrace
  `scripts/database/recompute_chladivova_sit.sql` podle DEC-254.
- Všechny čtyři pilotní úseky dostaly obě přípojky a větev. VZT 5 i oba
  úseky jejího okruhu mají `bez_chladu = TRUE` kvůli uzavřenému úseku 1.
  Vnitřní jednotka 7 a její potrubí mají NULL při nezadaném stavu zdroje.
- Ověřeny byly záložní zdroj, paralelní potrubí, slepá odbočka, otočení
  geometrie, uzávěry, nejednoznačné napojení i přesun zařízení. Nové spojení
  po commitu potvrdilo výsledky i zachování vstupů a stavů topení a vody.

### 2026-11-24 – Chladivová síť pro ruční zadávání

- Po záloze se dvěma ověřenými kopiemi byla nasazena migrace
  `scripts/database/create_chladivova_sit.sql`. Tři nové tabulky jsou prázdné.
  VZT i klimatizace mají okruh, přívodní a vratný uzel a stav chlazení.
  Venkovní jednotka má navíc ruční příznak `mimo_provoz`. Viz DEC-253.
- Zkouška s rollbackem ověřila postupné vyplnění, odmítnutí cizího nebo
  shodného uzlu, změnu označení okruhu i zachování výsledků topení.
  Po commitu proběhla kontrola obou pohledů a pěti mapování SQLAlchemy.
- Další krok je zadání prvních okruhů, uzlů, úseků a přípojek v QGIS.
  Automatické přepočty chlazení přijdou až poté.

### 2026-11-24 – Ohřev VZT

- Po ověření dvou kopií zálohy byla nasazena migrace
  `scripts/database/add_vzt_zpusob_ohrevu.sql`. Obě existující VZT mají
  `topny_okruh`; hodnoty dosavadních sloupců i výsledky sítí byly shodné
  před migrací a po kontrolním přepočtu. Nové spojení ověřilo stav i přes ORM.
- Nácvik s rollbackem ověřil elektrickou VZT s `bez_tepla = NULL` při
  přepočtu, neplatné kombinace, ztrátu tepla po zavření uzlu a odpojení
  i obnovení okruhu při změně režimu. Viz DEC-252.

### 2026-11-24 – Project instruction reorganization

The root instructions now fit the default 32 KiB Codex budget. For component
paths and domain rules, use the [documentation index](../README.md).
The history index below links the two rollout records moved from the root.

### 2026-11-23 – Průtočné cesty v topných okruzích

- Nasazena migrace `scripts/database/require_complete_heating_paths.sql`
  podle DEC-250. Se zavřeným přívodem bojleru 3 mají jeho úseky 287 a 288
  `bez_tepla = true`, společná zpátečka 285 má `false`. Otevření přívodu
  i uzavření samotné zpátečky prošlo zkouškou s rollbackem.
- V `F_UT1` je na úplných cestách 194 z 208 úseků. Ke kontrole jsou
  radiátory s fid 1, 8, 9, 15 a 29. Jejich evidované přívody leží na
  dosavadních zpátečkových větvích. Dočasné prohození přípojek při zkoušce
  obnovilo všech 208 úseků. V provozních datech se přípojky neměnily.

### 2026-11-23 – Vodovodní přípojky bojlerů

- Nasazena migrace `scripts/database/connect_bojlery_to_water.sql`. Po commitu
  mělo všech 33 teplých úseků a jeden cirkulační úsek `bez_vody = false`.
  Elektrický bojler zásoboval 11 úseků s předpokládanou TUV, výměník 22
  s dostupnou TUV a cirkulaci. Úsek 226 má oba konce v uzlu 189 a směr NULL.
- Nácvik s rollbackem ověřil odpojení, změnu zdroje, uzavření vstupu,
  výstupu i vratné větve a výpadek ohřevu. Studené a požární potrubí mělo
  při nasazení shodné hodnoty všech dosavadních sloupců.

### 2026-11-23 – Povinný typ vodovodního uzlu

- Sloupec `evidence.vodovodni_uzly.typ` má omezení `NOT NULL`. Všech 339
  stávajících uzlů mělo typ vyplněný. Po nasazení PostgreSQL v novém spojení
  odmítl testovací vložení s `typ = NULL` s kódem `23502`.

### 2026-11-23 – Bojlery a topná síť

- Nasazena migrace `scripts/database/create_bojlery.sql` podle DEC-248.
  Nové připojení ověřilo prázdnou tabulku, všech 19 sloupců přes ORM,
  čtyři cizí klíče, čtyři aktivní triggery a vazby používané při průchodu sítí.
- V transakci s rollbackem samotný výměník obnovil cestu do zpátečky.
  Zavření uzlu změnilo jeho stav na bez tepla. Přepnutí na elektřinu
  odebralo cestu z okruhu a nastavilo stav na NULL. Vložení elektrického
  bojleru nepřepočítalo potrubí.

### 2026-11-23 – Přepočet topné sítě při přepojení VZT

- Na `evidence."VZT"` je aktivní `trg_recompute_topeni_from_vzt`. Po vložení,
  smazání nebo aktualizaci `node_id_privod` či `node_id_zpatecka` spouští
  stávající přepočet jednou za SQL příkaz.
- Při nácviku s rollbackem obě přepojení, vložení i smazání přepočítaly
  všech 230 úseků. Aktualizace `typ` přepočet nespustila. Nasazení uložilo
  pouze definici triggeru a nové spojení ověřilo jeho aktivní stav.

### 2026-11-20 - Posuvné dveře

- V PostgreSQL vznikla prázdná tabulka `evidence."POSUVNÉ DVEŘE"` podle
  `evidence."SEKČNÍ VRATA"`. Po commitu čtecí kontrola potvrdila všech deset
  sloupců v pořadí předlohy, PK, vlastní sekvenci `posuvne_dvere_fid_seq`,
  vypočtený `mistnost_id`, FK na místnosti a polygonovou geometrii SRID 3857.
- Migrace `scripts/database/create_posuvne_dvere.sql` prošla nácvikem
  s rollbackem. Před nasazením byly ověřeny dvě kopie plné zálohy.
  ORM model `EvidencePosuvneDvere` prošel čtením z nové tabulky.

### 2026-11-18 - Water email pilot deployed on the main station

- Outlook SMTP accepted the selected synthetic review attachment and the
  first daily water-alert report for 2026-11-17. The registered Windows task
  returned 0. Repeating the daily command returned `already_accepted`.
- `WaterAlertPilotDaily` runs at 08:00 Prague time under the interactive
  local account and sends only to `O_EMAIL`. The first clock-triggered run
  is due 2026-11-19. Production alert data is rendered locally.
  [Pilot operation](../plans/monitoring/WATER_CONSUMPTION_SUPERVISION_AGENT_DESIGN_2026-11-11.md)

### 2026-11-18 - Water AI isolation: MXC file probe

- Four loopback controls compared the default environment to an explicitly
  empty selection in SDK/runtime 0.169.0. With zero environments the
  synthetic workspace instruction marker disappeared. Turning off goals and
  sleep reduced declarations from 19 to 15. Empty client tools and capability
  roots left the same 15, with automatic tool choice. One separate real
  synthetic turn produced a structurally valid draft for human review. Its
  500-character event summary ends mid-word. The draft is linked from the
  water AI review cases. Live evidence integration remains open.
- A loopback receiver inspected the synthetic adapter's first Responses
  request in four SDK 0.169.0 runs. Switching off `view_image` removed its
  declaration from `functions.exec` (20 declarations to 19). With the tool
  enabled, MXC file rules `read` and `deny` produced the same tool catalog.
  Other declarations include patch, MCP resource and collaboration tools.
  The fixture stopped before inference. Enforcement at execution remains
  unverified. See the water agent design for the results and probe.
- Follow-up with SDK 0.169.0 located error `-32603` at `thread/start`
  while loading `AGENTS.md` (Windows error 5). Setting
  `project_doc_max_bytes=0` for the synthetic thread restored startup.
  All six subsequent image checks completed. Both explicitly readable files
  (inside and outside the workspace) yielded the exact synthetic number.
  Both deny cases returned `ACCESS_DENIED` with zero completed image calls.
  Switching the image tool off on a readable fixture returned `UNAVAILABLE`.
  The layer responsible for the deny result remains unverified.
- Codex CLI 0.169.0 started a synthetic Windows MXC sandbox command. With a
  named filesystem profile, the allowed synthetic file was readable and two
  explicitly denied files (one inside and one outside the workspace) returned
  access denied. This tests those paths for sandboxed commands, not blanket
  denial of every other path or tools running in the app server.
- In the initial test, two synthetic SDK `view_image` probes both
  ended in `InternalRpcError`; neither produced an image-access result. The
  intended positive control therefore failed at that checkpoint. Live
  water evidence remains disconnected. See the water
  agent design for test details and the retained synthetic probe location.

### 2026-11-13 - First water-alert AI interpretation design

- Synthetic isolation follow-up: `view_image` accessed an external test image
  before it was explicitly disabled; the same test did not obtain it after.
  Same-thread MCP inventory is now checked before the prompt, rejecting any
  server, pagination, error or unverified SDK version. Actual inventory had
  zero servers and a deliberately unreachable configured test server was
  detected. A synthetic draft passed; 45 focused tests passed. Built-in MCP
  listings remain and full read/tool isolation is not established: live water
  data remains disconnected.
- `local_monitoring_agents/water_codex_synthetic.py` supports only a fixed
  synthetic case. Real Codex returned a structurally valid draft; 43 focused
  tests passed. A harmless file-access challenge did not return its marker,
  but invoked built-in MCP resource-list tools despite disabled shell/apps/
  plugins. The post-hoc tool-item check cannot prevent such calls. Do not wire
  live water evidence until pre-execution tool/resource isolation is verified.
- User specified Codex for the main station. Isolated `openai-codex` 0.169.0
  SDK and its runtime under `artifacts/runtime/water-codex-sdk-test/` found a
  signed-in account and completed an ephemeral read-only synthetic OK probe.
  This is not yet a production dependency or water-evidence integration.
  Restrict and verify actual tool/file access before using live evidence;
  read-only mode alone does not prove read isolation. See DEC-246.
- User selected the `agents/` approach from GitHub Tr5-base, inspected at
  commit `5bfcc2500140c195891665b525933ac29c6531ee`. It supports Claude and
  Codex SDKs; its current profiles use Claude. Claude CLI reports logged in,
  while both SDK packages are missing from the project Python. Plan the water
  agent's narrowly scoped SDK adapter and verify its runtime before inference.
- Prepared seven provider-neutral synthetic review cases and a human review
  rubric in `../plans/monitoring/WATER_AI_INTERPRETATION_REVIEW_CASES_2026-11-13.md`.
  User was asked whether to use an external AI API, a local model, or first
  compare options. Provider choice remains pending. The inspected process and
  local `.env` had no OPENAI_API_KEY, ANTHROPIC_API_KEY or OLLAMA_HOST key;
  `ollama` was not found on PATH. No secret values were shown.
- User confirmed the 90-day baseline window for the first version; continue
  with actual AI interpretation preparation and human review.
- User requested a longer historical usual-behavior summary. Evidence v7
  includes up to 90 days before each active alert, grouped by weekday and
  day/night, based on historical active-output-model scores. Coverage remains
  unverified and invalid samples are counted. Ten active summaries were
  available in a 2.5-second read-only full-package sample; 40 focused tests
  passed. This does not evaluate the entire meter history or call an AI model.
- User suggested evaluating complete meter history. A read-only three-meter
  count sample found 6,228–20,473 scored intervals per meter versus 647 in
  seven days. Full-history count/range queries took 292–3,227 ms; seven-day
  counts took 13–26 ms. The unequal query shapes and uncontrolled cache limit
  comparison; Python loading, concurrent load and model cost remain untested.
  Results and distinction between event history and meter history are recorded
  in the water-agent design. No runtime bound was changed.
- User selected event-duration model comparison as next work. Evidence v6
  summarizes valid active-model scores over at most seven days with explicit
  coverage and truncation. Focused tests: 35 passed; read-only live sample:
  13 complete and one partial of 14 events, no truncation. No AI was called.
- The five remaining AI water-agent tasks are tracked in the water-agent
  design and `../work/ACTIVE.md`. Suggested next work: extend active-model
  comparison across event duration, then conduct actual inference and human
  review. Branch-topology redesign remains a separate deferred item.
- User requested alert interpretation against each meter's usual behavior.
  Water evidence v5 now uses the exact last event score for the active model,
  with expected range, actual value, age and quality checks. A read-only live
  snapshot found 14 of 14 events with available score context. The context is
  one interval, not evidence of the full event; no real AI was called.
- Offline water interpretation prompt and structured draft validation now
  exist in `local_monitoring_agents/water_interpretation.py`; 28 focused tests
  passed and a current read-only snapshot produced a bounded prompt. No real
  provider was called and schema validation cannot verify the truth of a draft.
- Water evidence contract 4 enumerates expected daily branches using current
  report configuration and marks missing results. Read-only check for
  2026-11-12 found four results within limit. Current rule rows are overwritten
  on edit and no user trigger was present; prior rule values remain unverified.
  Focused water-agent tests: 24 passed.
- Water evidence contract 3 adds eight rolling 24-hour meter windows ending
  at the latest available reading, with age and exact coverage checks. A live
  read-only proof returned complete evidence for 13 event projections. This
  does not establish physical causes or sum branch meters.
- User deferred branch-history topology and aggregation changes to
  VOD-BRANCH-DB-001 and requested that water alert-agent work continue with
  current membership. Unmapped meters stay visible as unresolved.
- The user identified A_V1 as the building A main meter and A_V2/A_V3 as
  downstream meters; current branch totals already avoid double counting by
  including A_V1 alone. A_V1 currently belongs to SCVK_DP. B1_V1 has no branch;
  SCVK_S1 is a separate supply. A design for time-aware physical topology and
  independent inclusion in sums is in the water topology plan. Historical
  effective dates and the full list of downstream meters remain unknown.
- Water evidence contract 2 uses the daily report's branch history source and
  resolves membership at each event's latest score time, sharing anonymous
  branch aliases with daily results. Live read-only verification mapped 11 of
  16 events; five remained explicitly unresolved. Focused tests: 17 passed.
- A standalone bounded read-only evidence projection is now available in
  `local_monitoring_agents/water_evidence.py`. Focused tests passed (15) and
  a live read-only smoke returned 26 events and four daily rows; measurement
  trends, event-to-branch mapping, expected daily branches, and historical
  rule state remain explicit evidence gaps. It is not wired to AI or email.
- The user approved severity assessment, alert correlation, and basic cause
  hypotheses as the first AI layer over water alerts. Two future email forms
  remain: material-change notice and daily summary. DEC-244 and the water
  agent design now specify bounded sanitized evidence, explicit uncertainty,
  and shadow review. No provider execution or agent-email delivery was added.
- Next: define the read-only situation evidence package from actual source
  data and review representative cases before implementing interpretation.

### 2026-11-12 - Water report 07:30 schedule loaded after restart

- After the workstation restart, API live/ready and dashboard health were
  200. The running scheduler reported `scheduler_running=true`, a recent
  heartbeat, last daily-water-report run on 2026-11-12 at the former 06:00
  slot with `success`, and its next run on 2026-11-13 at 07:30:05
  Europe/Prague. The new schedule is active; first execution at the new
  time remains to be observed. No report was manually run or resent.


### 2026-11-12 - Daily water report corrected to requested 07:30

- The user clarified that the requested time was 07:30, not 10:20. The
  central schedule and its tests now use 07:30:05 Europe/Prague. DEC-243
  supersedes the unactivated 10:20 proposal. Focused scheduler tests:
  70 passed. No report was run, no email sent, and no stored evaluation
  changed. Running scheduler reload and first scheduled proof remain.


### 2026-11-12 - Daily water report moved to 10:20 in source

- Historical proposal only; superseded by the user's 07:30 clarification
  before runtime activation. See DEC-243.
- The central scheduler spec now runs the daily water branch report at
  10:20:05 Europe/Prague. The triggering incident was one SČVK interval
  created at 06:46 after the 06:00 evaluation. A read-only 14-day review
  found the latest ordinary next-day interval at 09:49; the new slot follows
  the 10:16 quarter-hour import. Scheduler/schedule tests: 70 passed. The
  running scheduler still needs to reload this source change. No report was
  run, no email sent, and no stored daily result changed.


### 2026-11-12 - Active-model water correction runtime-verified

- After the third workstation restart, API live/ready and dashboard health
  returned 200. The first new quarter-hour cycle completed successfully and
  wrote `active_model_version=2`, 14 inspected events, zero missing delivery
  records, eight informational no-rule findings, zero prediction alerts for
  the current target day, and one retained daily finding. This verifies the
  corrected running scheduler and resolves the false eight-delivery finding.
  The stored 2026-11-11 daily result remains unevaluable despite a later
  complete read-only recomputation; policy for late data is still open.


### 2026-11-12 - Water alert candidates resolved by active-model filter

- The routine quarter-hour cycle retained the daily finding after the
  second restart. Read-only analysis of all eight missing-delivery candidates
  found they belonged to model versions 1, 3, 4, and 5; the runtime-selected
  alerting model was version 2. Scheduler source confirms only version 2
  events enter the email service. The supervisor now filters to that model
  and treats naive event times as Prague wall time. Fresh read-only evaluation
  found zero missing delivery records for the active model; 321 focused tests
  passed. Running services have not yet loaded this latest correction.
- The 2026-11-11 daily result remained `unevaluable` from its 06:00 local
  evaluation. One SČVK interval was created later. Replaying the same pure
  evaluator without that interval reproduces `incomplete_scvk_measurement`;
  with it, current source data evaluates `within_limit`. No database row was
  updated and no report or email was sent. A deliberate daily re-evaluation
  policy is separate follow-up work.


### 2026-11-12 - Water-agent correction verified after second restart

- API live/ready and dashboard health returned 200 after restart. The first
  subsequent quarter-hour job completed and wrote the corrected prediction
  summary: zero active alerts for its target day. The daily source for
  2026-11-11 was checked read-only (three within limit, one unevaluable, no
  missing branch); an agent-owned recheck restored its single daily finding
  previously evicted by the old retention logic. The resulting agent snapshot
  retains both check kinds and reports eight older candidate missing-delivery
  records without claiming failed email delivery. No source data or email was
  changed. The next routine quarter-hour cycle will continue normal checks.


### 2026-11-12 - First water-agent runtime observation

- Workstation restart loaded the first water agent: API and dashboard health
  were 200, the local-agent task returned 0, and both checks wrote state.
  The admin projection showed the fourth agent and the unauthenticated API
  route returned 401. Eight candidate missing-delivery findings require
  historical rule/alert review before treating them as delivery failures.
  A live summary defect was corrected in source: prediction counts now use
  the current target day and bounded quarter-hour findings no longer evict
  the daily result. Focused tests: 319 passed. The corrected source still
  requires service reload and a fresh cycle for runtime proof.
  Read-only follow-up found all eight delivery candidates were active events
  started more than one day before the review; four started more than seven
  days earlier. The corrected prediction projection reported zero active
  alerts for the current target day, versus 17 retained keys shown by the
  pre-fix process. No message-delivery conclusion was drawn.


### 2026-11-11 - Water consumption supervision source prepared

- Added a local water agent that reads alert and daily-limit evidence after
  completed scheduler jobs, keeps bounded agent-owned state, and projects a
  sanitized summary through the admin agent overview. The shared lifecycle
  merge is separate for future meter adapters. No agent email sending or
  legacy-alert change was added. Focused tests: 318 passed; both source-query
  paths passed a read-only preflight without displaying operational data.
  Runtime scheduler/API restart and dashboard observation remain pending.
  See DEC-240 and the monitoring design plan.

### 2026-11-11 - Daily water prediction error prepared

- Source now carries the daily report's date-specific area-meter prediction
  and actual total into daily-limit evaluation rows, computing absolute
  percentage error when actual consumption is positive. Historical backfill
  preserves existing prediction fields. The PostgreSQL schema migration was
  applied after a fresh dual-verified backup and rollback rehearsal. A new
  read-only connection verified the three nullable columns, new check,
  unchanged 1,252 rows, and NULL values in the new fields. No report email
  was sent and no prediction row was populated during migration.
  Migration sequence is in
  `../plans/database/VODOMERY_DAILY_PREDICTION_ERROR_2026-11-11.md`.
  Focused tests: 10 passed. See DEC-239.

### 2026-11-05 - Daily water-limit evaluation table created

- The approved per-branch, per-Europe/Prague-day rule compares complete SČVK
  billing-meter consumption with the branch daily limit. Missing or incomplete
  data remains unevaluable; see DEC-233.
- `monitoring.vodomery_daily_limit_evaluations` was created with one row per
  `(report_date, branch_key)`, numeric values, status/reason fields, and
  consistency checks. A fresh full PGDATABASE backup returned `dual_verified`
  with two copies before apply; a fresh read-only schema check passed after.
  A pure `reporting/daily_limit_evaluation.py` evaluator checks exact UTC
  coverage of each Prague day, including 23/25-hour days, and computes the
  approved statuses and three-decimal m³ excess. Item 4 source now reads SČVK
  intervals and atomically upserts results before sending the daily report.
  An unevaluable day produces a visible PDF note and does not suppress send.
  A read-only 2026-11-04 sample evaluated all four branches (three within
  limit, one exceeded); it did not write evaluation rows or send email.
- The approved one-day test write and historical backfill then populated
  2026-01-01 through 2026-11-04: 1,232 rows for 308 days and four branches
  (98 exceeded, 1,121 within limit, 13 unevaluable). A fresh dual-verified
  PGDATABASE backup preceded the writes. Independent read-only verification
  found zero missing date/branch combinations and zero unevaluable rows
  without a reason. No backfill email was sent. The weekly/monthly PDFs now
  read the recorded results, show a four-branch overview and per-branch date
  details, and distinguish missing rows from evaluated days. An October PDF
  rendered in memory and an HTML screenshot review showed the overview and
  branch details. Focused tests: 23 passed. On 2026-11-05, test PDFs for
  2026-10-26 through 2026-11-01 and 2026-10-01 through 2026-10-31 matched
  stored status counts and were sent as two `[TEST]` emails to one configured
  recipient, without printing the address. The weekly period had one
  exceeded day; October had 13 exceeded and four unevaluable branch-days.
  Later full-year report scope remains separate; see DEC-236/237.
- The user-supplied test PDFs exposed a detached deviation card on an almost
  empty sixth page, overlapping the repeating header. Moving the two
  deviation values into each branch heading kept the values visible and
  reduced both regenerated PDFs to five pages. The formerly broken pages
  were visually checked, seven focused tests passed, and no corrected PDF
  was emailed during the layout fix; see DEC-238.
- Later on 2026-11-05, the corrected weekly and October monthly PDFs were
  regenerated, each verified as five pages, and resent as two marked test
  emails to the one configured recipient. No recipient address was printed.

### 2026-10-21 - Revision map includes HROMOSVODY and fire doors

- Added `evidence."v_HROMOSVODY"` and `evidence."v_POŽÁRNÍ ROLETY"` to
  `revize.v_mapa_terminy_zarizeni` through the maintained SQL assembly file.
  Rollback rehearsal and apply preserved the existing view identity, 26-column
  contract, and all 239 previous rows; the two new source rows bring the total
  to 241. Independent read-only verification confirmed one mapped row per new
  type, valid map IDs, current revisions, SRID 3857 and both source dependencies.
  See `../../scripts/postgres_revize_map_terms_view.sql`.

### 2026-10-21 - HROMOSVODY evidence view

- Created `evidence."v_HROMOSVODY"` from the base table and
  `revize.v_aktualni_revize`, following the other evidence views. It exposes
  `geometry` as `geom` plus the standard current-revision fields. Transactional
  rollback rehearsal and independent read-only verification passed: 13 columns,
  one row, SRID 3857, and both expected dependencies. Source SQL:
  `../../scripts/database/create_v_hromosvody.sql`. See
  `../plans/database/HROMOSVODY_FID_SEQUENCE_2026-10-21.md`.

### 2026-10-21 - HROMOSVODY fid sekvence

- Nová `evidence."HROMOSVODY"` má po preflightu, rollback rehearsal a čerstvé
  dvoukopiové záloze default `nextval` přes
  `evidence.hromosvody_fid_seq`. Nezávislé čtení potvrdilo zachovaný jeden
  řádek, `max(fid)=1` a nepoužitou sekvenci od 2. `budova` je nullable
  neomezený `varchar` bez FK stejně jako u blízkých evidenčních tabulek;
  aktuální hodnota odpovídá `BUDOVY`. Přibylo ORM mapování nové tabulky.
  Viz `../plans/database/HROMOSVODY_FID_SEQUENCE_2026-10-21.md`.

### 2026-10-20 - Fire-door fid sequence installed

- `evidence."POŽÁRNÍ ROLETY".fid` retained its `bigint` physical PK and now
  has a `nextval` default backed by `evidence.pozarni_rolety_fid_seq`.
  Preflight, rollback rehearsal, fresh two-copy PGDATABASE backup, guarded
  apply and independent read-only verification passed. The one existing row
  remains; the unused sequence starts at 2. The `PozarniRolety` ORM default
  and database inventory were aligned; API/dashboard health passed. See
  DEC-231 and `../plans/database/POZARNI_ROLETY_FID_SEQUENCE_2026-10-20.md`.

### 2026-10-20 - Evidence manufacturing serial lengths unified

- The remaining five `evidence` manufacturing-serial columns with 10-, 30-,
  or 50-character limits now use unbounded `varchar`: electric boilers, fire
  extinguishers, gas equipment, pressure vessels and lifting platforms.
  Five separate read-only preflights and rollback rehearsals passed, followed
  by a fresh `dual_verified` PGDATABASE backup and five guarded transactions.
  Four evidence views and the shared revize map were preserved. Independent
  catalog/ORM/view checks show all 11 ordinary evidence serial columns now
  use unbounded `varchar`. The database inventory was refreshed. See DEC-230
  and `../plans/database/EVIDENCE_COLUMN_TYPE_HARMONIZATION_2026-10-20.md`.

### 2026-10-20 - Remaining numeric evidence serials changed to varchar

- `evidence."SEKČNÍ VRATA"`, `evidence."VZT"` and `evidence."VÝTAHY"`
  now store `výrobní_číslo` as unbounded `varchar`. Three separate rollback
  rehearsals, a fresh dual-verified PGDATABASE backup, three guarded applies,
  ORM/view reads and the refreshed database map passed. Original row counts
  were 4, 1 and 2; no data rows were lost. No evidence manufacturing serial
  remains numeric; differing text length limits remain for future review.
  See DEC-229 and the evidence type harmonization plan.

### 2026-10-20 - Rapid-door serial number changed to varchar

- After a successful transactional rollback rehearsal and a fresh dual-verified
  PGDATABASE backup, `evidence."RYCHLOBĚŽNÉ ROLETY"."výrobní_číslo"` changed
  from `bigint` to `varchar`. Its evidence and map views were recreated in
  one guarded transaction; five table rows and both views passed post-checks.
  The rapid-door ORM model now matches; the fire-door model was also corrected
  to its existing database `varchar`. The PostgreSQL/MSSQL map was refreshed.
  Broader evidence type harmonization remains a separate review. See DEC-228
  and `../plans/database/EVIDENCE_COLUMN_TYPE_HARMONIZATION_2026-10-20.md`.

### 2026-10-20 - Database map chosen for future integrity observer

- The operator designated `../inventories/database.md` as the baseline for a
  future PostgreSQL/MSSQL integrity-monitoring agent. The map is a dated
  snapshot; future checks must compare fresh read-only observations against a
  reviewed baseline and keep known exceptions visible. No agent was built or
  activated. See DEC-227 and `../work/BACKLOG.md`.

### 2026-10-20 - Four MSSQL device PKs moved to fid

- The four remaining device tables with PK on `identifikace` are heat,
  electricity, gas and water. A live read-only scan confirmed that each
  `fid` is non-null, distinct and uniquely indexed; the electricity FK
  references an independent `identifikace` UNIQUE key. The guarded PK SQL
  passed its read-only branch for all four. The operator explicitly deferred
  restore proof because no SQL Server administrator access is available.
  Four guarded, separate transactions then moved the clustered PKs to `fid`.
  Independent live catalog/model checks confirmed all four PKs, preserved
  `identifikace` UNIQUE keys and the enabled/trusted electricity FK. Four
  live ORM sample reads and four focused test groups passed (73 tests); the
  MSSQL inventory was refreshed. API live/ready and dashboard health were 200.
  Post-migration backup set 22646 passed independent two-copy/hash/catalog
  verification. Restore proof remains open. See DEC-225/226 and
  `../plans/database/MSSQL_DEVICE_PK_MIGRATION_2026-10-20.md`.

### 2026-10-20 - First two-copy MSSQL native backup completed

- The configured MSSQL database's application objects are all in `dbo`. A
  remote-server `COPY_ONLY`/`CHECKSUM`/compressed disk backup completed as
  `msdb` backup set 22643 (129,630,720 bytes). Independent checks matched
  both `DBBACKUP1` and `DBBACKUP2` copies, hashes, manifests and `msdb`.
- `scripts/database/backup_mssqldatabase.py` and
  `verify_mssqldatabase_backup.py` provide guarded backup and audit. A
  separate Sunday 04:30 SYSTEM task was registered by the operator, but its
  initial process exited 1 after SQL Server completed backup set 22644.
  The SQL-created UNC archive was reconciled to the local target and both
  copies, hashes, manifests, and catalog record were independently verified.
  The operator retried the registered task on 2026-10-20 at 09:47:53; Task
  Scheduler returned result 0 and independent two-copy/catalog verification
  passed for new backup set 22645 (129,633,792 bytes). The weekly SYSTEM
  path is verified. The script records a sanitized failure phase for future
  errors. The existing PostgreSQL
  task was not changed. `RESTORE VERIFYONLY` and an actual restore remain
  untested because the application SQL login lacks restore-verification
  privilege. See DEC-224 and
  `../plans/database/MSSQLDATABASE_BACKUP_PLAN_2026-10-20.md`.

### 2026-10-20 - Physical PK added to electric-boiler evidence

- The operator added a physical PK on `evidence."ELEKTRICKÉ KOTLE"(fid)`.
  Read-only catalog inspection confirmed it; the ORM now declares `fid`
  primary and no longer uses a mapper-only identity. The PostgreSQL section
  of `../inventories/database.md` was aligned with the fresh catalog snapshot
  while preserving its MSSQL section. Nine tables remain without a physical
  PK across PostgreSQL and MSSQL. See DEC-223.

### 2026-10-20 - Complete ORM table coverage outside PostGIS

- Added static SQLAlchemy 2.0 mappings for the remaining 54 PostgreSQL tables
  (49 ordinary and 5 foreign) and 6 MSSQL tables in five focused modules.
  Live read-only verification matched all 60 tables and 718 columns, including
  types, nullability, primary keys, generated columns, defaults, identities,
  and PostgreSQL foreign keys. `LIMIT 0`/`TOP 0` selects compiled and executed.
- The coverage check now finds only `postgis.spatial_ref_sys` without a model,
  as requested. Eight newly mapped tables have no physical PK; their ORM
  identities remain explicitly mapper-only. No database DDL or data write was
  made. See DEC-222.

### 2026-10-20 - Roller-door evidence models aligned after operator DDL

- The operator removed `požární odolnost` from
  `evidence."RYCHLOBĚŽNÉ ROLETY"`; the separate
  `evidence."POŽÁRNÍ ROLETY"` retains that nullable field.
- Added SQLAlchemy 2.0 mappings in
  `../../moduly/evidence/rolety/database/models.py`. Read-only comparison
  matched the live tables' 11 and 12 columns, types, nullability, PKs,
  generated room keys and room FKs. No database write was performed here.
- Regenerated `../inventories/database.md` from the current PostgreSQL
  catalog and reattached its MSSQL section. See DEC-221. The earlier restore
  note below describes the table before the operator dropped the column.

### 2026-10-20 - Selective restore of rapid-roll doors from weekly PG backup

- Restored only `evidence."RYCHLOBĚŽNÉ ROLETY"` from the last dual-verified
  `weekly_20261018_013004_998514.dump` after verifying both backup hashes and
  its exact `TABLE DATA` entry. The live table was empty; two backup rows were
  staged, inserted in one transaction, and verified again after commit.
- The backup predates the nullable live column `požární odolnost`; its restored
  values are NULL. The requested table's OID was 63718 in the archive and
  live database. `evidence."POŽÁRNÍ ROLETY"` is a different OID (168483) and
  was not modified. The exact-row digest matched before and after commit.
- Reusable guarded helper: `../../scripts/database/restore_rychlobezne_rolety.py`.
  PostgreSQL schema, views, and other table rows were not changed.

### 2026-10-20 - MSSQL catalog map and final identity exceptions

- Extended `../inventories/database.md` with a read-only map of the configured
  MSSQL database: 16 tables, 15 views, one scalar function, two procedures,
  314 table/view columns, keys, FKs, indexes, and catalog dependencies.
  Reproducible exporter: `../../scripts/database/export_mssqldatabase_map.py`.
- Read-only identity guard confirmed all 2,339,682 water and 971,520 heat
  measurement `recid` values are non-null and distinct. Both remain
  `int IDENTITY(1,1)` without PK/UNIQUE. Per DEC-220, the two v39 findings
  are visible accepted source-integrity exceptions; no MSSQL or runtime
  mutation was made. Guard: `../../scripts/database/check_mssql_measurement_identity.py`.

### 2026-10-20 - PostgreSQL PGDATABASE catalog map

- Created `../inventories/database.md` from a consistent read-only catalog
  snapshot, with a reproducible exporter at
  `../../scripts/database/export_pgdatabase_map.py`. The map lists all 8
  nonsystem schemas, 115 ordinary tables, 5 foreign tables, 29 views,
  103 sequences, 325 indexes, 1,058 constraints, 303 triggers, and 808
  functions/procedures/aggregates, including extension-owned objects.
- The inventory omits row data, connection/server options and executable SQL
  bodies. The 2026-10-20 SQLAlchemy audit v39 found no PostgreSQL model/catalog
  issues; its two remaining findings are deliberate MSSQL ORM `recid`
  identities without physical PK/UNIQUE. No database or runtime change.

### 2026-10-20 - MSSQL heat measurement model FK aligned

- Removed the model-only FK from `dbo.Mereni_Kalorimetr.identifikace` to
  `dbo.Zarizeni_kalorimetry.identifikace` while retaining both ORM joins.
  Read-only catalog and data inspection found no FK; all 971,506 current
  measurements match a current device and have non-empty identifiers.
  Thirty-one targeted tests passed. Audit v39 reports no absent model FKs;
  its two remaining findings are the deliberate unconstrained MSSQL ORM
  identities for water and heat measurements. No database change; see DEC-219.

### 2026-10-19 - Weekly backup and SQLAlchemy model audit, item 1

- The Sunday 2026-10-18 03:30 PGDATABASE backup completed with identical,
  hash-verified archives in both configured destinations. Full details and
  model/catalog differences are in
  `../plans/database/PGDATABASE_BACKUP_AND_MODEL_AUDIT_2026-10-19.md`.
- With user approval, removed the stale `evidence.vodoměry` ORM class and
  both view-only relationships. The live local reference, its five FKs, and
  map view were untouched. Water-reference tests: 27 passed. Continue the
  remaining model findings one item at a time; see DEC-185.
- With separate user approval, removed the stale `evidence.manometry` ORM
  class. The live manometer models and view were untouched. Manometer and
  water-reference tests: 16 passed; see DEC-186.
- With separate user approval, removed the stale `evidence.plynoměry` ORM
  class. Live gas-meter models and view were untouched. Gas-meter tests:
  25 passed; see DEC-187.
- With separate user approval, removed the stale `evidence.elektroměry` ORM
  class. Live electricity-meter models were untouched; no map-view
  replacement was assumed. Electricity-meter tests: 21 passed; see DEC-188.
- With separate user approval, removed the stale `evidence.kalorimetry` ORM
  class. Live heat-meter models and view were untouched. Heat-meter tests:
  38 passed; see DEC-189. The only remaining absent ORM table from the
  original audit is `monitoring.vodomery_alert_subscriptions`.
- With separate user approval, moved the undeployed alert-subscription
  contract into a candidate plan and removed its active ORM declaration.
  Read-only audit v6 found 73 declarations and 73 existing tables with no
  absent model table. Other schema mismatches remain open; 36 targeted tests
  passed. See DEC-190.
- With separate user approval, aligned `Mereni_manometry_vse.id` ORM type to
  the existing PostgreSQL `BIGINT`/`BIGSERIAL`. No database change; five
  manometer tests passed and audit v7 reduced type mismatches to five. See
  DEC-191.
- With separate user approval, aligned `Mereni_kalorimetry_vse.id` ORM type
  to the existing PostgreSQL `BIGINT`/`BIGSERIAL`. The related anomaly-score
  `measurement_id` was explicitly retained as `Integer` to match its live FK
  column. No DB change; 48 heat-meter tests passed, and audit v9 reduced type
  mismatches to four. See DEC-192.
- With separate user approval, aligned the SCVK water-measurement
  `identifikace` ORM type to the live unconstrained PostgreSQL `VARCHAR`.
  No DB change; 45 water-meter tests passed, and audit v10 reduced type
  mismatches to three. See DEC-193.
- With separate user approval, aligned the MSSQL source water serial ORM
  column to `INTEGER NULL`, retaining the PostgreSQL destination string and
  import conversion. No DB change; 73 water-meter tests passed, and audit
  v12 reduced type mismatches to two and NULL mismatches to seven. See
  DEC-194.
- With separate user approval, aligned the MSSQL source gas serial ORM
  column to nullable `INTEGER`. No DB change; 25 gas-meter tests passed and
  audit v13 reduced type mismatches to one. See DEC-195.
- With separate user approval, aligned the MSSQL source heat-meter serial ORM
  column to nullable `INTEGER`. No DB change; 48 heat-meter tests passed and
  audit v14 found zero type mismatches and six remaining NULL mismatches.
  See DEC-196.
- With separate user approval, aligned the MSSQL source heat-energy ORM
  column to nullable, while retaining the import's non-null filter and the
  PostgreSQL destination constraint. No DB change; 48 heat-meter tests passed
  and audit v15 reduced NULL mismatches to five. See DEC-197.
- With separate user approval, aligned only the MSSQL source water-measurement
  identifier ORM nullability. No replay or DB change; 57 targeted tests passed
  and audit v16 reduced NULL mismatches to four. Source has no null identifiers
  but 33,344 historical blank ones, all before the current import watermark.
  See DEC-198.
- With separate user approval, aligned only the MSSQL source water-measurement
  volume ORM nullability. No replay or DB change; the import still rejects
  null volumes. Fifty-seven targeted tests passed and audit v17 reduced NULL
  mismatches to three. See DEC-199.
- With separate user approval, aligned only the MSSQL source water-measurement
  validity ORM nullability, preserving its existing default. The AREAL import
  does not select that source column. No DB change; 57 targeted tests passed
  and audit v18 reduced NULL mismatches to two. See DEC-200.
- With separate user approval, aligned only the MSSQL source water-measurement
  date ORM nullability. The PG destination and import's missing-date filter
  remain unchanged. No DB change; 57 targeted tests passed and audit v20
  reduced NULL mismatches to one. See DEC-201.
- With separate user approval, aligned the MSSQL source gas-measurement
  identifier ORM nullability. The import still excludes null identifiers and
  the PG destination remains non-null. No DB change; 25 targeted tests passed
  and audit v21 found zero type and NULL mismatches. Other schema findings
  remain open. See DEC-202.
- With user approval to continue the remaining findings, modeled MSSQL
  `Zarizeni_vodomery.fid` as `BIGINT IDENTITY(1,1)` without changing the
  existing `identifikace` ORM primary key or device forms. Catalog inspection
  found 64 unique non-null values; 21 tests and offline insert compilation
  passed. Read-only audit v23 reduced unmodeled columns to five. See DEC-203.
- With separate user approval, modeled MSSQL `Zarizeni_vodomery.vetev` as
  nullable `VARCHAR(100)` without changing device forms or databases.
  Twenty-one targeted tests passed, and read-only audit v24 reduced
  unmodeled columns to four. See DEC-204.
- With separate user approval, modeled MSSQL `Zarizeni_manometry.node_id`
  as nullable `BIGINT` without changing device forms or databases. Fifteen
  targeted tests passed, and read-only audit v25 reduced unmodeled columns
  to three. See DEC-205.
- With separate user approval, modeled MSSQL `Zarizeni_plynomery.fid` as
  `BIGINT IDENTITY(1,1)` while retaining the `identifikace` ORM primary key.
  Offline insert compilation and 27 targeted tests passed; read-only audit
  v26 reduced unmodeled columns to two. No DB change; see DEC-206.
- With separate user approval, modeled MSSQL `Zarizeni_elektromery.fid` as
  `BIGINT IDENTITY(1,1)` while retaining the `identifikace` ORM primary key.
  Offline insert compilation and 18 targeted tests passed; read-only audit
  v27 reduced unmodeled columns to one. No DB change; see DEC-207.
- With separate user approval, modeled MSSQL `Zarizeni_kalorimetry.fid` as
  `BIGINT IDENTITY(1,1)` while retaining the `identifikace` ORM primary key.
  Offline insert compilation and 27 targeted tests passed; read-only audit
  v28 found zero unmodeled columns, type mismatches, and NULL mismatches.
  Nine index/FK/PK findings remain. No DB change; see DEC-208.
- Matched the ORM index name for PostgreSQL
  `monitoring.Mereni_manometry_vse.source_recid` to the existing B-tree index.
  Fourteen targeted tests passed and read-only audit v29 left one index-name,
  four FK, and three PK findings. No DB change; see DEC-209.
- Matched the ORM index name for PostgreSQL
  `monitoring.Mereni_kalorimetry_vse.source_recid` to the existing B-tree index.
  Twenty-seven targeted tests passed and read-only audit v30 left zero
  index-name findings; four FK and three PK findings remain. No DB change;
  see DEC-210.
- Matched the ORM primary-key order of PostgreSQL
  `monitoring.meteo_forecast_hourly` to `(forecast_run_at, datetime_hour)`.
  Twelve targeted tests and offline DDL compilation passed; read-only audit
  v31 left four FK and two PK findings. No DB change; see DEC-211.
- Modeled MSSQL `dbo.Mereni_vodomery.recid` as `INT IDENTITY(1,1)` without a
  table PK while retaining it as the mapper identity. All 2,336,214 current
  rows have distinct non-null `recid`; MSSQL does not enforce that uniqueness.
  Forty targeted tests and a read-only ORM probe passed. Audit v32 flags this
  as `orm_identity_unconstrained`; one PK and four FK findings remain. No DB
  change; see DEC-212.
- Modeled MSSQL `dbo.Mereni_Kalorimetr.recid` as `INT IDENTITY(1,1)` without
  table PK/unique metadata while retaining it as the mapper identity. All
  970,582 current rows have distinct non-null `recid`; MSSQL has no index on
  this table. Twenty-eight targeted tests and a read-only ORM probe passed.
  Audit v33 reports two unconstrained ORM identities and four absent FKs.
  Separate heat-measurement `unique=True` declarations need review. No DB
  change; see DEC-213.
- Removed unsupported ORM uniqueness from MSSQL
  `dbo.Mereni_Kalorimetr.seriove_cislo`: 970,582 non-null values have only
  27 distinct serials and the table has no unique index. Twenty-nine targeted
  tests and read-only audit v34 passed. `spotreba_energie` uniqueness remains
  separate; no DB change. See DEC-214.
- Removed unsupported ORM uniqueness from MSSQL
  `dbo.Mereni_Kalorimetr.spotreba_energie`: 970,596 non-null values have
  183,955 distinct values and the table has no unique index. Thirty targeted
  tests and read-only audit v35 passed; its remaining issues are four absent
  FKs and two unconstrained ORM identities. No DB change; see DEC-215.
- Added and validated PostgreSQL
  `monitoring.vodomery_outlier_email_deliveries_rule_id_fkey` with
  `ON DELETE SET NULL` after a guarded zero-orphan preflight. The table had
  78 delivery rows; no data changed. The named ORM FK and one-time guarded
  script match the live constraint. Two hundred sixty targeted tests passed;
  audit v36 left three absent MSSQL FKs and two unconstrained ORM identities.
  API live/ready and dashboard health returned HTTP 200. See DEC-216.
- Aligned the MSSQL source water-measurement relationship with its actual
  catalog: removed the model-only FK, retained the two ORM joins through
  explicit `foreign()` conditions. A read-only scan found 168,681 orphan
  measurement rows among 2,336,367, including 33,344 empty identifiers; no
  source FK exists. Forty-one targeted tests passed. Audit v37 leaves two
  absent MSSQL FKs (gas and heat) and two unconstrained ORM identities. No
  database change; see DEC-217.
- Aligned the MSSQL gas-measurement model with the source catalog: removed
  its model-only FK and retained both ORM relationships with explicit joins.
  A read-only scan found no FK, but all 300,769 current measurement rows
  match a current device and have non-empty identifiers. Twenty-six targeted
  tests passed; audit v38 leaves one absent MSSQL FK (heat) and two
  unconstrained ORM identities. No database change; see DEC-218.

### 2026-10-14 - Two temporary GIS databases removed

- User approved removal of `gis_recovery_final_20261009` and
  `gis_rehearsal_20261008`. Separate dual-verified custom archives were kept
  for each. Guarded superuser removal succeeded one database at a time.
- Fresh admin/app catalog checks found both and the earlier `PGREPAIRDB`
  absent while `PGDATABASE` stayed available. Water references held 64 rows;
  API live/ready and dashboard were HTTP 200. No `.env` value was changed.
  See `../plans/database/GIS_TEMP_DATABASE_RETIREMENT_2026-10-14.md`.

### 2026-10-14 - PGREPAIRDB temporary database removed

- After the user restored superuser credentials, the guarded superuser `psql`
  removal completed with exit code zero. Both separate archive copies were
  reverified before execution. Independent fresh catalog checks under admin
  and app accounts found `PGREPAIRDB` absent and `PGDATABASE` available.
- The water reference table still held 64 rows; API live/ready and dashboard
  returned HTTP 200. The `.env` was not modified. See
  `../plans/database/PGREPAIRDB_RETIREMENT_2026-10-14.md`.

### 2026-10-14 - PGREPAIRDB removal prepared; superuser execution pending

- The user clarified that `PGREPAIRDB` is the temporary repair database and
  approved its removal. A separate retirement archive was dual-verified in
  both backup destinations: 325,515,104 bytes, 167 table-data entries, matching
  SHA-256 and TOC. The backup is separate from weekly `PGDATABASE` protection.
- The current application account cannot drop this database, and no
  superuser credential remains in `.env`. A guarded `psql` script is prepared
  under `artifacts/mereni/` and was proven to reject the app role without
  mutation. The target database still exists. See
  `../plans/database/PGREPAIRDB_RETIREMENT_2026-10-14.md`.

### 2026-10-14 - qgis schema removed from PGDATABASE

- User explicitly approved the guarded removal. A repeated dependency audit
  confirmed 32 qgis tables and zero FK/view/trigger/active-map or lock
  dependencies. A fresh 346,551,852-byte `before_qgis` archive was independently
  verified in both locations, including all 32 qgis table definitions/data
  entries in its TOC.
- The owner role executed 32 explicit table `RESTRICT` drops and
  `DROP SCHEMA qgis RESTRICT` in one transaction, without CASCADE. Fresh
  connection and post-drop audit confirmed no qgis schema, relations or
  dependencies; the two other databases retained their qgis search paths.
- `evidence."v_VODOMĚRY"` returned 64 rows, `evidence."MÍSTNOSTI"` 114,
  and the five monitoring FKs still target
  `evidence.vodomery_identifikace`. API live/ready and dashboard health were
  HTTP 200; no service or scheduler stop/restart was needed. The old PHP map
  source's embedded DB credentials remain a separate security follow-up.
  See DEC-184 and the qgis retirement audit.

### 2026-10-14 - qgis removal final gate prepared; no schema DDL

- Refreshed audit found 32 qgis tables, no FK/view/trigger/active-map or
  relation-lock dependency, no current qgis-role session, and no qgis in the
  current database's search_path. External clients remain unobservable.
- A new `before_qgis` archive was dual-verified at both destinations;
  independent hash/size checks passed and its TOC contains 32 qgis table
  definitions plus 32 table-data entries. API/dashboard health returned 200.
- A guarded transaction with 32 explicit table `RESTRICT` drops followed by
  `DROP SCHEMA qgis RESTRICT` is prepared in an ignored artifact but was not
  executed. The old PHP map source is not served by this workstation's Caddy
  config; remote deployments are unknown. It also contains embedded DB
  credentials requiring separate handling. Get explicit destructive approval
  and external-client retirement confirmation before DDL; repeat backup if
  execution moves to a later maintenance window.

### 2026-10-14 - qgis removed from PGDATABASE search_path

- Operator executed the reviewed, database-identity-guarded SQL as
  PostgreSQL superuser and reported `expected_catalog_setting_present=true`.
  Independent fresh application-role connection confirmed the all-role
  default and effective search_path exclude qgis; unqualified qgis table
  resolutions fell from seven to zero. Two other databases retained their
  original qgis-containing settings.
- API live/ready and dashboard health each returned HTTP 200. No service
  restart or qgis schema DDL was performed. Existing pooled sessions may
  retain their old path until reconnect. Before separate qgis schema removal,
  repeat the planned fresh backup and final dependency/runtime audit. See
  DEC-183 and the qgis retirement audit.

### 2026-10-14 - qgis `search_path` change prepared before owner apply

- The current `PGDATABASE` has an all-role database `search_path` containing
  qgis. Two other databases have the same setting, so the planned change is
  guarded by exact database identity and prior value. The application role
  is neither database owner, member of the owner role, nor superuser.
- A read-only isolated `SET LOCAL` simulation removed qgis from effective
  schemas and reduced unqualified qgis table resolutions from seven to zero.
  Guarded apply and rollback SQL were generated under `artifacts/mereni/`.
  Both SQL paths and fresh connections passed a disposable-database rehearsal;
  that database was removed.
  The persistent database setting was not changed. The apply SQL needs a
  connection to `PGDATABASE` as its owner or superuser; afterwards verify a
  fresh connection and application behavior. See the dated qgis audit addendum.

### 2026-10-14 - qgis rental table replaced; weekly database backup active

- User confirmed that `qgis."PRONÁJEM"` is superseded by current rental logic
  and that the other six qgis tables without same-named evidence counterparts
  are safely replaced. The 113 rental rows map uniquely to current rooms by
  building/floor/room, while historical area differs for all 113; the user
  accepts this as legacy data. See DEC-181 and the dated addendum in
  `../plans/database/QGIS_RETIREMENT_AUDIT_2026-10-12.md`.
- A fresh verified full `PGDATABASE` backup is required before qgis removal.
  User selected a custom-format logical archive for the database contents and
  weekly online operation, deferring cluster-wide backup. DEC-182 and
  `../plans/database/PGDATABASE_BACKUP_PLAN_2026-10-14.md` record the design.
  The user specified `DBBACKUP1` and `DBBACKUP2` as destinations. After the
  user corrected the second path, both private destination children passed
  preparation and source preflight. A manual custom-format backup produced
  a 346,132,559-byte archive with two verified copies; a separate read-only
  check confirmed identical manifests and matching size/SHA-256 on both.
  The weekly SYSTEM task was registered by an elevated operator, but its
  first run exited 1 after producing only a new verified primary archive;
  the original dual-verified pair remains intact. The backup script now
  checks second-target write access before dumping and records a sanitized
  unattended result. The elevated diagnostic retry failed fast with
  `secondary_unavailable`; the protected UNC child lacked the workstation's
  domain computer account. That account now has Modify access only on the
  private `pgdatabase` child, verified by ACL inspection. A further elevated
  SYSTEM task run completed at 09:19 local time with Task Scheduler result 0,
  `dual_verified` / `ok`, and a 346,196,964-byte archive in both locations;
  a separate read-only check matched manifests, sizes and SHA-256. The Sunday
  03:30 local weekly task is active. Selective restore of
  `evidence.vodomery_identifikace` from the current archive into an isolated
  database succeeded for 64 rows; stable columns matched, while live
  `last_seen_at` had advanced after the snapshot. The test database was
  removed and its absence verified. A separate 346,228,329-byte
  `before_qgis` archive was dual-verified. The refreshed qgis dependency
  audit found zero FK, view, trigger and active map dependencies, but the
  current database's `search_path` still includes qgis. A fresh backup is
  required again if schema removal occurs in a later maintenance window.
  No qgis DDL or scheduler stop was performed.

### 2026-10-13 - Python environment security audit closed

- Security-toolchain msgpack moved to 1.2.1 and urllib3 to 2.8.0, one package
  at a time, with the security lock updated. The PyCharm venv's mixed Pandas
  3.0.3 installation was repaired from an exact wheel; all original folders
  remain in an artifact backup. Seven other vulnerable PyCharm-venv packages
  were aligned individually with production versions. Final audits of both
  lockfiles and all three local environments report zero known findings;
  pip checks and 249 focused tests pass. See
  `../plans/security/SECURITY_AUDIT_CLOSURE_20261013.md`.

### 2026-10-13 - pip 26.2.1 deployed; production audit clean

- Production pip, verifier, and bootstrap pin moved from 26.1.2 to 26.2.1
  with a verified offline apply and no service restart. Both the production
  lock audit and installed-environment audit report zero known findings;
  API/dashboard health, production environment verification, and pip check
  passed. Security and PyCharm venv pip versions also moved to 26.2.1, and
  the security toolchain lock/bootstrap pin was updated. The PyCharm venv
  retains its pre-existing missing-pandas/invalid-`~andas` pip-check issue.
  A separate security-toolchain lock audit found five records in msgpack and
  urllib3; pip itself has no finding there. Those packages remain unchanged.
  See `../plans/security/PIP_UPDATE_20261013.md`.

### 2026-10-13 - Soup Sieve 2.9.1 deployed; production lock audit clean

- User ran the reviewed elevated apply helper at 14:06 Europe/Prague. Its
  report is `verified`: scheduler, API, and dashboard restarted, Caddy was
  retained, and no rollback was attempted. Active production lock matches
  candidate; installed Soup Sieve is 2.9.1.
- Production environment verification, `pip check`, installed-version
  Beautiful Soup smoke, bounded selector probe, and API/dashboard health
  passed. First post-deployment quarter-hour scheduler job succeeded at
  14:16:22 Europe/Prague with zero 24-hour failures. Live production lock
  audit has zero known findings. Installed-environment audit retains two
  records for pip 26.1.2 with the same `PYSEC-2026-3721` identifier; pip
  remediation is separate. See `../plans/security/SOUPSIEVE_UPDATE_20261013.md`.

### 2026-10-13 - Soup Sieve 2.9.1 candidate ready, production unchanged

- Sixth one-package security candidate updates only locked Soup Sieve 2.8.4
  to 2.9.1; direct manifest unchanged. Isolated package, exact old/new wheels,
  rollback copies, and candidate lock audit are prepared. Candidate lock audit
  has zero known findings; the separate installed-environment pip finding
  remains outside this package change.
- Old and candidate versions pass read-only Beautiful Soup selector smoke; 69
  web-search and SmartFuelPass tests pass with candidate overlay. Production
  remains on 2.8.4. Reviewed elevated dry-run/apply helper with three-service
  restart and rollback returned `ready` at 14:02:53 Europe/Prague without a
  stop or install. Independent health, manifest, and wheel-hash checks passed.
  Apply is pending. See `../plans/security/SOUPSIEVE_UPDATE_20261013.md`.

### 2026-10-13 - AnyIO 4.14.2 deployed

- User ran the reviewed elevated apply helper at 13:40 Europe/Prague. The
  report is `verified`: scheduler, API, and dashboard restarted, Caddy was
  retained, and no rollback was attempted. Active production lock matches
  candidate; installed AnyIO is 4.14.2.
- Production environment verification, `pip check`, installed-version
  AnyIO/FastAPI async/sync smoke, and API/dashboard health passed. Live lock
  audit has zero AnyIO findings and two remaining soupsieve findings; the
  installed-environment audit adds two pip findings. First post-deployment
  quarter-hour scheduler job completed successfully at 13:46:22
  Europe/Prague, with zero 24-hour failures. See
  `../plans/security/ANYIO_UPDATE_20261013.md`.

### 2026-10-13 - AnyIO 4.14.2 candidate ready, production unchanged

- Fifth one-package security candidate updates only locked AnyIO 4.13.0 to
  4.14.2; direct manifest unchanged. Isolated package, exact old/new wheels,
  rollback copies, and candidate lock audit are prepared. Candidate audit has
  zero AnyIO findings, leaving two in soupsieve.
- Old and candidate versions pass isolated AnyIO/FastAPI async/sync and thread
  smoke; 259 API authorization and system-health tests pass with candidate
  overlay. Production remains on 4.13.0. Reviewed elevated dry-run/apply
  helper with three-service restart and rollback returned `ready` at 13:38:59
  Europe/Prague without a stop or install. Independent health, manifest and
  wheel-hash checks passed. Apply is pending. See
  `../plans/security/ANYIO_UPDATE_20261013.md`.

### 2026-10-13 - urllib3 2.8.0 deployed

- User ran the reviewed elevated apply helper at 13:25 Europe/Prague. Its
  report is `verified`: scheduler, API, and dashboard restarted; Caddy was
  retained; no rollback was attempted. Active production lock matches the
  prepared candidate and installed urllib3 is 2.8.0.
- Production environment verification, `pip check`, installed-version HTTP
  smoke, and API/dashboard health passed. Live audit reports zero urllib3
  findings; four findings remain in anyio and soupsieve, with two additional
  pip findings in the installed environment. First post-deployment
  quarter-hour scheduler job completed successfully at 13:31:24
  Europe/Prague, with zero 24-hour failures. See
  `../plans/security/URLLIB3_UPDATE_20261013.md`.

### 2026-10-13 - urllib3 2.8.0 candidate ready, production unchanged

- Fourth one-package security candidate updates only locked urllib3 2.7.0 to
  2.8.0; direct manifest unchanged. Isolated package, both exact wheels,
  rollback copies and audit prepared. Candidate lock has zero urllib3 findings,
  leaving four in two other packages. Old and candidate versions pass a
  read-only loopback HTTP smoke through urllib3, requests, and the dashboard
  API client; 21 targeted tests pass with candidate overlay.
- Production remains urllib3 2.7.0. A reviewed elevated dry-run/apply helper
  covering scheduler, dashboard, and API is prepared. User's first elevated
  dry run failed before any stop because PowerShell stripped quotes from a
  `python -c` version check. The check was corrected and locally proved for
  2.7.0 and 2.8.0. Second elevated dry run passed that check but rejected an
  unknown scheduler-tree child before any stop. Third dry run identified a
  Python child PID 4348 of PID 4288. The venv's `pyvenv.cfg` establishes the
  Windows launcher/base-interpreter pair; the guard now checks exact paths,
  commands, expected pair counts, and the retained Caddy log-wrapper pair.
  Fourth elevated dry run returned `ready` at 13:23:58 Europe/Prague with
  the expected 2/4/4 process trees and retained Caddy PID 5676. Production
  remains 2.7.0; deployment remains pending. See
  `../plans/security/URLLIB3_UPDATE_20261013.md`.

### 2026-10-13 - GitPython 3.1.62 deployed

- User ran the reviewed elevated helper. Deployment report is `verified`:
  dashboard restarted at PID 22020, API/Caddy retained, no rollback.
- Production lock matches the prepared candidate exactly. Installed environment
  matches the lock, `pip check` passes, and Streamlit `GitRepo` read-only smoke
  passes with installed GitPython 3.1.62. API/dashboard health return HTTP 200;
  scheduler remains running with a fresh heartbeat.
- Live lock audit has zero GitPython findings and seven findings in `anyio`,
  `urllib3`, and `soupsieve`; installed environment has two additional `pip`
  findings. First post-deployment scheduled quarter-hour cycle completed
  successfully at 09:16:29 Europe/Prague with zero 24-hour failures; see
  `../plans/security/GITPYTHON_UPDATE_20261013.md`.

### 2026-10-13 - GitPython 3.1.62 candidate ready, production unchanged

- Third single-package candidate changes only locked GitPython 3.1.50 to
  3.1.62; direct manifest unchanged. Isolated install, exact rollback wheels
  and package/manifests prepared. Streamlit GitRepo read-only smoke passes with
  old and candidate versions. Candidate lock audit has zero GitPython findings
  and seven findings across three other packages.
- Production remains GitPython 3.1.50. Reviewed offline dashboard-only helper
  has a fresh preflight, version/lock verification and rollback; see
  `../plans/security/GITPYTHON_UPDATE_20261013.md`.

### 2026-10-13 - Pillow 12.3.0 deployed

- User ran the reviewed elevated helper in Administrator PowerShell after UAC
  canceled assistant-launched attempts. Deployment report is `verified`:
  dashboard restarted at PID 22496, API/Caddy retained, scheduler running,
  no rollback. Both production manifests and installed Pillow are 12.3.0.
- Independent lock verification and PDF preview/ReportLab/Streamlit smoke pass.
  First post-deployment 09:01 quarter-hour job completed successfully.
  Live audit shows zero Pillow findings, 39 findings in four other locked
  packages, and two additional pip findings in the installed environment.
  Continue one package at a time; see the Pillow security plan.

### 2026-10-13 - Pillow 12.3.0 candidate ready, production unchanged

- Next one-package security candidate updates only Pillow 12.2.0 to 12.3.0.
  Isolated Windows/Python 3.14 wheel, exact rollback copies and candidate
  manifests prepared. Candidate audit has zero Pillow findings (39 remaining
  in four other locked packages); PDF-to-PNG-to-Streamlit and ReportLab smoke
  passed with old and candidate versions.
- Elevated dry-run passed including native-module check across four other
  production Python processes. Apply UAC was canceled before helper execution;
  installed Pillow and active manifests remain 12.2.0, services healthy.
  See `../plans/security/PILLOW_UPDATE_20261013.md`.

### 2026-10-13 - pypdf 6.19.0 deployed

- Approved short dashboard stop and offline production update completed with
  `scripts/security/deploy_pypdf_6_19_0.ps1`; deployment report status
  `verified`, dashboard restarted, API/Caddy PID retained, scheduler running.
- Both production manifests and installed package now pin pypdf 6.19.0.
  Production lock verification, `pip check`, and synthetic PDF invoice smoke
  passed. Live lock audit has zero pypdf findings; 64 findings remain in five
  other locked packages, plus two pip findings in the installed environment.
  Follow-up remains one package at a time; see security plan.

### 2026-10-13 - pypdf security candidate prepared, production unchanged

- Daily dependency audit: production pypdf 6.13.0 had 27 records / 20 unique
  primary IDs. A 6.19.0 candidate was isolated under
  `artifacts/security/pypdf_6_19_0_candidate/`; direct and lock candidate pins
  differ from active files only for pypdf. Candidate audit reports zero pypdf
  findings, with 64 records still present in five other locked packages.
- Added synthetic byte-to-invoice PDF regression test. Six focused billing
  tests pass with candidate and development baseline. Exact old/new wheels and
  copied old production package/manifests provide a rollback baseline.
- No live lock, production venv, service, scheduler, task, or .env changed.
  Next step is a separately controlled production maintenance operation;
  see `../plans/security/PYPDF_UPDATE_20261013.md`.

### 2026-10-12 - Reference enabled; first scheduled import verified

- Accepted 64-key read-only activation preflight; reference flag switched true
  at 19:03:13 Prague with protected external .env backup. Earlier null backup
  File.Replace attempts changed nothing; helper corrected and tested. No secrets printed.
- API four-process Windows venv tree identified. First restart succeeded but
  Ctrl+C on parent waiting shell ended the new API. Restored API in persistent
  exec session 57787, now /health/live=ok and listener PID 13792. Do not send
  Ctrl+C to that session; check longevity. Dashboard/Caddy listeners retained.
- Scheduler-only start verified 19:11:22 Prague, PID 19308 and fresh heartbeat;
  proof artifacts/mereni/gis_scheduler_start_20261012_171122_965.json.
  Old scheduler stop evidence invalid. Next quarter job 19:16.
- First scheduled cycle at 19:16 Prague completed successfully: water import
  19:16:24, quarter-hour job 19:16:38. Independent read-only proof
  `artifacts/mereni/vodomery_reference_first_live_cycle_verified_20261012.json`
  passed all seven checks: reference sync revision 2, 64 accepted keys,
  five live FK contracts, 2,612,100 measurement rows (not lower than baseline),
  both jobs successful after start. At 19:16 API live=ok; scheduler running;
  API/dashboard/Caddy listeners 13792/6140/12180 retained. The qgis schema
  remains in place and its retirement is separate work.

### 2026-10-12 - Scheduler-only start authorized; Windows cancelled elevation

- User requested controlled scheduler start twice after FK migration. Existing
  scheduler-only helper was invoked; Windows cancelled UAC before helper start.
  No new start artifact, no new heartbeat; retained latest start proof is historical.
  Native session 87715 completed with failure before process action; no retry pending.
- Reference activation inspected safely and remains false. User was informed
  start uses current configuration; this instruction does not activate new sync.
  Approval to start persists. Await OS-dialog visibility clarification before retry;
  do not bypass elevated complete process-identity checks or claim stale metrics healthy.
- After successful start prove one process tree, fresh heartbeat and unchanged
  API/dashboard/Caddy listeners. Old stop evidence becomes invalid after start.
  Source activation/API deployment and actual reference-aware import remain pending.

### 2026-10-12 - Water reference FK migration complete; final readonly proof passed

- Last approved old FK removal (alert-rules) committed 16:41:21 Europe/Prague.
  Final readonly postflight 16:43:53 passed: new FKs 5/5 valid, old 0/5,
  no FK anywhere targets qgis water registry, no orphans in five consumers.
- Counts/types/nullability/collation unchanged; reference 64 keys/revision 1,
  owner, columns and grants/PUBLIC revoke verified. qgis registry 59 rows retained.
  Evidence views and 29 configured map sources readable (LIMIT 0 checks);
  water view reads 64 rows. No new geometry/browser validation claimed.
- Evidence: artifacts/mereni/vodomery_reference_drop_old_fk_alert_rules_approved_20261012.json
  and vodomery_reference_final_postflight_20261012.json. Earlier expanded final
  proof failed solely on mistaken evidence-view count threshold; corrected
  readonly helper/proofs preserve earlier artifact, no production repeat.
- Activation remains false; scheduler/API/dashboard/Caddy not started/restarted.
  Next prepare concrete env activation and separate process restart/start steps
  for approvals, then prove actual import/checkpoints. No schema qgis deletion.

### 2026-10-12 - Fourth approved old water FK removal verified

- Approved expected-zero old FK removal committed 16:39:37 Europe/Prague.
  Readonly postflight 16:39:47 passed; only old alert-rules FK remains,
  all five new FKs valid, exact target/actions maintained.
- All consumer counts unchanged, expected-zero 5; qgis registry retained with
  59 rows. Reference 64 keys/revision 1/one sync row. Activation false, no restart.
  Pinned runner/candidate hashes unchanged.
- Evidence under artifacts/mereni: vodomery_reference_drop_old_fk_expected_zero_approved_20261012.json
  and vodomery_reference_fourth_drop_readonly_verified_20261012.json.
- Next separate approval: DROP vodomery_alert_rules_identifikace_fkey on
  monitoring.vodomery_alert_rules, retain validated new FK. ACCESS EXCLUSIVE
  can block reads/writes/API; lock 2s, statement 20s, precommit process check.
  Final comprehensive readonly postflight follows; activation/restart still separate.

### 2026-10-12 - Third approved old water FK removal verified

- Approved events old FK removal committed 16:37:17 Europe/Prague after OS UAC.
  Readonly postflight 16:37:26 passed; old measurement/profiles/events FKs absent,
  remaining two originals intact, all five new FKs valid.
- All consumer counts unchanged, events 200596; qgis registry retained with
  59 rows. Reference 64 keys/revision 1/one sync row. Activation false, no restart.
  Pinned runner/candidate hashes unchanged.
- Evidence under artifacts/mereni: vodomery_reference_drop_old_fk_events_approved_20261012.json
  and vodomery_reference_third_drop_readonly_verified_20261012.json.
- Next separate approval: DROP vodomery_expected_zero_identifikace_fkey on
  monitoring.vodomery_expected_zero, retain validated new FK. ACCESS EXCLUSIVE
  can block reads/writes/API; lock 2s, statement 20s, precommit process check.

### 2026-10-12 - Second approved old water FK removal verified

- Waiting elevated invocation completed after OS UAC confirmation, without
  duplicate execution: profiles old FK removed, committed 16:34:11 Europe/Prague.
  Readonly postflight 16:35:02 passed; old measurement/profiles FKs absent,
  remaining three originals intact, all five new FKs valid.
- All consumer counts unchanged, profiles 189000; qgis registry retained with
  59 rows. Reference 64 keys/revision 1/one sync row. Activation false, no restart.
  Pinned runner/candidate hashes unchanged. Session 82850 completed successfully;
  earlier UAC-pending entry below is historical.
- Evidence under artifacts/mereni: vodomery_reference_drop_old_fk_profiles_approved_20261012.json
  and vodomery_reference_second_drop_readonly_verified_20261012.json.
- Next separate approval: DROP vodomery_anomaly_events_identifikace_fkey on
  monitoring.vodomery_anomaly_events, retain validated new FK. ACCESS EXCLUSIVE
  can block reads/writes/API; lock 2s, statement 20s, precommit process check.

### 2026-10-12 - Second old FK removal approved; waiting for Windows UAC

- User approved DROP vodomery_anomaly_profiles_identifikace_fkey on
  monitoring.vodomery_anomaly_profiles. Elevated launcher started; Windows UAC
  remains pending, consent process present, no phase journal/result yet.
- Native exec session 82850 is still awaiting completion. Resume/poll this
  invocation before any retry; do not launch a duplicate. Output expected under
  artifacts/mereni/vodomery_reference_drop_old_fk_profiles_approved_20261012.json.
- Last verified DB state: all five new FKs valid, four old FKs remain,
  all counts unchanged, activation false, no restart. Authorization persists;
  unreadable process identities must not be bypassed. Independent postflight
  after commit must expect removed old tables measurement + profiles.

### 2026-10-12 - First approved old water FK removal verified

- Approved DROP of Mereni_vodomery_vse_identifikace_fkey on measurement table
  committed 15:44:57 Europe/Prague. Readonly postflight 15:45:49 passed;
  old measurement FK absent, other four originals intact, all five new FKs valid.
- All consumer counts unchanged, measurements 2610286; qgis water registry
  retained with 59 rows. Reference 64 keys/revision 1/one sync row.
  Activation false, no restart; pinned runner/candidate hashes unchanged.
- Evidence under artifacts/mereni: vodomery_reference_drop_old_fk_mereni_approved_20261012.json
  and vodomery_reference_first_drop_readonly_verified_20261012.json.
- Next separate approval: DROP vodomery_anomaly_profiles_identifikace_fkey
  on monitoring.vodomery_anomaly_profiles. Validated new RESTRICT/RESTRICT FK
  remains. ACCESS EXCLUSIVE can block reads/writes/API; lock 2s, statement 20s,
  precommit scheduler check extends transaction. Verifier supports --removed-old-table.

### 2026-10-12 - All five water reference FK validations complete

- Approved VALIDATE on monitoring.vodomery_alert_rules committed 15:42:42
  Europe/Prague after OS UAC confirmation. Readonly postflight 15:42:58 passed;
  all five new FKs convalidated=true, exact target/actions maintained.
- New FKs 5/5, validated 5/5, old FKs 5/5. All consumer counts unchanged,
  alert-rules 7; reference 64 keys/revision 1/one sync row. Activation false,
  no restart. Pinned runner/candidate hashes unchanged.
- Evidence under artifacts/mereni: vodomery_reference_validate_fk_alert_rules_approved_20261012.json
  and vodomery_reference_fifth_validation_readonly_verified_20261012.json.
- Next separate approval: DROP only Mereni_vodomery_vse_identifikace_fkey on
  monitoring.Mereni_vodomery_vse. Validated reference FK remains RESTRICT/RESTRICT;
  qgis table/data preserved. ACCESS EXCLUSIVE can briefly block reads/writes/API;
  lock timeout 2s, statement timeout 20s; precommit process check extends lock time.

### 2026-10-12 - Fourth approved water reference FK validation verified

- Approved VALIDATE on monitoring.vodomery_expected_zero committed 15:38:18
  Europe/Prague after OS UAC confirmation. Readonly postflight 15:38:31 passed;
  four new FKs convalidated=true, only alert-rules still NOT VALID.
- New FKs 5/5, validated 4/5, old FKs 5/5. All consumer counts unchanged,
  expected-zero 5; reference 64 keys/revision 1/one sync row. Activation false,
  no restart. Pinned runner/candidate hashes unchanged.
- Evidence under artifacts/mereni: vodomery_reference_validate_fk_expected_zero_approved_20261012.json
  and vodomery_reference_fourth_validation_readonly_verified_20261012.json.
- Next separate approval: VALIDATE fk_vodomery_alert_rules_ident_reference on
  monitoring.vodomery_alert_rules (7 rows), retaining old FK. Ordinary DML
  compatible with validation locks; lock timeout 2s, statement timeout 20s.

### 2026-10-12 - Third approved water reference FK validation verified

- Approved VALIDATE on monitoring.vodomery_anomaly_events committed 15:34:18
  Europe/Prague. Readonly postflight 15:34:30 passed; measurements, profiles and
  events convalidated=true, exact target/actions maintained.
- New FKs 5/5, validated 3/5, old FKs 5/5. All consumer counts unchanged,
  events 200596; reference 64 keys/revision 1/one sync row. Activation false,
  no restart. Pinned runner/candidate hashes unchanged.
- Evidence under artifacts/mereni: vodomery_reference_validate_fk_events_approved_20261012.json
  and vodomery_reference_third_validation_readonly_verified_20261012.json.
- Next separate approval: VALIDATE fk_vodomery_expected_zero_ident_reference on
  monitoring.vodomery_expected_zero (5 rows), retaining old FK. Ordinary DML
  compatible with validation locks; lock timeout 2s, statement timeout 20s.

### 2026-10-12 - Second approved water reference FK validation verified

- Approved VALIDATE on monitoring.vodomery_anomaly_profiles committed 15:32:22
  Europe/Prague. Readonly postflight 15:32:34 passed; measurements and profiles
  convalidated=true, exact target/actions maintained.
- New FKs 5/5, validated 2/5, old FKs 5/5. All consumer counts unchanged,
  profiles 189000; reference 64 keys/revision 1/one sync row. Activation false,
  no restart. Pinned runner/candidate hashes unchanged.
- Evidence under artifacts/mereni: vodomery_reference_validate_fk_profiles_approved_20261012.json
  and vodomery_reference_second_validation_readonly_verified_20261012.json.
- Next separate approval: VALIDATE fk_vodomery_events_ident_reference on
  monitoring.vodomery_anomaly_events (200596 rows), retaining old FK. Ordinary
  DML compatible with validation locks; lock timeout 2s, statement timeout 20s.

### 2026-10-12 - First approved water reference FK validation verified

- Approved VALIDATE on monitoring.Mereni_vodomery_vse committed 15:29:12
  Europe/Prague. Readonly postflight 15:29:37 passed, convalidated=true for
  fk_vodomery_mereni_ident_reference, exact target/actions maintained.
- New FKs 5/5, validated 1/5, old FKs 5/5. All consumer counts unchanged,
  measurements 2610286; reference 64 keys/revision 1/one sync row.
  Activation false, no restart. Pinned runner/candidate hashes unchanged.
- Evidence under artifacts/mereni: vodomery_reference_validate_fk_mereni_approved_20261012.json
  and vodomery_reference_first_validation_readonly_verified_20261012.json.
- Next separate approval: VALIDATE fk_vodomery_profiles_ident_reference on
  monitoring.vodomery_anomaly_profiles (189000 rows), retain old FK. SHARE
  UPDATE EXCLUSIVE consumer/ROW SHARE reference, ordinary DML compatible;
  lock 2s, statement 20s. Verifier now accepts explicit --validated-table set.

### 2026-10-12 - Fifth approved water reference FK verified; ADD phase complete

- Approved ADD on monitoring.vodomery_alert_rules committed at 15:27:11
  Europe/Prague; fk_vodomery_alert_rules_ident_reference targets evidence reference,
  RESTRICT/RESTRICT, NOT DEFERRABLE, NOT VALID. Readonly postflight 15:27:24 passed.
- New FKs 5/5, validated 0/5, old FKs 5/5. All consumer counts unchanged,
  alert-rules 7; reference 64 keys/revision 1/one sync row. Activation false,
  no scheduler restart. Runner/candidate hashes unchanged.
- Evidence under artifacts/mereni: vodomery_reference_add_fk_alert_rules_approved_20261012.json
  and vodomery_reference_fifth_fk_readonly_verified_20261012.json.
- Next separate approval: VALIDATE fk_vodomery_mereni_ident_reference on
  monitoring.Mereni_vodomery_vse (2610286 rows), retaining old FK. SHARE UPDATE
  EXCLUSIVE on consumer, ROW SHARE on reference, ordinary DML compatible;
  lock timeout 2s, statement timeout 20s. Timeout rolls back this phase only.

### 2026-10-12 - Fourth approved water reference FK committed and verified

- Approved ADD on monitoring.vodomery_expected_zero committed at 15:25:05
  Europe/Prague; fk_vodomery_expected_zero_ident_reference targets evidence reference,
  RESTRICT/RESTRICT, NOT DEFERRABLE, NOT VALID. Readonly postflight 15:25:16 passed.
- New FKs 4/5, validated 0/5, old FKs 5/5. All consumer counts unchanged,
  expected-zero 5; reference 64 keys/revision 1/one sync row. Activation false,
  no scheduler restart. Runner/candidate hashes unchanged.
- Evidence under artifacts/mereni: vodomery_reference_add_fk_expected_zero_approved_20261012.json
  and vodomery_reference_fourth_fk_readonly_verified_20261012.json.
- Next separate approval: ADD NOT VALID fk_vodomery_alert_rules_ident_reference
  on monitoring.vodomery_alert_rules, retaining old FK and nullable identifikace.
  SHARE ROW EXCLUSIVE on consumer/reference; lock timeout 2s, statement timeout
  20s. All five ADD batches precede VALIDATE batches.

### 2026-10-12 - Third approved water reference FK committed and verified

- Approved ADD on monitoring.vodomery_anomaly_events committed at 15:22:50
  Europe/Prague; fk_vodomery_events_ident_reference targets evidence reference,
  RESTRICT/RESTRICT, NOT DEFERRABLE, NOT VALID. Readonly postflight 15:23:05 passed.
- New FKs 3/5, validated 0/5, old FKs 5/5. All consumer counts unchanged,
  events 200596; reference 64 keys/revision 1/one sync row. Activation false,
  no scheduler restart. Runner/candidate hashes unchanged.
- Evidence under artifacts/mereni: vodomery_reference_add_fk_events_approved_20261012.json
  and vodomery_reference_third_fk_readonly_verified_20261012.json.
- Next separate approval: ADD NOT VALID fk_vodomery_expected_zero_ident_reference
  on monitoring.vodomery_expected_zero, retaining old FK. SHARE ROW EXCLUSIVE
  on consumer/reference; lock timeout 2s, statement timeout 20s. All five ADD
  batches precede VALIDATE batches.

### 2026-10-12 - Second approved water reference FK committed and verified

- Approved ADD on monitoring.vodomery_anomaly_profiles committed at 15:18:51
  Europe/Prague; fk_vodomery_profiles_ident_reference targets evidence reference,
  RESTRICT/RESTRICT, NOT DEFERRABLE, NOT VALID. Readonly postflight 15:19:19 passed.
- New FKs 2/5, validated 0/5, old FKs 5/5. All consumer counts unchanged,
  profiles 189000; reference 64 keys/revision 1/one sync row. Activation false,
  no scheduler restart. Runner/candidate hashes unchanged.
- Evidence under artifacts/mereni: vodomery_reference_add_fk_profiles_approved_20261012.json
  and vodomery_reference_second_fk_readonly_verified_20261012.json.
- Next separate approval: ADD NOT VALID fk_vodomery_events_ident_reference
  on monitoring.vodomery_anomaly_events, retaining old FK. SHARE ROW EXCLUSIVE
  on consumer/reference; lock timeout 2s, statement timeout 20s. All five ADD
  batches precede VALIDATE batches. Verifier accepts explicit --added-table set.

### 2026-10-12 - First approved water reference FK committed and verified

- Explicitly approved ADD on monitoring.Mereni_vodomery_vse committed at
  15:08:37 Europe/Prague: fk_vodomery_mereni_ident_reference, evidence reference,
  RESTRICT/RESTRICT, NOT DEFERRABLE, NOT VALID. Readonly postflight 15:12:23 passed.
- All five old FKs intact; consumer counts unchanged (measurements 2610286).
  Reference 64 keys/revision 1/one state row. New FKs 1/5, validated 0/5.
  Activation false, scheduler not restarted. No qgis removal.
- Evidence under artifacts/mereni: vodomery_reference_add_fk_mereni_approved_20261012.json
  and vodomery_reference_first_fk_readonly_verified_20261012.json.
- Next separate approval: ADD NOT VALID fk_vodomery_profiles_ident_reference
  on monitoring.vodomery_anomaly_profiles, same reference/actions, retaining old FK.
  Automatic SHARE ROW EXCLUSIVE on consumer/reference; lock 2s, statement 20s.
  Prepared gated elevated launcher: scripts/database/invoke_water_reference_phase.ps1.
  Validate only after all five ADD operations; pinned runner/candidate unchanged.

### 2026-10-12 - Approved water-meter create-fill committed and independently verified

- User confirmed continuing under existing create-fill approval; new OS UAC
  accepted. Both production reference tables created at 15:04:03 Europe/Prague,
  64 keys, one sync row, revision 1; scheduler absence and fresh backup gates
  retained. No restart/activation. Prior cancelled attempt performed no DB write.
- Independent readonly postflight at 15:04:19 passed: exact keys/hash/columns,
  original owner/effective runtime grants and PUBLIC revoke verified. Consumer
  counts unchanged and all five old FKs intact; no new FK exists yet.
- Evidence: artifacts/mereni/vodomery_reference_create_fill_approved_20261012.json
  and vodomery_reference_create_fill_readonly_verified_20261012.json in same directory.
- Next separate operation approval: add NOT VALID RESTRICT/RESTRICT FK
  fk_vodomery_mereni_ident_reference on monitoring.Mereni_vodomery_vse.
  Explain automatic SHARE ROW EXCLUSIVE on consumer/reference, lock timeout 2s,
  statement timeout 20s. Validation/removal remain later independent operations.
- Owner=runtime privilege qualification remains accepted; no strict owner-role
  isolation claimed. Earlier elevation-blocked entries are history.

### 2026-10-12 - Create-fill approved; OS elevation prevented execution

- User explicitly approved create-fill of both reference tables/64 keys/state
  row and reviewed owner/grants. Elevated launcher was cancelled by Windows UAC
  before the migration Python process/journal. Readonly check proved both
  target tables still absent.
- Normal-session fallback preserved all gates and refused unreadable process
  identities (scheduler_reappeared_or_identity_unreadable, not_started) before
  DB connection/write. No create-fill journal/output exists. Authorization
  persists; actual execution needs OS-elevated identity validation, no guard bypass.
- Added prepared approved-batch launcher and independent read-only create-fill
  postflight helper. Awaiting clarification whether user can see UAC dialog;
  no renewed operation approval required. Do not proceed to FK batches yet.

### 2026-10-12 - Approved scheduler stop scope and fresh production backup completed

- User approved scheduler-only stop and fresh backup. Stop helper refused stale
  heartbeat before process action; elevated inspection found scheduler already
  absent. Double fresh identity/listener verification at 14:37:54 Europe/Prague
  proved absence and retained API/dashboard/Caddy. No kill performed; prior exit
  cause unestablished. DB readonly check: seven idle connections, zero open txns.
- Fresh full backup verified at 14:40:09: 343023403 bytes, SHA-256
  3a73bcb43dea86f26bc6bba134b666d1d866df81d8bcce0905eda6df738dc4c6,
  full archive decode and ownership/ACL/comments/sequences retained. Private
  manifest in LOCALAPPDATA recovery/gis_recovery_final_20261009/
  production_before_gis_20261012_123935.manifest.json.
- Evidence: artifacts/mereni/water_scheduler_already_absent_20261012_123754_725.json,
  water_reference_backup_20261012_123934_782.jsonl and
  vodomery_reference_preflight_after_backup_20261012.json in same directory.
- New after-backup preflight ready; production reference tables/FKs unchanged,
  activation false, scheduler not restarted. Next approval: create-fill two
  local tables/64 keys/state row, original owner and grant policy in runbook.
  Runtime owner privileges are not restricted by column grants.

### 2026-10-12 - Water-meter reference step 5 prepared; operational approval pending

- Added gated one-operation migration helper and production runbook, with plan/
  runner/candidate hashes, connection identity, fresh stop and full verified
  backup gates. Per-table add/validate/drop and restore/remove-new rollback
  phases; no activation, process control, automatic resume or CASCADE.
- 68 local tests passed. Synthetic approved-copy rehearsal tested phase logic,
  ownership/grants and complete five-table forward/return roundtrip; entire
  transaction rolled back. Evidence: artifacts/mereni/vodomery_reference_production_runner_rehearsal_20261012.json.
- Fresh readonly preflight at 12:27:29 UTC ready: 64 source/59 legacy keys,
  all references covered, old FKs valid, new targets absent, activation false.
  Owner matches runtime; column grants do not remove implicit owner rights.
  Ownership/ACL policy needs concrete create-fill review.
- Backup tooling preflight passed; no new backup or production apply yet.
  Scheduler remains running. Next is separately approved scheduler-only stop,
  then fresh backup. Old GIS stop proof invalid after scheduler restoration.
- Runbook: ../plans/database/VODOMERY_LOCAL_REFERENCE_PRODUCTION_RUNBOOK.md.
  Preflight: artifacts/mereni/vodomery_reference_production_preflight_verified_20261012.json.

### 2026-10-12 - Water-meter reference step 4 source integration candidate verified

- Added disabled-by-default VODOMERY_REFERENCE_ENABLED runtime integration,
  full direct MSSQL source adapter, synchronization before import, pre-filter
  identifier guards, manual expected-zero/rule preparation and derived profile/
  event/outlier guards. ORM targets updated; old map relationship is viewonly
  with no measurement delete-orphan. Latent subscription model is not a sixth
  production FK migration. API inventory/authorization regression updated.
- 446 water-meter/API regression tests passed. Read-only audit at 11:55:14 UTC
  proved direct MSSQL/foreign source same 64 valid keys, activation false,
  reference/state absent, non-superuser role with required existing consumer
  CRUD/owner-role availability. New target ownership/grants remain step-5 gates.
- Evidence: artifacts/mereni/vodomery_reference_integration_tests_20261012.xml,
  vodomery_reference_integration_privileges_20261012.json and 15-file
  vodomery_reference_integration_candidate_manifest_20261012.json in that directory.
- Step 4 source preparation complete, not deployed/activated. No .env change,
  production DDL/DML, process restart or new runtime import executed. Next step 5:
  concrete migration/fill/ACL/preflight/backup/lock review and per-operation approval.
  Plan: ../plans/database/VODOMERY_LOCAL_REFERENCE_INTEGRATION.md.

### 2026-10-12 - Water-meter reference step 3 complete; integration next

- Added caller-owned PostgreSQL reference_store adapter: atomic reference/state
  writes, revision CAS, postwrite verification/savepoint rollback and bounded
  failed-attempt metadata. No application wiring, own engine, DDL or delivery.
- Final unit suite: 41 passed. Expanded rollback-only DB rehearsal: 21 checks
  passed, including repeat/absence/return/outage and failed-apply atomicity.
- User then approved separate removal of the synthetic test portion of the copy.
  Actual two-client proof in gis_rehearsal_20261008/new concurrency schema passed:
  stale writer rejected, winner revision/content verified; both test tables and
  schema removed without CASCADE, cleanup verified read-only. Production unchanged.
- Evidence: artifacts/mereni/vodomery_reference_store_final_unit_tests_20261012.xml,
  vodomery_reference_store_pg_rehearsal_20261012.json and
  vodomery_reference_concurrency_pg_rehearsal_20261012.json in the same directory.
- Step 3 local helpers/isolated evidence closed. Next step 4: complete writer/API/
  manual/ORM/source-adapter integration and actual privileges. SQL candidates
  still require production fill/ACL/backup/apply gates in step 5.

### 2026-10-12 - Approved isolated water-meter FK rehearsal passed

- User explicitly approved the proposed synthetic test in gis_rehearsal_20261008.
  Executed the gated runner: all 13 checks passed (five validated RESTRICT FKs,
  unknown keys, delete/update rejection, timestamp/whitespace checks, absent-source
  historical backfill, nullable rule and restoration of original FKs).
- Entire test transaction rolled back; separate read-only verification confirmed
  vodomery_reference_test_20261012 does not exist. No production writes, existing
  rehearsal-table changes, process control or delivery. Evidence:
  artifacts/mereni/vodomery_reference_pg_rehearsal_20261012.json.
- Step 3 FK/retention/backfill/rollback item complete. Full step 3 remains open:
  actual sync-state DB adapter and two-client concurrency proof still pending.
  Earlier pending-target bullets describe the prior proposal state.

### 2026-10-12 - Water-meter reference step 3 local preparation verified

- Added pure reference planner, file-only dry-run, guarded six-stage SQL
  candidates and explicitly gated rollback-only synthetic PostgreSQL rehearsal
  runner. No application wiring, .env mutation, production connection/write,
  process action or delivery. Unit tests and synthetic CLI review/accept smoke
  passed (34 tests); artifacts/mereni/vodomery_reference_unit_tests_verified_20261012.xml.
- Step 3 remains open: proposed isolated DB gis_rehearsal_20261008 and new
  synthetic schema vodomery_reference_test_20261012 await explicit target
  confirmation. Rehearsal runner has not been executed against any DB.
  Actual PostgreSQL FK/rollback and multi-client synchronization proof pending.
- Details/limits: ../plans/database/VODOMERY_LOCAL_REFERENCE_REHEARSAL.md.
  SQL candidates are not a completed production apply/ACL/fill runner.

### 2026-10-12 - Water-meter reference step 2 closed after explicit action approval

- User explicitly confirmed all five proposed ON DELETE RESTRICT / ON UPDATE
  RESTRICT FKs, no consumption-point identifier change on device exchange,
  and a separate controlled migration for renaming. Recorded DEC-180 and
  closed design step 2 in the partial plan and version-1 contract.
- Next: step 3 local helper/dry-run/test preparation. Full runtime-writer,
  ORM and actual privilege verification remains step 4. No code/DB/runtime
  mutation in this approval-recording turn; production apply remains separate.
- The preceding pending-action entries are historical proposal status.

### 2026-10-12 - Water-meter reference step 2 contract prepared for review

- Saved ../plans/database/VODOMERY_LOCAL_REFERENCE_CONTRACT.md version 1:
  four-column local reference, separate sync state/revision, validated full
  snapshots, review of every disappeared key, historical-key retention,
  minimal runtime rights and writer ordering. No DB/runtime/source-code changes.
- Proposed all five FKs ON DELETE RESTRICT / ON UPDATE RESTRICT; user decision
  pending, step 2 remains open. This would replace four delete cascades and
  the measurement update cascade. DEC-179 accepted direction remains unchanged.
- Source inspection found MAX(source_recid) import progress and silent unknown
  key filtering; contract requires rejecting the import before commit on any
  unknown candidate key, preventing later recids from skipping that row.
- Next: confirm concrete FK actions, then local helper/test preparation in
  step 3. Full writer/ORM/relationship review remains step 4; production apply
  is separately approved step 5. Scheduler remains running.

### 2026-10-12 - Local water-meter reference direction accepted; first step complete

- User selected the local PostgreSQL reference-table direction and requested
  a staged partial plan. Saved VODOMERY-REFERENCE-001 at
  ../plans/database/VODOMERY_LOCAL_REFERENCE_PLAN.md and recorded DEC-179.
- identifikace progressively denotes a consumption point with physical devices
  assigned over time. Parent meter-replacement plan now explicitly qualifies
  its earlier exchange-date suffix proposal; no current identifiers changed.
- Read-only preflight at 10:15:34 Europe/Prague: proposed table absent, source
  has 64 distinct identifiers with no null, blank, whitespace or duplicate
  keys; all seven reviewed identifier columns use varchar(250) with compatible
  default collation. Evidence:
  artifacts/mereni/vodomery_reference_preflight_20261012.json.
- Next is step 2: settle table/synchronization/FK-action contract, then review
  all runtime writers before implementation. No DB/FK/runtime changes; scheduler
  remains running. Production migration and qgis removal need separate approval.

### 2026-10-12 - MSSQL water-meter FK candidate assessed read-only

- User requested evaluating mssql.Zarizeni_vodomery as replacement FK target.
  09:44:16 read-only proof: PostgreSQL foreign table via ogr_fdw, no local
  PK/UNIQUE/index; direct PostgreSQL FK target unsupported. Data coverage passes:
  64 unique/non-null identifiers, all 59 qgis keys covered, zero missing keys
  or rows in all five monitoring FK tables. Evidence:
  artifacts/mereni/qgis_fk_mssql_candidate_20261012.json.
- Possible next design: local reference-key table supplied from MSSQL,
  coordinated with import order, outage behavior and historical-key retention.
  Proposal only; no schema/sync/FK change approved or executed. Audit addendum:
  ../plans/database/QGIS_RETIREMENT_AUDIT_2026-10-12.md.

### 2026-10-12 - Current water-meter view confirmed; legacy qgis FKs remain

- User confirms current water-meter logic uses evidence."v_VODOMĚRY".
  Read-only 09:21:24 proof: view depends on evidence.vodovodni_uzly,
  mssql.Zarizeni_vodomery and monitoring.posledni_mereni_vodomery, not qgis.
  View has 64 unique/non-null identifiers, covers all 59 qgis registry keys
  plus five additional keys. All five monitoring FK tables have zero current
  non-null identifiers missing from this view.
- Five physical FKs still target qgis.vodoměry; view usage does not remove
  them. Next scope is legacy-FK integrity policy and registry disposition,
  not automatically moving qgis registry into evidence or changing the view.
  No FK/view/data/runtime mutation. Coverage evidence:
  artifacts/mereni/qgis_vodomery_view_coverage_20261012.json; audit addendum:
  ../plans/database/QGIS_RETIREMENT_AUDIT_2026-10-12.md.

### 2026-10-12 - Dashboard maps confirmed; qgis retirement read-only audit

- User confirmed dashboard maps now display correctly after GIS restoration.
  Detailed filter-combination visual validation was not separately reported.
  Scheduler remains restored; this audit did not change runtime or DB objects.
- Fresh read-only audit confirms five validated monitoring FKs still target
  qgis."vodoměry", covering 2999246 non-null referencing rows (snapshot).
  Database-level search_path still includes qgis; seven unqualified table
  names resolve there. Current 29 map sources and reviewed views/functions
  have no discovered qgis dependency. Recursive catalog review confirms
  external dependency objects are the five FKs and their internal RI triggers.
- qgis has 32 tables / 1918 rows, 26 sequences, 37 indexes. Fifteen of 25
  same-name evidence comparisons differ in common nonspatial projections;
  seven qgis tables lack same-name evidence counterparts. No deletion approved
  or executed. Coordinate registry preservation and FK policy with the
  runtime drop_legacy_identifikace_fk helper before any schema move.
- Authoritative report: ../plans/database/QGIS_RETIREMENT_AUDIT_2026-10-12.md.
  Source helper: scripts/database/audit_qgis_dependencies.py; sanitized
  artifacts qgis_dependency_audit_2026_10_12_v2.json and
  qgis_dependency_supplement_2026_10_12.json under artifacts/mereni.
  External QGIS/client usage and arbitrary dynamic SQL remain evidence gaps.

### 2026-10-12 - Scheduler restored after completed GIS recovery

- User explicitly approved scheduler-only start. Elevated existing helper
  verified startup at 08:42:44 Europe/Prague: started=true, fresh_heartbeat=true,
  status=verified, one scheduler tree (PID 23288), retained_listeners_verified=true.
  New heartbeat 08:42:43.639898; next quarter_hour_job 08:46:00.
  Evidence: artifacts/mereni/gis_scheduler_start_20261012_064244_682.json.
- API/dashboard/Caddy retained; no workstation or HOST restart. GIS restoration
  remains complete: geometry 66/66, indexes 9/9, triggers 4/4, views 20/20.
  Read-only all-object/ACL/data and 29 map-source GeoJSON checks passed before
  startup. Browser map/filter visual validation remains unconfirmed; schema
  migration/qgis retirement remains separate work.
- Scheduler stop evidence from 07:18:03 is now invalid for further applies.
  Backup production_before_gis_20261012_051912.manifest.json remains historical
  pre-recovery evidence. A future intervention needs newly reviewed runtime
  state, separate stop approval and fresh backup.

### 2026-10-12 - Production GIS database restoration complete; scheduler stopped

- Last separately approved revize.v_mapa_terminy_zarizeni committed and verified
  at 08:39:21 Europe/Prague, including owner/effective ACL. Geometry 66/66,
  GiST indexes 9/9, missing triggers 4/4 and views 20/20 now restored.
  Evidence: artifacts/mereni/gis_apply_view_mapa_terminy_20261012_approved.jsonl.
- Independent ordinary-account read-only verification at 08:40:13 passed:
  all 4620 geometry rows exact, nonspatial data matches source, all reviewed
  object definitions/states/owners match, all 20 view ACLs match and SELECT
  access passes. Evidence: artifacts/mereni/gis_final_readonly_verified_20261012.json.
- Full SELECT count checks on 20 views and normalization/transformation/GeoJSON
  checks on all 29 configured map sources passed at 08:41:03 (1303 drawable
  geometries). Evidence: artifacts/mereni/gis_views_maps_readonly_verified_20261012.json.
  Browser dashboard map/filter visual validation remains unconfirmed.
- Scheduler remains stopped since approved 07:18:03 stop; API/dashboard/Caddy
  were retained. Scheduler start requires separate explicit approval. HOST
  remained running; no connection gate/client termination/database swap.
  Fresh verified private backup production_before_gis_20261012_051912.manifest.json
  retained. Schema migration/qgis retirement remains separate pending work.

### 2026-10-12 - Nineteenth GIS view committed and verified

- Separately approved evidence.v_MANOMETRY restored at 08:38:25 Europe/Prague:
  object_verified, committed=true; definition, owner and effective ACL verified
  after commit. All geometry values checked before apply.
  Evidence: artifacts/mereni/gis_apply_view_manometry_20261012_approved.jsonl.
- Geometry complete 66/66, indexes 9/9, triggers 4/4; views complete 19/20.
  Last proposed revize.v_mapa_terminy_zarizeni in verified dependency order;
  separate apply approval pending. Scheduler remains stopped; backup retained.

### 2026-10-12 - Eighteenth GIS view committed and verified

- Separately approved monitoring.posledni_mereni_manometry restored at
  08:37:32 Europe/Prague: object_verified, committed=true; definition, owner
  and effective ACL verified after commit. All geometry values checked before apply.
  Evidence: artifacts/mereni/gis_apply_view_posledni_mereni_manometry_20261012_approved.jsonl.
- Geometry complete 66/66, indexes 9/9, triggers 4/4; views complete 18/20.
  Next proposed evidence.v_MANOMETRY in verified dependency order; separate
  apply approval pending. Scheduler remains stopped; fresh backup retained.

### 2026-10-12 - Seventeenth GIS view committed and verified

- Separately approved evidence."v_ZÁVORY" restored at 08:36:32 Europe/Prague:
  object_verified, committed=true; definition, owner and effective ACL verified
  after commit. All geometry values checked before apply.
  Evidence: artifacts/mereni/gis_apply_view_zavory_20261012_approved.jsonl.
- Geometry complete 66/66, indexes 9/9, triggers 4/4; views complete 17/20.
  Next proposed monitoring.posledni_mereni_manometry in verified dependency
  order; separate apply approval pending. Scheduler stopped; backup retained.

### 2026-10-12 - Sixteenth GIS view committed and verified

- Separately approved evidence."v_ZDVIHACÍ PLOŠINY" restored at 08:35:43
  Europe/Prague: object_verified, committed=true; definition, owner and
  effective ACL verified after commit. All geometry values checked before apply.
  Evidence: artifacts/mereni/gis_apply_view_zdvihaci_plosiny_20261012_approved.jsonl.
- Geometry complete 66/66, indexes 9/9, triggers 4/4; views complete 16/20.
  Next proposed evidence."v_ZÁVORY" in verified dependency order; separate
  apply approval pending. Scheduler remains stopped; fresh backup retained.

### 2026-10-12 - Fifteenth GIS view committed and verified

- Separately approved evidence."v_VÝTAHY" restored at 08:34:50 Europe/Prague:
  object_verified, committed=true; definition, owner and effective ACL verified
  after commit. All geometry values checked before apply.
  Evidence: artifacts/mereni/gis_apply_view_vytahy_20261012_approved.jsonl.
- Geometry complete 66/66, indexes 9/9, triggers 4/4; views complete 15/20.
  Next proposed evidence."v_ZDVIHACÍ PLOŠINY" in verified dependency order;
  separate apply approval pending. Scheduler remains stopped; backup retained.

### 2026-10-12 - Fourteenth GIS view committed and verified

- Separately approved evidence.v_VZT restored at 08:34:00 Europe/Prague:
  object_verified, committed=true; definition, owner and effective ACL verified
  after commit. All geometry values checked before apply.
  Evidence: artifacts/mereni/gis_apply_view_vzt_20261012_approved.jsonl.
- Geometry complete 66/66, indexes 9/9, triggers 4/4; views complete 14/20.
  Next proposed evidence."v_VÝTAHY" in verified dependency order; separate
  apply approval pending. Scheduler remains stopped; fresh backup retained.

### 2026-10-12 - Thirteenth GIS view committed and verified

- Separately approved evidence."v_VODOMĚRY" restored at 08:33:05
  Europe/Prague: object_verified, committed=true; definition, owner and
  effective ACL verified after commit. All geometry values checked before apply.
  Evidence: artifacts/mereni/gis_apply_view_vodomery_20261012_approved.jsonl.
- Geometry complete 66/66, indexes 9/9, triggers 4/4; views complete 13/20.
  Next proposed evidence.v_VZT in verified dependency order; separate apply
  approval pending. Scheduler remains stopped; fresh backup retained.

### 2026-10-12 - Twelfth GIS view committed and verified

- Separately approved evidence."v_TLAKOVÉ NÁDOBY" restored at 08:32:07
  Europe/Prague: object_verified, committed=true; definition, owner and
  effective ACL verified after commit. All geometry values checked before apply.
  Evidence: artifacts/mereni/gis_apply_view_tlakove_nadoby_20261012_approved.jsonl.
- Geometry complete 66/66, indexes 9/9, triggers 4/4; views complete 12/20.
  Next proposed evidence."v_VODOMĚRY" in verified dependency order;
  separate apply approval pending. Scheduler remains stopped; backup retained.

### 2026-10-12 - Eleventh GIS view committed and verified

- Separately approved evidence."v_SPALINOVÉ CESTY" restored at 08:31:05
  Europe/Prague: object_verified, committed=true; definition, owner and
  effective ACL verified after commit. All geometry values checked before apply.
  Evidence: artifacts/mereni/gis_apply_view_spalinove_cesty_20261012_approved.jsonl.
- Geometry complete 66/66, indexes 9/9, triggers 4/4; views complete 11/20.
  Next proposed evidence."v_TLAKOVÉ NÁDOBY" in verified dependency order;
  separate apply approval pending. Scheduler remains stopped; backup retained.

### 2026-10-12 - Tenth GIS view committed and verified

- Separately approved evidence."v_SEKČNÍ VRATA" restored at 08:30:04
  Europe/Prague: object_verified, committed=true; definition, owner and
  effective ACL verified after commit. All geometry values checked before apply.
  Evidence: artifacts/mereni/gis_apply_view_sekcni_vrata_20261012_approved.jsonl.
- Geometry complete 66/66, indexes 9/9, triggers 4/4; views complete 10/20.
  Next proposed evidence."v_SPALINOVÉ CESTY" in verified dependency order;
  separate apply approval pending. Scheduler remains stopped; backup retained.

### 2026-10-12 - Ninth GIS view committed and verified

- Separately approved evidence."v_RYCHLOBĚŽNÉ ROLETY" restored at 08:29:06
  Europe/Prague: object_verified, committed=true; definition, owner and
  effective ACL verified after commit. All geometry values checked before apply.
  Evidence: artifacts/mereni/gis_apply_view_rychlobezne_rolety_20261012_approved.jsonl.
- Geometry complete 66/66, indexes 9/9, triggers 4/4; views complete 9/20.
  Next proposed evidence."v_SEKČNÍ VRATA" in verified dependency order;
  separate apply approval pending. Scheduler remains stopped; backup retained.

### 2026-10-12 - Eighth GIS view committed and verified

- Separately approved evidence."v_PLYNOVÁ ZAŘÍZENÍ" restored at 08:28:17
  Europe/Prague: object_verified, committed=true; definition, owner and
  effective ACL verified after commit. All geometry values checked before apply.
  Evidence: artifacts/mereni/gis_apply_view_plynova_zarizeni_20261012_approved.jsonl.
- Geometry complete 66/66, indexes 9/9, triggers 4/4; views complete 8/20.
  Next proposed evidence."v_RYCHLOBĚŽNÉ ROLETY" in verified dependency order;
  separate apply approval pending. Scheduler remains stopped; backup retained.

### 2026-10-12 - Seventh GIS view committed and verified

- Separately approved evidence."v_PLYNOMĚRY" restored at 08:27:28
  Europe/Prague: object_verified, committed=true; definition, owner and
  effective ACL verified after commit. All geometry values checked before apply.
  Evidence: artifacts/mereni/gis_apply_view_plynomery_20261012_approved.jsonl.
- Geometry complete 66/66, indexes 9/9, triggers 4/4; views complete 7/20.
  Next proposed evidence."v_PLYNOVÁ ZAŘÍZENÍ" in verified dependency order;
  separate apply approval pending. Scheduler remains stopped; backup retained.

### 2026-10-12 - Sixth GIS view committed and verified

- Separately approved evidence.v_PATRA_GEOMETRY restored at 08:26:38
  Europe/Prague: object_verified, committed=true; definition, owner and
  effective ACL verified after commit. All geometry values checked before apply.
  Evidence: artifacts/mereni/gis_apply_view_patra_geometry_20261012_approved.jsonl.
- Geometry complete 66/66, indexes 9/9, triggers 4/4; views complete 6/20.
  Next proposed evidence."v_PLYNOMĚRY" in verified dependency order;
  separate apply approval pending. Scheduler remains stopped; backup retained.

### 2026-10-12 - Fifth GIS view committed and verified

- Separately approved evidence.v_KLIMATIZACE restored at 08:25:43 Europe/Prague:
  object_verified, committed=true; definition, owner and effective ACL verified
  after commit. All geometry values checked before apply.
  Evidence: artifacts/mereni/gis_apply_view_klimatizace_20261012_approved.jsonl.
- Geometry complete 66/66, indexes 9/9, triggers 4/4; views complete 5/20.
  Next proposed evidence.v_PATRA_GEOMETRY in verified dependency order;
  separate apply approval pending. Scheduler remains stopped; backup retained.

### 2026-10-12 - Fourth GIS view committed and verified

- Separately approved evidence.v_KALORIMETRY restored at 08:24:23 Europe/Prague:
  object_verified, committed=true; definition, owner and effective ACL verified
  after commit. All geometry values checked before apply.
  Evidence: artifacts/mereni/gis_apply_view_kalorimetry_20261012_approved.jsonl.
- Geometry complete 66/66, indexes 9/9, triggers 4/4; views complete 4/20.
  Next proposed evidence.v_KLIMATIZACE in verified dependency order; separate
  apply approval pending. Scheduler remains stopped; fresh backup retained.

### 2026-10-12 - Third GIS view committed and verified

- Separately approved evidence.v_HYDRANTY restored at 08:23:32 Europe/Prague:
  object_verified, committed=true; definition, owner and effective ACL verified
  after commit. All geometry values checked before apply.
  Evidence: artifacts/mereni/gis_apply_view_hydranty_20261012_approved.jsonl.
- Geometry complete 66/66, indexes 9/9, triggers 4/4; views complete 3/20.
  Next proposed evidence.v_KALORIMETRY in verified dependency order; separate
  apply approval pending. Scheduler remains stopped; fresh backup retained.

### 2026-10-12 - Second GIS view committed and verified

- Separately approved evidence."v_HASÍCÍ PŘÍSTROJE" restored at 08:22:42
  Europe/Prague: object_verified, committed=true; definition, owner and
  effective ACL verified after commit. All geometry values checked before apply.
  Evidence: artifacts/mereni/gis_apply_view_hasici_pristroje_20261012_approved.jsonl.
- Geometry complete 66/66, indexes 9/9, triggers 4/4; views complete 2/20.
  Next proposed evidence.v_HYDRANTY in verified dependency order; separate
  apply approval pending. Scheduler remains stopped; fresh backup retained.

### 2026-10-12 - First GIS view committed and verified

- Separately approved evidence."v_DVEŘE" restored at 08:21:38 Europe/Prague:
  object_verified, committed=true; definition, owner and effective ACL verified
  after commit. All geometry values checked before apply.
  Evidence: artifacts/mereni/gis_apply_view_dvere_20261012_approved.jsonl.
- Geometry complete 66/66, indexes 9/9, triggers 4/4; views complete 1/20.
  Next proposed evidence."v_HASÍCÍ PŘÍSTROJE" in verified dependency order;
  separate apply approval pending. Scheduler remains stopped; fresh backup retained.

### 2026-10-12 - All four missing GIS triggers restored

- Separately approved trg_recompute_network_potrubi on
  evidence.vodovodni_potrubi restored at 08:20:33 Europe/Prague:
  object_verified, committed=true; definition and enabled state verified
  after commit. All geometry values checked before apply.
  Evidence: artifacts/mereni/gis_apply_trigger_recompute_network_20261012_approved.jsonl.
- Geometry complete 66/66; indexes complete 9/9; missing triggers complete
  4/4. Twenty views remain. First proposed evidence."v_DVEŘE" in verified
  dependency order; separate apply approval pending. Restore preserves source
  owner and effective ACL. Scheduler remains stopped; fresh backup retained.

### 2026-10-12 - Third missing GIS trigger committed and verified

- Separately approved trg_recompute_topeni_from_topeni_potrubi on
  evidence.topeni_potrubi restored at 08:18:37 Europe/Prague: object_verified,
  committed=true; definition and enabled state verified after commit.
  All geometry values checked before apply.
  Evidence: artifacts/mereni/gis_apply_trigger_recompute_topeni_20261012_approved.jsonl.
- Geometry complete 66/66; indexes complete 9/9. One trigger and twenty
  views remain. Last proposed trigger trg_recompute_network_potrubi on
  evidence.vodovodni_potrubi; separate apply approval pending. Scheduler
  remains stopped; fresh verified backup retained.

### 2026-10-12 - Second missing GIS trigger committed and verified

- Separately approved trg_fill_topeni_potrubi on evidence.topeni_potrubi
  restored at 08:17:33 Europe/Prague: object_verified, committed=true;
  definition and enabled state verified after commit. All geometry values
  checked before apply.
  Evidence: artifacts/mereni/gis_apply_trigger_fill_topeni_20261012_approved.jsonl.
- Geometry complete 66/66; indexes complete 9/9. Two triggers and twenty
  views remain. Next proposed trg_recompute_topeni_from_topeni_potrubi on
  evidence.topeni_potrubi; separate apply approval pending. Scheduler remains
  stopped; fresh verified backup retained.

### 2026-10-12 - First missing GIS trigger committed and verified

- Separately approved set_nodes_plynovodni_potrubi_trg on
  evidence.plynovodni_potrubi restored at 08:16:40 Europe/Prague:
  object_verified, committed=true; definition and enabled state verified
  after commit. All geometry values checked before apply.
  Evidence: artifacts/mereni/gis_apply_trigger_set_nodes_plyn_20261012_approved.jsonl.
- Geometry complete 66/66; indexes complete 9/9. Three triggers and twenty
  views remain. Next proposed trg_fill_topeni_potrubi on evidence.topeni_potrubi;
  separate apply approval pending. Scheduler remains stopped; backup retained.

### 2026-10-12 - All nine GIS dependency indexes restored

- Separately approved qgis."idx_vodoměry_geom" on qgis."vodoměry" restored
  at 08:15:28 Europe/Prague: object_verified, committed=true; definition
  verified after commit. All geometry values checked before apply.
  Evidence: artifacts/mereni/gis_apply_index_qgis_vodomery_20261012_approved.jsonl.
- Geometry complete 66/66; indexes complete 9/9. Four missing triggers and
  twenty views remain. First proposed trigger set_nodes_plynovodni_potrubi_trg
  on evidence.plynovodni_potrubi; separate apply approval pending. Scheduler
  remains stopped; fresh verified backup retained.

### 2026-10-12 - Eighth GIS dependency index committed and verified

- Separately approved qgis."idx_plynoměry_geom" on qgis."plynoměry" restored
  at 08:14:34 Europe/Prague: object_verified, committed=true; definition
  verified after commit. All geometry values checked before apply.
  Evidence: artifacts/mereni/gis_apply_index_qgis_plynomery_20261012_approved.jsonl.
- Geometry phase complete 66/66. Dependencies remaining: one index,
  four triggers, twenty views. Last proposed index qgis."idx_vodoměry_geom"
  on qgis."vodoměry"; separate apply approval pending. Scheduler remains
  stopped; fresh verified backup retained.

### 2026-10-12 - Seventh GIS dependency index committed and verified

- Separately approved qgis.idx_manometry_geom on qgis.manometry restored
  at 08:13:45 Europe/Prague: object_verified, committed=true; definition
  verified after commit. All geometry values checked before apply.
  Evidence: artifacts/mereni/gis_apply_index_qgis_manometry_20261012_approved.jsonl.
- Geometry phase complete 66/66. Dependencies remaining: two indexes,
  four triggers, twenty views. Next proposed qgis."idx_plynoměry_geom" on
  qgis."plynoměry"; separate apply approval pending. Scheduler remains stopped;
  fresh verified backup retained.

### 2026-10-12 - Sixth GIS dependency index committed and verified

- Separately approved qgis.idx_kalorimetry_geom on qgis.kalorimetry restored
  at 08:12:57 Europe/Prague: object_verified, committed=true; definition
  verified after commit. All geometry values checked before apply.
  Evidence: artifacts/mereni/gis_apply_index_qgis_kalorimetry_20261012_approved.jsonl.
- Geometry phase complete 66/66. Dependencies remaining: three indexes,
  four triggers, twenty views. Next proposed qgis.idx_manometry_geom on
  qgis.manometry; separate apply approval pending. Scheduler remains stopped;
  fresh verified backup retained.

### 2026-10-12 - Fifth GIS dependency index committed and verified

- Separately approved evidence.vodovodni_uzly_geom_idx on
  evidence.vodovodni_uzly restored at 08:12:07 Europe/Prague:
  object_verified, committed=true; definition verified after commit.
  All geometry values checked before apply.
  Evidence: artifacts/mereni/gis_apply_index_vodovodni_uzly_20261012_approved.jsonl.
- Geometry phase complete 66/66. Dependencies remaining: four indexes,
  four triggers, twenty views. Next proposed qgis.idx_kalorimetry_geom on
  qgis.kalorimetry; separate apply approval pending. Scheduler remains stopped;
  fresh verified backup retained.

### 2026-10-12 - Fourth GIS dependency index committed and verified

- Separately approved evidence.vodovodni_potrubi_geom_idx on
  evidence.vodovodni_potrubi restored at 08:11:19 Europe/Prague:
  object_verified, committed=true; definition verified after commit.
  All geometry values checked before apply.
  Evidence: artifacts/mereni/gis_apply_index_vodovodni_potrubi_20261012_approved.jsonl.
- Geometry phase complete 66/66. Dependencies remaining: five indexes,
  four triggers, twenty views. Next proposed evidence.vodovodni_uzly_geom_idx
  on evidence.vodovodni_uzly; separate apply approval pending. Scheduler
  remains stopped; fresh verified backup retained.

### 2026-10-12 - Third GIS dependency index committed and verified

- Separately approved evidence.topeni_potrubi_geom_gix on
  evidence.topeni_potrubi restored at 08:09:21 Europe/Prague:
  object_verified, committed=true; definition verified after commit.
  All geometry values checked before apply.
  Evidence: artifacts/mereni/gis_apply_index_topeni_potrubi_20261012_approved.jsonl.
- Geometry phase complete 66/66. Dependencies remaining: six indexes,
  four triggers, twenty views. Next proposed evidence.vodovodni_potrubi_geom_idx
  on evidence.vodovodni_potrubi; separate apply approval pending. Scheduler
  remains stopped; fresh verified backup retained.

### 2026-10-12 - Second GIS dependency index committed and verified

- Separately approved evidence.plynovodni_potrubi_geom_idx on
  evidence.plynovodni_potrubi restored at 08:07:25 Europe/Prague:
  object_verified, committed=true; definition verified after commit.
  All geometry values checked before apply.
  Evidence: artifacts/mereni/gis_apply_index_plynovodni_potrubi_20261012_approved.jsonl.
- Geometry phase complete 66/66. Dependencies remaining: seven indexes,
  four triggers, twenty views. Next proposed evidence.topeni_potrubi_geom_gix
  on evidence.topeni_potrubi; separate apply approval pending. Scheduler
  remains stopped; fresh verified backup retained.

### 2026-10-12 - First GIS dependency index committed and verified

- Separately approved evidence.radiatory_geom_gix on evidence."RADIÁTORY"
  restored at 08:06:29 Europe/Prague: object_verified, committed=true;
  definition verified after commit. All geometry values checked before apply.
  Evidence: artifacts/mereni/gis_apply_index_radiatory_20261012_approved.jsonl.
- Geometry phase remains complete 66/66. Dependencies remaining: eight indexes,
  four triggers, twenty views. Next proposed index:
  evidence.plynovodni_potrubi_geom_idx on evidence.plynovodni_potrubi;
  separate apply approval pending. Scheduler remains stopped; fresh verified
  production_before_gis_20261012_051912.manifest.json retained.

### 2026-10-12 - Geometry phase complete; dependency restoration pending

- Separately approved evidence.vodovodni_potrubi apply completed at 08:04:21
  Europe/Prague: 253 rows, table_verified, committed=true. trg_set_nodes
  restored to exact prior state before commit; geometry, nonspatial data and
  retained catalog verified after commit.
  Evidence: artifacts/mereni/gis_apply_vodovodni_potrubi_20261012_approved.jsonl.
- Independent read-only preflight of all 66 tables completed at 08:05:26:
  every table already_restored=true, all 4620 geometry rows match source,
  nonspatial data and schema checks passed.
  Evidence: artifacts/mereni/gis_all_geometry_verified_20261012.json.
- Dependency preflight passed at 08:04:34: missing_geometry_columns=0;
  remaining indexes=9, triggers=4, views=20. No dependency apply yet.
  First proposed object: evidence.radiatory_geom_gix on evidence."RADIÁTORY";
  CREATE INDEX GiST uses automatic SHARE lock (reads allowed, writes blocked).
  Separate object approval pending; scheduler remains stopped; fresh backup
  production_before_gis_20261012_051912.manifest.json retained.

### 2026-10-12 - Sixty-fifth geometry batch committed and verified

- Separately approved evidence.plynovodni_uzly apply completed at 08:03:27
  Europe/Prague: 73 rows, table_verified, committed=true. Temporarily disabled
  trg_recompute_network_plyn_uzly and trg_recompute_plynova_zarizeni_from_uzly
  restored to exact prior states before commit; geometry, nonspatial data and
  retained catalog verified after commit.
  Evidence: artifacts/mereni/gis_apply_plynovodni_uzly_20261012_approved.jsonl.
- Geometry progress 65/66. Last evidence.vodovodni_potrubi read-only
  preflight passed at 08:03:33: 253 rows, already_restored=false. Requires
  temporary disable/exact restore of trg_set_nodes in the same transaction.
  Specific apply unapproved; scheduler remains stopped; fresh backup retained.

### 2026-10-12 - Sixty-fourth geometry batch committed and verified

- Separately approved evidence.plynovodni_potrubi apply completed at 08:02:28
  Europe/Prague: 47 rows, table_verified, committed=true. Temporarily disabled
  trg_recompute_network_plyn_potrubi restored to its exact prior state before
  commit; geometry, nonspatial data and retained catalog verified after commit.
  Evidence: artifacts/mereni/gis_apply_plynovodni_potrubi_20261012_approved.jsonl.
- Geometry progress 64/66. Next evidence.plynovodni_uzly read-only preflight
  passed at 08:02:39: 73 rows, already_restored=false. Requires temporary
  disable/exact restore of trg_recompute_network_plyn_uzly and
  trg_recompute_plynova_zarizeni_from_uzly within the same transaction.
  Specific apply unapproved; scheduler stopped; fresh verified backup retained.

### 2026-10-12 - Sixty-third geometry batch committed and verified

- Separately approved qgis."vodovodní uzávěry" apply completed at 08:01:33
  Europe/Prague: 101 rows, table_verified, committed=true, no trigger disabled.
  Geometry, nonspatial data and retained catalog verified after commit.
  Evidence: artifacts/mereni/gis_apply_qgis_vodovodni_uzavery_20261012_approved.jsonl.
- Geometry progress 63/66. Next evidence.plynovodni_potrubi read-only
  preflight passed at 08:01:40: 47 rows, already_restored=false. Requires
  temporarily disabling trg_recompute_network_plyn_potrubi and restoring
  its exact state within the same transaction, under the earlier approved
  four-trigger scope. This specific apply remains unapproved. Scheduler
  remains stopped; production_before_gis_20261012_051912.manifest.json retained.

### 2026-10-12 - Sixty-second geometry batch committed and verified

- Separately approved qgis."vodovod SČVK" apply completed at 08:00:36
  Europe/Prague: 1052 rows, table_verified, committed=true, no trigger disabled.
  Geometry, nonspatial data and retained catalog verified after commit.
  Evidence: artifacts/mereni/gis_apply_qgis_vodovod_scvk_20261012_approved.jsonl.
- Geometry progress 62/66. Next qgis."vodovodní uzávěry" read-only preflight
  passed at 08:00:44: 101 rows, already_restored=false, no trigger to disable.
  Next apply unapproved; scheduler remains stopped and fresh verified backup
  production_before_gis_20261012_051912.manifest.json remains available.

### 2026-10-12 - Sixty-first geometry batch committed and verified

- Separately approved qgis.vodovod apply completed at 07:59:48 Europe/Prague:
  123 rows, table_verified, committed=true, no trigger disabled. Geometry,
  nonspatial data and retained catalog verified after commit.
  Evidence: artifacts/mereni/gis_apply_qgis_vodovod_20261012_approved.jsonl.
- Geometry progress 61/66. Next qgis."vodovod SČVK" read-only preflight
  passed at 07:59:53: 1052 rows, already_restored=false, no trigger to disable.
  Next apply unapproved; scheduler remains stopped and fresh verified backup
  production_before_gis_20261012_051912.manifest.json remains available.

### 2026-10-12 - Sixtieth geometry batch committed and verified

- Separately approved qgis."vodoměry" apply completed at 07:58:36
  Europe/Prague: 59 rows, table_verified, committed=true, no trigger disabled.
  Geometry, nonspatial data and retained catalog verified after commit.
  Evidence: artifacts/mereni/gis_apply_qgis_vodomery_20261012_approved.jsonl.
- Geometry progress 60/66. Next qgis.vodovod read-only preflight passed at
  07:58:43: 123 rows, already_restored=false, no trigger to disable.
  Next apply unapproved; scheduler remains stopped and fresh verified backup
  production_before_gis_20261012_051912.manifest.json remains available.

### 2026-10-12 - Fifty-ninth geometry batch committed and verified

- Separately approved qgis."plynovod GASNET" apply completed at 07:57:45
  Europe/Prague: 79 rows, table_verified, committed=true, no trigger disabled.
  Geometry, nonspatial data and retained catalog verified after commit.
  Evidence: artifacts/mereni/gis_apply_qgis_plynovod_gasnet_20261012_approved.jsonl.
- Geometry progress 59/66. Next qgis."vodoměry" read-only preflight passed
  at 07:57:51: 59 rows, already_restored=false, no trigger to disable.
  Next apply unapproved; scheduler remains stopped and fresh verified backup
  production_before_gis_20261012_051912.manifest.json remains available.

### 2026-10-12 - Fifty-eighth geometry batch committed and verified

- Separately approved qgis.plynovod apply completed at 07:55:32 Europe/Prague:
  12 rows, table_verified, committed=true, no trigger disabled. Geometry,
  nonspatial data and retained catalog verified after commit.
  Evidence: artifacts/mereni/gis_apply_qgis_plynovod_20261012_approved.jsonl.
- Geometry progress 58/66. Next qgis."plynovod GASNET" read-only preflight
  passed at 07:55:37: 79 rows, already_restored=false, no trigger to disable.
  Next apply unapproved; scheduler remains stopped and fresh verified backup
  production_before_gis_20261012_051912.manifest.json remains available.

### 2026-10-12 - Fifty-seventh geometry batch committed and verified

- Separately approved qgis."plynoměry" apply completed at 07:54:57
  Europe/Prague: 28 rows, table_verified, committed=true, no trigger disabled.
  Geometry, nonspatial data and retained catalog verified after commit.
  Evidence: artifacts/mereni/gis_apply_qgis_plynomery_20261012_approved.jsonl.
- Geometry progress 57/66. Next qgis.plynovod read-only preflight passed at
  07:55:01: 12 rows, already_restored=false, no trigger to disable.
  Next apply unapproved; scheduler remains stopped and fresh verified backup
  production_before_gis_20261012_051912.manifest.json remains available.

### 2026-10-12 - Fifty-sixth geometry batch committed and verified

- Separately approved qgis.manometry apply completed at 07:54:06 Europe/Prague:
  three rows, table_verified, committed=true, no trigger disabled. Geometry,
  nonspatial data and retained catalog verified after commit.
  Evidence: artifacts/mereni/gis_apply_qgis_manometry_20261012_approved.jsonl.
- Geometry progress 56/66. Next qgis."plynoměry" read-only preflight passed
  at 07:54:10: 28 rows, already_restored=false, no trigger to disable.
  Next apply unapproved; scheduler remains stopped and fresh verified backup
  production_before_gis_20261012_051912.manifest.json remains available.

### 2026-10-12 - Fifty-fifth geometry batch committed and verified

- Separately approved qgis.kalorimetry apply completed at 07:53:29
  Europe/Prague: 14 rows, table_verified, committed=true, no trigger disabled.
  Geometry, nonspatial data and retained catalog verified after commit.
  Evidence: artifacts/mereni/gis_apply_qgis_kalorimetry_20261012_approved.jsonl.
- Geometry progress 55/66. Next qgis.manometry read-only preflight passed at
  07:53:34: three rows, already_restored=false, no trigger to disable.
  Next apply unapproved; scheduler remains stopped and fresh verified backup
  production_before_gis_20261012_051912.manifest.json remains available.

### 2026-10-12 - Fifty-fourth geometry batch committed and verified

- Separately approved qgis."ZÁVORY" apply completed at 07:52:46 Europe/Prague:
  five rows, table_verified, committed=true, no trigger disabled. Geometry,
  nonspatial data and retained catalog verified after commit.
  Evidence: artifacts/mereni/gis_apply_qgis_zavory_20261012_approved.jsonl.
- Geometry progress 54/66. Next qgis.kalorimetry read-only preflight passed
  at 07:52:50: 14 rows, already_restored=false, no trigger to disable.
  Next apply unapproved; scheduler remains stopped and fresh verified backup
  production_before_gis_20261012_051912.manifest.json remains available.

### 2026-10-12 - Fifty-third geometry batch committed and verified

- Separately approved qgis."VÝTAHY" apply completed at 07:52:11 Europe/Prague:
  two rows, table_verified, committed=true, no trigger disabled. Geometry,
  nonspatial data and retained catalog verified after commit.
  Evidence: artifacts/mereni/gis_apply_qgis_vytahy_20261012_approved.jsonl.
- Geometry progress 53/66. Next qgis."ZÁVORY" read-only preflight passed at
  07:52:15: five rows, already_restored=false, no trigger to disable. Next apply
  unapproved; scheduler remains stopped and fresh verified backup
  production_before_gis_20261012_051912.manifest.json remains available.

### 2026-10-12 - Fifty-second geometry batch committed and verified

- Separately approved qgis.VZT apply completed at 07:51:34 Europe/Prague:
  one row, table_verified, committed=true, no trigger disabled. Geometry,
  nonspatial data and retained catalog verified after commit.
  Evidence: artifacts/mereni/gis_apply_qgis_vzt_20261012_approved.jsonl.
- Geometry progress 52/66. Next qgis."VÝTAHY" read-only preflight passed at
  07:51:39: two rows, already_restored=false, no trigger to disable. Next apply
  unapproved; scheduler remains stopped and fresh verified backup
  production_before_gis_20261012_051912.manifest.json remains available.

### 2026-10-12 - Fifty-first geometry batch committed and verified

- Separately approved qgis.SWITCHE apply completed at 07:51:00 Europe/Prague:
  empty table geometry column restored, table_verified, committed=true, no
  trigger disabled. Column, nonspatial data and retained catalog verified
  after commit.
  Evidence: artifacts/mereni/gis_apply_qgis_switche_20261012_approved.jsonl.
- Geometry progress 51/66. Next qgis.VZT read-only preflight passed at
  07:51:04: one row, already_restored=false, no trigger to disable. Next apply
  unapproved; scheduler remains stopped and fresh verified backup
  production_before_gis_20261012_051912.manifest.json remains available.

### 2026-10-12 - Fiftieth geometry batch committed and verified

- Separately approved qgis."SPALINOVÉ CESTY" apply completed at 07:48:15
  Europe/Prague: four rows, table_verified, committed=true, no trigger disabled.
  Geometry, nonspatial data and retained catalog verified after commit.
  Evidence: artifacts/mereni/gis_apply_qgis_spalinove_cesty_20261012_approved.jsonl.
- Geometry progress 50/66. Next qgis.SWITCHE read-only preflight passed at
  07:48:21: empty table, already_restored=false, no trigger to disable. Next
  column-only apply unapproved; scheduler remains stopped and fresh verified
  production_before_gis_20261012_051912.manifest.json remains backup baseline.

### 2026-10-12 - Forty-ninth geometry batch committed and verified

- Separately approved qgis."SEKČNÍ VRATA" apply completed at 07:47:32
  Europe/Prague: two rows, table_verified, committed=true, no trigger disabled.
  Geometry, nonspatial data and retained catalog verified after commit.
  Evidence: artifacts/mereni/gis_apply_qgis_sekcni_vrata_20261012_approved.jsonl.
- Geometry progress 49/66. Next qgis."SPALINOVÉ CESTY" read-only preflight
  passed at 07:47:36: four rows, already_restored=false, no trigger to disable.
  Next apply unapproved; scheduler remains stopped and fresh verified backup
  production_before_gis_20261012_051912.manifest.json remains available.

### 2026-10-12 - Forty-eighth geometry batch committed and verified

- Separately approved qgis."RYCHLOBĚŽNÉ ROLETY" apply completed at 07:46:49
  Europe/Prague: two rows, table_verified, committed=true, no trigger disabled.
  Geometry, nonspatial data and retained catalog verified after commit.
  Evidence: artifacts/mereni/gis_apply_qgis_rychlobezne_rolety_20261012_approved.jsonl.
- Geometry progress 48/66. Next qgis."SEKČNÍ VRATA" read-only preflight
  passed at 07:46:54: two rows, already_restored=false, no trigger to disable.
  Next apply unapproved; scheduler remains stopped and fresh verified backup
  production_before_gis_20261012_051912.manifest.json remains available.

### 2026-10-12 - Forty-seventh geometry batch committed and verified

- Separately approved qgis."ROZVODOVÉ SKŘÍNĚ" apply completed at 07:46:14
  Europe/Prague: four rows, table_verified, committed=true, no trigger disabled.
  Geometry, nonspatial data and retained catalog verified after commit.
  Evidence: artifacts/mereni/gis_apply_qgis_rozvodove_skrine_20261012_approved.jsonl.
- Geometry progress 47/66. Next qgis."RYCHLOBĚŽNÉ ROLETY" read-only preflight
  passed at 07:46:18: two rows, already_restored=false, no trigger to disable.
  Next apply unapproved; scheduler remains stopped and fresh verified backup
  production_before_gis_20261012_051912.manifest.json remains available.

### 2026-10-12 - Forty-sixth geometry batch committed and verified

- Separately approved qgis."RADIÁTORY" apply completed at 07:45:29
  Europe/Prague: 39 rows, table_verified, committed=true, no trigger disabled.
  Geometry, nonspatial data and retained catalog verified after commit.
  Evidence: artifacts/mereni/gis_apply_qgis_radiatory_20261012_approved.jsonl.
- Geometry progress 46/66. Next qgis."ROZVODOVÉ SKŘÍNĚ" read-only preflight
  passed at 07:45:33: four rows, already_restored=false, no trigger to disable.
  Next apply unapproved; scheduler remains stopped and fresh verified backup
  production_before_gis_20261012_051912.manifest.json remains available.

### 2026-10-12 - Forty-fifth geometry batch committed and verified

- Separately approved qgis.RACKY apply completed at 07:44:47 Europe/Prague:
  three rows, table_verified, committed=true, no trigger disabled. Geometry,
  nonspatial data and retained catalog verified after commit.
  Evidence: artifacts/mereni/gis_apply_qgis_racky_20261012_approved.jsonl.
- Geometry progress 45/66. Next qgis."RADIÁTORY" read-only preflight passed
  at 07:44:52: 39 rows, already_restored=false, no trigger to disable.
  Next apply unapproved; scheduler remains stopped and fresh verified backup
  production_before_gis_20261012_051912.manifest.json remains available.

### 2026-10-12 - Forty-fourth geometry batch committed and verified

- Separately approved qgis."PRONÁJEM" apply completed at 07:44:10
  Europe/Prague: 113 rows, table_verified, committed=true, no trigger disabled.
  Geometry, nonspatial data and retained catalog verified after commit.
  Evidence: artifacts/mereni/gis_apply_qgis_pronajem_20261012_approved.jsonl.
- Geometry progress 44/66. Next qgis.RACKY read-only preflight passed at
  07:44:15: three rows, already_restored=false, no trigger to disable.
  Next apply unapproved; scheduler remains stopped and fresh verified backup
  production_before_gis_20261012_051912.manifest.json remains available.

### 2026-10-12 - Forty-third geometry batch committed and verified

- Separately approved qgis."PLYNOVÁ ZAŘÍZENÍ" apply completed at 07:43:18
  Europe/Prague: six rows, table_verified, committed=true, no trigger disabled.
  Geometry, nonspatial data and retained catalog verified after commit.
  Evidence: artifacts/mereni/gis_apply_qgis_plynova_zarizeni_20261012_approved.jsonl.
- Geometry progress 43/66. Next qgis."PRONÁJEM" read-only preflight passed
  at 07:43:22: 113 rows, already_restored=false, no trigger to disable.
  Next apply unapproved; scheduler remains stopped and fresh verified backup
  production_before_gis_20261012_051912.manifest.json remains available.

### 2026-10-12 - Forty-second geometry batch committed and verified

- Separately approved qgis."OPTICKÉ VANY" apply completed at 07:42:42
  Europe/Prague: five rows, table_verified, committed=true, no trigger disabled.
  Geometry, nonspatial data and retained catalog verified after commit.
  Evidence: artifacts/mereni/gis_apply_qgis_opticke_vany_20261012_approved.jsonl.
- Geometry progress 42/66. Next qgis."PLYNOVÁ ZAŘÍZENÍ" read-only preflight
  passed at 07:42:46: six rows, already_restored=false, no trigger to disable.
  Next apply unapproved; scheduler remains stopped and fresh verified backup
  production_before_gis_20261012_051912.manifest.json remains available.

### 2026-10-12 - Forty-first geometry batch committed and verified

- Separately approved qgis."MÍSTNOSTI" apply completed at 07:41:41
  Europe/Prague: 113 rows, table_verified, committed=true, no trigger disabled.
  Geometry, nonspatial data and retained catalog verified after commit.
  Evidence: artifacts/mereni/gis_apply_qgis_mistnosti_20261012_approved.jsonl.
- Geometry progress 41/66. Next qgis."OPTICKÉ VANY" read-only preflight
  passed at 07:41:45: five rows, already_restored=false, no trigger to disable.
  Next apply unapproved; scheduler remains stopped and fresh verified backup
  production_before_gis_20261012_051912.manifest.json remains available.

### 2026-10-12 - Fortieth geometry batch committed and verified

- Separately approved qgis."MAR SKŘÍNĚ" apply completed at 07:40:45
  Europe/Prague: two rows, table_verified, committed=true, no trigger disabled.
  Geometry, nonspatial data and retained catalog verified after commit.
  Evidence: artifacts/mereni/gis_apply_qgis_mar_skrine_20261012_approved.jsonl.
- Geometry progress 40/66. Next qgis."MÍSTNOSTI" read-only preflight passed
  at 07:40:49: 113 rows, already_restored=false, no trigger to disable.
  Next apply unapproved; scheduler remains stopped and fresh verified backup
  production_before_gis_20261012_051912.manifest.json remains available.

### 2026-10-12 - Thirty-ninth geometry batch committed and verified

- Separately approved qgis."MAR CPU a převodníky" apply completed at
  07:40:01 Europe/Prague: empty table geometry column restored, table_verified,
  committed=true, no trigger disabled. Column, nonspatial data and retained
  catalog verified after commit.
  Evidence: artifacts/mereni/gis_apply_qgis_mar_cpu_20261012_approved.jsonl.
- Geometry progress 39/66. Next qgis."MAR SKŘÍNĚ" read-only preflight passed
  at 07:40:05: two rows, already_restored=false, no trigger to disable.
  Next apply unapproved; scheduler remains stopped and fresh verified backup
  production_before_gis_20261012_051912.manifest.json remains available.

### 2026-10-12 - Thirty-eighth geometry batch committed and verified

- Separately approved qgis.KLIMATIZACE apply completed at 07:39:20
  Europe/Prague: two rows, table_verified, committed=true, no trigger disabled.
  Geometry, nonspatial data and retained catalog verified after commit.
  Evidence: artifacts/mereni/gis_apply_qgis_klimatizace_20261012_approved.jsonl.
- Geometry progress 38/66. Next qgis."MAR CPU a převodníky" read-only
  preflight passed at 07:39:24: empty table, already_restored=false, no trigger
  to disable. Next apply adds the missing geometry column only and is unapproved.
  Scheduler remains stopped; fresh verified backup
  production_before_gis_20261012_051912.manifest.json remains available.

### 2026-10-12 - Thirty-seventh geometry batch committed and verified

- Separately approved qgis.KAMERY apply completed at 07:38:46 Europe/Prague:
  45 rows, table_verified, committed=true, no trigger disabled. Geometry,
  nonspatial data and retained catalog verified after commit.
  Evidence: artifacts/mereni/gis_apply_qgis_kamery_20261012_approved.jsonl.
- Geometry progress 37/66. Next qgis.KLIMATIZACE read-only preflight passed
  at 07:38:50: two rows, already_restored=false, no trigger to disable.
  Next apply unapproved; scheduler remains stopped and fresh verified backup
  production_before_gis_20261012_051912.manifest.json remains available.

### 2026-10-12 - Thirty-sixth geometry batch committed and verified

- Separately approved qgis.HYDRANTY apply completed at 07:38:06 Europe/Prague:
  ten rows, table_verified, committed=true, no trigger disabled. Geometry,
  nonspatial data and retained catalog verified after commit.
  Evidence: artifacts/mereni/gis_apply_qgis_hydranty_20261012_approved.jsonl.
- Geometry progress 36/66. Next qgis.KAMERY read-only preflight passed at
  07:38:12: 45 rows, already_restored=false, no trigger to disable. Next apply
  unapproved; scheduler remains stopped and fresh verified backup
  production_before_gis_20261012_051912.manifest.json remains available.

### 2026-10-12 - Thirty-fifth geometry batch committed and verified

- Separately approved qgis."HRANICE PBŘ" apply completed at 07:37:26
  Europe/Prague: five rows, table_verified, committed=true, no trigger disabled.
  Geometry, nonspatial data and retained catalog verified after commit.
  Evidence: artifacts/mereni/gis_apply_qgis_hranice_pbr_20261012_approved.jsonl.
- Geometry progress 35/66. Next qgis.HYDRANTY read-only preflight passed at
  07:37:30: ten rows, already_restored=false, no trigger to disable. Next apply
  unapproved; scheduler remains stopped and fresh verified backup
  production_before_gis_20261012_051912.manifest.json remains available.

### 2026-10-12 - Thirty-fourth geometry batch committed and verified

- Separately approved qgis."HASÍCÍ PŘÍSTROJE" apply completed at 07:36:46
  Europe/Prague: 52 rows, table_verified, committed=true, no trigger disabled.
  Geometry, nonspatial data and retained catalog verified after commit.
  Evidence: artifacts/mereni/gis_apply_qgis_hasici_pristroje_20261012_approved.jsonl.
- Geometry progress 34/66. Next qgis."HRANICE PBŘ" read-only preflight
  passed at 07:36:50: five rows, already_restored=false, no trigger to disable.
  Next apply unapproved; scheduler remains stopped and fresh verified backup
  production_before_gis_20261012_051912.manifest.json remains available.

### 2026-10-12 - Thirty-third geometry batch committed and verified

- Separately approved qgis."DVEŘE" apply completed at 07:34:50 Europe/Prague:
  one row, table_verified, committed=true, no trigger disabled. Geometry,
  nonspatial data and retained catalog verified after commit.
  Evidence: artifacts/mereni/gis_apply_qgis_dvere_20261012_approved.jsonl.
- Geometry progress 33/66. Next qgis."HASÍCÍ PŘÍSTROJE" read-only preflight
  passed at 07:34:54: 52 rows, already_restored=false, no trigger to disable.
  Next apply unapproved; scheduler remains stopped and fresh verified backup
  production_before_gis_20261012_051912.manifest.json remains available.

### 2026-10-12 - Thirty-second geometry batch committed and verified

- Separately approved qgis.BUDOVY apply completed at 07:34:00 Europe/Prague:
  31 rows, table_verified, committed=true, no trigger disabled. Geometry,
  nonspatial data and retained catalog verified after commit.
  Evidence: artifacts/mereni/gis_apply_qgis_budovy_20261012_approved.jsonl.
- Geometry progress 32/66. Next qgis."DVEŘE" read-only preflight passed at
  07:34:05: one row, already_restored=false, no trigger to disable. Next apply
  unapproved; scheduler remains stopped and fresh verified backup
  production_before_gis_20261012_051912.manifest.json remains available.

### 2026-10-12 - Thirty-first geometry batch committed and verified

- Separately approved evidence.vodovodni_uzly apply completed at 07:33:21
  Europe/Prague: 307 rows, table_verified, committed=true, no trigger disabled.
  Geometry, nonspatial data and retained catalog verified after commit.
  Evidence: artifacts/mereni/gis_apply_vodovodni_uzly_20261012_approved.jsonl.
- Geometry progress 31/66. Next qgis.BUDOVY read-only preflight passed at
  07:33:25: 31 rows, already_restored=false, no trigger to disable. This is
  recovery of existing qgis data before later retirement, not a new dependency.
  Next apply unapproved; scheduler remains stopped and fresh verified backup
  production_before_gis_20261012_051912.manifest.json remains available.

### 2026-10-12 - Thirtieth geometry batch committed and verified

- Separately approved evidence."vodovod SČVK" apply completed at 07:32:36
  Europe/Prague: 1052 rows, table_verified, committed=true, no trigger disabled.
  Geometry, nonspatial data and retained catalog verified after commit.
  Evidence: artifacts/mereni/gis_apply_vodovod_scvk_20261012_approved.jsonl.
- Geometry progress 30/66. Next evidence.vodovodni_uzly read-only preflight
  passed at 07:32:41: 307 rows, already_restored=false, no trigger to disable.
  Next apply unapproved; scheduler remains stopped and fresh verified backup
  production_before_gis_20261012_051912.manifest.json remains available.

### 2026-10-12 - Twenty-ninth geometry batch committed and verified

- Separately approved evidence.topeni_uzly apply completed at 07:28:15
  Europe/Prague: 232 rows, table_verified, committed=true, no trigger disabled.
  Geometry, nonspatial data and retained catalog verified after commit.
  Evidence: artifacts/mereni/gis_apply_topeni_uzly_20261012_approved.jsonl.
- Geometry progress 29/66. Next evidence."vodovod SČVK" read-only preflight
  passed at 07:28:18: 1052 rows, already_restored=false, no trigger to disable.
  Next apply unapproved; scheduler remains stopped and fresh verified backup
  production_before_gis_20261012_051912.manifest.json remains available.

### 2026-10-12 - Twenty-eighth geometry batch committed and verified

- Separately approved evidence.topeni_potrubi apply completed at 07:27:32
  Europe/Prague: 230 rows, table_verified, committed=true, no trigger disabled.
  Geometry, nonspatial data and retained catalog verified after commit.
  Evidence: artifacts/mereni/gis_apply_topeni_potrubi_20261012_approved.jsonl.
- Geometry progress 28/66. Next evidence.topeni_uzly read-only preflight
  passed at 07:27:37: 232 rows, already_restored=false, no trigger to disable.
  Next apply unapproved; scheduler remains stopped and fresh verified backup
  production_before_gis_20261012_051912.manifest.json remains available.

### 2026-10-12 - Twenty-seventh geometry batch committed and verified

- Separately approved evidence."plynovod GASNET" apply completed at
  07:26:49 Europe/Prague: 79 rows, table_verified, committed=true, no trigger
  disabled. Geometry, nonspatial data and retained catalog verified after commit.
  Evidence: artifacts/mereni/gis_apply_plynovod_gasnet_20261012_approved.jsonl.
- Geometry progress 27/66. Next evidence.topeni_potrubi read-only preflight
  passed at 07:26:53: 230 rows, already_restored=false, no trigger to disable.
  Next apply unapproved; scheduler remains stopped and fresh verified backup
  production_before_gis_20261012_051912.manifest.json remains available.

### 2026-10-12 - Twenty-sixth geometry batch committed and verified

- Separately approved evidence.plynovod apply completed at 07:26:11
  Europe/Prague: seventeen rows, table_verified, committed=true, no trigger
  disabled. Geometry, nonspatial data and retained catalog verified after commit.
  Evidence: artifacts/mereni/gis_apply_plynovod_20261012_approved.jsonl.
- Geometry progress 26/66. Next evidence."plynovod GASNET" read-only
  preflight passed at 07:26:16: seventy-nine rows, already_restored=false,
  no trigger to disable. Next apply unapproved; scheduler remains stopped and
  fresh verified production_before_gis_20261012_051912.manifest.json retained.

### 2026-10-12 - Twenty-fifth geometry batch committed and verified

- Separately approved evidence."ZÁVORY" apply completed at 07:25:23
  Europe/Prague: five rows, table_verified, committed=true, no trigger disabled.
  Geometry, nonspatial data and retained catalog verified after commit.
  Evidence: artifacts/mereni/gis_apply_zavory_20261012_approved.jsonl.
- Geometry progress 25/66. Next evidence.plynovod read-only preflight passed
  at 07:25:27: seventeen rows, already_restored=false, no trigger to disable.
  Next apply unapproved; scheduler remains stopped and fresh verified backup
  production_before_gis_20261012_051912.manifest.json remains available.

### 2026-10-12 - Twenty-fourth geometry batch committed and verified

- Separately approved evidence."ZDVIHACÍ PLOŠINY" apply completed at
  07:24:35 Europe/Prague: one row, table_verified, committed=true, no trigger
  disabled. Geometry, nonspatial data and retained catalog verified after commit.
  Evidence: artifacts/mereni/gis_apply_zdvihaci_plosiny_20261012_approved.jsonl.
- Geometry progress 24/66. Next evidence."ZÁVORY" read-only preflight passed
  at 07:24:39: five rows, already_restored=false, no trigger to disable.
  Next apply unapproved; scheduler remains stopped and fresh verified backup
  production_before_gis_20261012_051912.manifest.json remains available.

### 2026-10-12 - Twenty-third geometry batch committed and verified

- Separately approved evidence."VÝTAHY" apply completed at 07:23:36
  Europe/Prague: two rows, table_verified, committed=true, no trigger disabled.
  Geometry, nonspatial data and retained catalog verified after commit.
  Evidence: artifacts/mereni/gis_apply_vytahy_20261012_approved.jsonl.
- Geometry progress 23/66. Next evidence."ZDVIHACÍ PLOŠINY" read-only
  preflight passed at 07:23:40: one row, already_restored=false, no trigger
  to disable. Next apply unapproved; scheduler remains stopped and the fresh
  verified production_before_gis_20261012_051912.manifest.json is retained.

### 2026-10-12 - Twenty-second geometry batch committed and verified

- Separately approved evidence.VZT apply completed at 07:22:16 Europe/Prague:
  one row, table_verified, committed=true, no trigger disabled. The helper
  verified geometry, nonspatial data and retained catalog after commit.
  Evidence: artifacts/mereni/gis_apply_vzt_20261012_approved.jsonl.
- Geometry progress 22/66. Next evidence."VÝTAHY" read-only preflight passed
  at 07:22:23: two rows, already_restored=false, no trigger to disable.
  Next apply unapproved; scheduler remains stopped and fresh verified
  production_before_gis_20261012_051912.manifest.json remains backup baseline.

### 2026-10-12 - Fresh GIS backup verified after scheduler stop

- User separately approved the fresh production backup. Elevated helper used
  ordinary DB credentials; completed at 07:19:47 Europe/Prague. Archive size
  342444593 bytes; owners/ACL/comments/sequences retained and full archive
  decode passed. Independent file-size/SHA-256 check matched the manifest.
  Private manifest: %LOCALAPPDATA%/monitorovaci_platforma/recovery/
  gis_recovery_final_20261009/production_before_gis_20261012_051912.manifest.json.
  Sanitized result: artifacts/mereni/gis_backup_result_20261012_approved.jsonl.
- evidence.VZT preflight repeated at 07:19:56: table_verified, one row,
  already_restored=false, no trigger to disable, committed=false. Geometry
  progress remains 21/66; VZT apply awaits separate approval including
  automatic ADD COLUMN/UPDATE locks. Scheduler remains stopped; no restore
  has been executed in this session.

### 2026-10-12 - GIS recovery resumed; scheduler stopped

- User explicitly approved scheduler-only stop and continuation of GIS recovery.
  Elevated helper completed at 07:18:03 Europe/Prague: stopped=true,
  restarted=false, scheduler tree 7508/18180 stopped; API 4316,
  dashboard 6140 and Caddy 12180 listener owners retained.
  Evidence: artifacts/mereni/gis_scheduler_only_stop_20261012_051803_191.json.
- Geometry progress remains 21/66. Fresh read-only evidence.VZT preflight
  passed at 07:14:30: one row, already_restored=false, no trigger to disable.
- Backup preflight passed after stop: ordinary-account read access, private
  directory ACL and PostgreSQL clients verified. Fresh backup not yet taken;
  separate backup approval and per-table apply approval pending. HOST remains
  running; no production DB writes, client termination or connection gate.

### 2026-10-09 - GIS recovery scope superseded by user

- USER PAUSED RECOVERY after 21/66 verified committed geometry tables.
  On explicit request, scheduler-only start succeeded through Windows UAC
  at 12:57:54 Europe/Prague; fresh heartbeat, one scheduler tree, retained
  API/dashboard/Caddy verified. No host/station restart. Start evidence:
  artifacts/mereni/gis_scheduler_start_20261009_105754_353.json.
  Next table evidence.VZT is preflight-only, apply unapproved. Before resuming:
  fresh audit, newly approved scheduler stop/evidence and fresh backup; old stop
  evidence is invalid after runtime start. Concise authoritative handoff:
  ../plans/database/GIS_RECOVERY_HANDOFF_2026-10-09.md.

- Twenty-first approved geometry batch completed: evidence."TLAKOVÉ NÁDOBY"
  at 12:55:28 Europe/Prague, 2 rows, table_verified, committed=true,
  no trigger disabled. Geometry progress: 21/66 tables. Next read-only preflight
  evidence.VZT passed at 12:55:43 (1 geometry, existing trigger needs no disable);
  twenty-second apply unapproved.

- Twentieth approved geometry batch completed: evidence.SWITCHE at 12:54:43
  Europe/Prague, empty table geom restored, table_verified, committed=true,
  no trigger disabled. Geometry progress: 20/66 tables. Next read-only preflight
  evidence."TLAKOVÉ NÁDOBY" passed at 12:54:56 (2 geometries, no triggers);
  twenty-first apply unapproved.

- Nineteenth approved geometry batch completed: evidence."SPALINOVÉ CESTY"
  at 12:53:55 Europe/Prague, 7 rows, table_verified, committed=true,
  no trigger disabled. Geometry progress: 19/66 tables. Next read-only preflight
  evidence.SWITCHE passed at 12:54:10 (empty table, existing trigger needs
  no disable); twentieth apply unapproved.

- Eighteenth approved geometry batch completed: evidence."SEKČNÍ VRATA"
  at 12:53:14 Europe/Prague, 2 rows, table_verified, committed=true,
  no trigger disabled. Geometry progress: 18/66 tables. Next read-only preflight
  evidence."SPALINOVÉ CESTY" passed at 12:53:28 (7 CurvePolygon geometries,
  SRID 3857, no triggers); nineteenth apply unapproved.

- Seventeenth approved geometry batch completed: evidence."RYCHLOBĚŽNÉ ROLETY"
  at 12:52:29 Europe/Prague, 2 rows, table_verified, committed=true,
  no trigger disabled. Geometry progress: 17/66 tables. Next read-only preflight
  evidence."SEKČNÍ VRATA" passed at 12:52:44 (2 geometries, no triggers);
  eighteenth apply unapproved.

- Sixteenth approved geometry batch completed: evidence."ROZVODOVÉ SKŘÍNĚ"
  at 12:51:42 Europe/Prague, 6 rows, table_verified, committed=true,
  no trigger disabled. Direct agent apply refused before DB access because
  Windows identity inspection remains non-elevated despite unrestricted tool
  access; user completed elevated apply. Geometry progress: 16/66 tables.
  Next read-only preflight evidence."RYCHLOBĚŽNÉ ROLETY" passed at 12:51:57
  (2 geometries, no triggers); seventeenth apply unapproved.

- Fifteenth approved geometry batch completed: evidence."RADIÁTORY" at 12:49:03
  Europe/Prague, 40 rows, table_verified, committed=true, no trigger disabled.
  Geometry progress: 15/66 tables. Next read-only preflight
  evidence."ROZVODOVÉ SKŘÍNĚ" passed at 12:49:21 (6 geometries, no triggers);
  sixteenth apply unapproved.

- Fourteenth approved geometry batch completed: evidence.RACKY at 12:48:15
  Europe/Prague, 25 rows, table_verified, committed=true, no trigger disabled.
  Geometry progress: 14/66 tables. Next read-only preflight evidence."RADIÁTORY"
  passed at 12:48:30 (40 geometries, two existing triggers, none to disable);
  fifteenth apply unapproved.

- Thirteenth approved geometry batch completed: evidence."PLYNOVÁ ZAŘÍZENÍ"
  at 12:47:12 Europe/Prague, 9 rows, table_verified, committed=true,
  no trigger disabled. Geometry progress: 13/66 tables. Next read-only preflight
  evidence.RACKY passed at 12:47:38 (25 geometries, three existing triggers,
  none to disable); fourteenth apply unapproved.

- Twelfth approved geometry batch completed: evidence."OPTICKÉ VANY" at 12:46:13
  Europe/Prague, 5 rows, table_verified, committed=true, no trigger disabled.
  Geometry progress: 12/66 tables. Next read-only preflight
  evidence."PLYNOVÁ ZAŘÍZENÍ" passed at 12:46:32 (9 geometries, two existing
  triggers, none to disable); thirteenth apply unapproved.

- Eleventh approved geometry batch completed: evidence."MÍSTNOSTI" at 12:45:19
  Europe/Prague, 114 rows, table_verified, committed=true, no trigger disabled.
  Geometry progress: 11/66 tables. Next read-only preflight evidence."OPTICKÉ VANY"
  passed at 12:45:35 (5 geometries, existing trigger needs no disable);
  twelfth apply unapproved.

- Tenth approved geometry batch completed: evidence."MAR SKŘÍNĚ" at 12:44:28
  Europe/Prague, 2 rows, table_verified, committed=true, no trigger disabled.
  Geometry progress: 10/66 tables. Next read-only preflight evidence."MÍSTNOSTI"
  passed at 12:44:44 (114 geometries, no triggers); eleventh apply unapproved.

- Ninth approved geometry batch completed: evidence."MAR CPU a převodníky"
  at 12:43:13 Europe/Prague, empty table geom restored, table_verified,
  committed=true, no trigger disabled. Geometry progress: 9/66 tables.
  Next read-only preflight evidence."MAR SKŘÍNĚ" passed at 12:43:27
  (2 geometries, no triggers); tenth apply unapproved.

- Eighth approved geometry batch completed: evidence.KLIMATIZACE at 12:42:19
  Europe/Prague, 2 rows, table_verified, committed=true, no trigger disabled.
  Geometry progress: 8/66 tables. Next read-only preflight
  evidence."MAR CPU a převodníky" passed at 12:42:33 (empty table, existing
  trigger needs no disable); ninth apply unapproved.

- Seventh approved geometry batch completed: evidence.KAMERY at 12:41:27
  Europe/Prague, 48 rows, table_verified, committed=true, no trigger disabled.
  Geometry progress: 7/66 tables. Next read-only preflight evidence.KLIMATIZACE
  passed at 12:41:42 (2 geometries, no triggers); eighth apply unapproved.

- Sixth approved geometry batch completed: evidence.HYDRANTY at 12:40:32
  Europe/Prague, 10 rows, table_verified, committed=true, no trigger disabled.
  Geometry progress: 6/66 tables. Next read-only preflight evidence.KAMERY
  passed at 12:40:52 (48 geometries, no triggers); seventh apply unapproved.

- Fifth approved geometry batch: user supplied truncated committed=true result
  at 12:39:35 Europe/Prague. Independent read-only check at 12:39:53 confirmed
  evidence."HRANICE PBŘ" already_restored=true, table_verified, 5 rows.
  Geometry progress: 5/66 tables. Next preflight evidence.HYDRANTY passed
  (10 geometries, one existing trigger, none to disable). Sixth apply unapproved.

- Fourth approved geometry batch completed: evidence."HASÍCÍ PŘÍSTROJE"
  at 12:38:39 Europe/Prague, 53 rows, committed=true, table_verified,
  no trigger disabled. Geometry progress: 4/66 tables. Next read-only preflight
  evidence."HRANICE PBŘ" passed at 12:38:54 (5 geometries, no triggers);
  fifth apply remains unapproved.

- Third approved production geometry batch completed: evidence."ELEKTRICKÉ KOTLE"
  at 12:37:36 Europe/Prague, empty table geom column restored, committed=true,
  table_verified, no trigger disabled. Geometry progress: 3/66 tables.
  Next read-only preflight evidence."HASÍCÍ PŘÍSTROJE" passed at 12:37:52
  (53 geometries, no triggers); fourth apply remains unapproved.

- Second approved production geometry batch completed: user apply
  evidence."DVEŘE" at 12:36:27 Europe/Prague, 41 rows, committed=true and
  table_verified, no trigger disabled. Geometry progress: 2/66 tables.
  Next read-only preflight evidence."ELEKTRICKÉ KOTLE" passed at 12:36:47:
  empty unkeyed table, restore column only; existing trigger needs no disable.
  Next apply remains unapproved.

- First separately approved production geometry batch completed: user apply
  evidence.BUDOVY at 12:35:13 Europe/Prague, 30 rows, committed=true and verified,
  no trigger disabled. Initial attempt refused before DB access because provided
  uppercase plan hash was compared with lowercase digest; corrected CLI argument.
  Next read-only preflight evidence.DVERE (actual name DVEŘE), 41 rows, passed
  at 12:35:32; next apply remains unapproved. Geometry progress: 1/66 tables.

- User approved and executed fresh ordinary-account production backup after
  scheduler stop. Verified at 12:31:52 Europe/Prague: full archive decode,
  retained owners/ACL/sequences, size 337552666 bytes. Agent independently checked
  manifest, file size and SHA-256 match. Private manifest is
  %LOCALAPPDATA%/monitorovaci_platforma/recovery/gis_recovery_final_20261009/production_before_gis_20261009_103118.manifest.json.
  First-batch read-only preflight at 12:32:38 passed evidence.BUDOVY (30 rows,
  no triggers to disable). No geometry apply performed; batch approval pending.

- Elevated verification at 12:29:36 Europe/Prague confirmed scheduler absent,
  retained listeners unchanged and no station reboot since stop attempt.
  Valid stop evidence: artifacts/mereni/gis_scheduler_only_stop_verified_20261009_102936_373.json
  (stopped=true, restarted=false). Scheduler-only stop is complete; fresh backup
  and production apply remain unperformed and require separate approval.

- User explicitly approved scheduler-only stop. Elevated attempt at 12:27:18
  stopped wrapper 1372 but failed at a Get-Process/Wait-Process exit race;
  evidence truthfully remains stopped=false. Read-only 12:27:55 check found
  both 1372/4352 absent and retained listener PIDs 4316/6140/12180 unchanged.
  Full Python identity inspection needs elevation. Fixed the wait race and
  prepared verify_gis_scheduler_stop.ps1 to confirm absence/listeners/no reboot
  and write new evidence without any process control; syntax checks passed.
  Do not use failed evidence for backup. Elevated verification still pending.

- Scheduler-only dry-run rejected a normal heartbeat age: prepared guard used
  120 seconds although runtime sleeps 300 seconds. Guard now reads the source
  interval and allows 30 seconds jitter (currently 330 seconds), failing closed
  if the source interval is unreadable or exceeds 300 seconds. PowerShell syntax
  and eight synthetic freshness/active-job/next-run checks passed. Latest observed
  station boot was 12:06:12; a fresh elevated dry-run is still required. No stop
  or production DB write performed for this correction.

- Explicit approval obtained for local backup/dependency scripts and tests only.
  Prepared backup_gis_production.py (default preflight, private full-owner/ACL
  dump and verified manifest after separately approved scheduler stop) and
  restore_in_place_gis_objects.py (one object, no overwrite, all geom prerequisite).
  Geometry helper now shares stop/backup guards and binds backup to hashed
  HOST/PGPORT/PGDATABASE. 21 tests and both live read-only preflights passed.
- Synthetic rollback-only rehearsal schema proved GiST/trigger/view creation,
  effective view ACL and unchanged rows; original catalog preserved. Evidence:
  artifacts/mereni/gis_in_place_objects_integration_20261009_095024.json.
  No new production dump or production writes/stop performed.
- User elevated scheduler-only dry-run succeeded at 11:22:49 Europe/Prague
  (2148/876 scheduler tree, retained listeners). Subsequent OS boot at 11:25:27
  invalidated those PIDs; 11:51 read-only check found running idle scheduler
  and new listener PIDs. Repeat elevated dry-run before stop; do not reuse PIDs.

- User subsequently approved temporary disable/restore of exactly four reviewed
  triggers during table filling; scheduler stop and production apply still need
  separate approval. No production trigger disabled in preparation.
- Prepared restore_in_place_geometry.py (one-table geom apply, default read-only,
  reviewed-plan hash + fresh verified backup + scheduler-stop evidence gates).
  All 66 table preflights passed, including empty unkeyed ELEKTRICKE KOTLE.
  13 local guard tests passed. Synthetic temp-only rehearsal test proved exact
  geom/nonspatial output and trigger restore, plus rollback after failure just
  before trigger enable; original rehearsal catalog preserved. Evidence:
  artifacts/mereni/gis_in_place_temporary_integration_20261009_091457.json and
  gis_in_place_executor_preflight_2026_10_09.json.
- New stop_gis_scheduler.ps1 defaults to dry-run and retains API/dashboard/Caddy.
  Syntax/non-elevated/missing-confirmation rejection verified; user elevated
  identity dry-run subsequently passed, but requires repeat after station boot.
  No production stop/apply performed. Fresh backup and individual batch approvals
  still required before the prepared apply commands can run.

- Subsequent production MSSQL script executed by user; app-account verification
  at 10:53 Europe/Prague passed ogr_fdw/mssql, original definitions/owners/server
  options and all five foreign reads (110/14/3/30/64 rows), with no blockers.
- New read-only batch planner scripts/database/plan_in_place_gis_recovery.py
  passed live 66-table preflight at 10:57. Aggregate evidence:
  artifacts/mereni/gis_in_place_batches_2026_10_09.json. No geometry/PK values saved.
  63 tables have no existing user trigger fired by geom-only UPDATE; three
  sensitive tables have four triggers: gas pipes/nodes and water pipes.
  Water set_nodes rewrites start/end node IDs; gas triggers recompute networks.
  Selective transactional trigger disable/restore was subsequently approved;
  production execution remains pending separate batch approval.
  Execution helper and isolated proofs subsequently prepared; actual stop/apply pending.

- User approved saving revised plan: restore in place into original PGDATABASE.
  HOST stays running; no host process stop, explicit protection locks,
  connection gate, client termination or database replacement.
- Only application scheduler may stop after separate explicit approval;
  user states it is the sole writer. API/dashboard/Caddy remain running.
  Ask before each operational intervention, including production writes/restart.
- Necessary automatic DDL/DML locks require explanation and agreement before
  migration; literally lock-free ADD COLUMN is impossible. No stop/restore now.
- Controlling plan: ../plans/database/GIS_IN_PLACE_RECOVERY_PLAN_2026-10-09.md.
  Previous production runbook/stop plan are historical; do not run their helpers.
- Historical disclosure: 2026-10-08 sequence repairs used temporary table writer
  locks released at transaction end. GIS gate/client termination was prepared
  only; superuser bootstrap targeted final candidate, not production.
- Read-only check 2026-10-09 09:31:58 Europe/Prague: no other DB locks or blocked
  sessions, connections enabled, connection limit -1. This is a point-in-time check.

### 2026-10-09 - Controlled production GIS recovery preparation

- User authorized controlled recovery; dashboard map/filter validation deferred
  until production restoration. No further approval gate inferred for preparation.
- Current SELECT-only preflight: app role owns evidence/qgis and remaining
  app relations/functions, not production DB or mssql/postgis schemas; no
  superuser/DB-owner membership. Windows Python command lines inaccessible,
  so stop targets cannot safely be inferred from the 12 raw Python PIDs.
- Prepared empty gis_recovery_final_20261009 with matching locale/search_path,
  PUBLIC CONNECT revoked. Production writers still running; no final dump,
  freeze, restore or cutover performed. Protected bootstrap SQL under local
  external recovery/gis_recovery_final_20261009; superuser execution pending.
- Helper: scripts/database/prepare_gis_final_database.py. Runbook:
  ../plans/database/GIS_PRODUCTION_RECOVERY_RUNBOOK_2026-10-09.md.
  Preserve full final ownership/ACL and repaired/current sequences; keep old
  production DB as rollback. Superuser DB and elevated Windows steps required.
- User clarification 2026-10-09: final DB must retain original PGDATABASE
  name and integrations; process startup is Windows boot, recovery restart
  must use full station reboot rather than individual manual launchers.
  Prior stop is not proof of current Windows process visibility/permissions.
- PGSUPUSER/PGSUPUSERPSW now supplied in private .env for necessary admin
  steps only; keep USER/PASSWORD for ordinary application/migration work.
  READ ONLY admin login test rejected password_authentication_failed;
  no privileged DB mutations, process stop or reboot performed. Ordinary
  final-candidate connection works; bootstrap remains pending corrected access.
- Subsequent corrected superuser login verified; authorized bootstrap completed
  2026-10-09 only in gis_recovery_final_20261009. PostGIS 3.6.1/postgis and
  ogr_fdw 1.1/mssql plus ordinary-role permissions/type resolution passed.
  Candidate still has no app relations, no final frozen snapshot captured.
  Evidence: artifacts/mereni/gis_final_bootstrap_20261009_062039.json.
  Production/processes untouched. Next: concrete stop/freeze and final
  owner/ACL-preserving dump/restore/cutover preparation before downtime.
- 2026-10-09 stop preparation only: API_dashboard_caddy Ready/enabled with
  one BootTrigger/last result 0; no matching runtime Windows service or
  second startup launcher. Fresh scheduler idle, 11 source clients idle,
  zero write locks/subscriptions/prepared transactions; manual QGIS/pgAdmin
  connections still present. Tool and IDE terminal both lack elevation.
  Prepared inspect_gis_shutdown.ps1 and stop_gis_application.ps1 (default
  dry-run, elevated identity checks, no restart). Syntax and non-elevated
  refusal verified; elevated dry-run pending. Caddy intentionally retained.
  Private freeze/revert SQL uses connection limit 0 plus targeted idle-client
  termination after app stop; superuser/background-worker exceptions require
  separate checks. No task/process/DB parameter changed. Plan:
  ../plans/database/GIS_PRODUCTION_STOP_PLAN_2026-10-09.md.

### 2026-10-08 - Production sequence repair before GIS recovery

- User prioritized production recovery. Repaired 40 sequence discrepancies
  across monitoring, SCVK source, and web-search results under table writer
  locks, advancing sequences only. All 57 audited sequences then passed.
- Repair changed no application rows or GIS objects. Scheduler remains
  running; the regular quarter-hour job completed successfully on 2026-10-08
  at 15:16:32 Europe/Prague. Post-cycle audit again passed all 57 sequences.
- Details and evidence: `archive/2026-10-08_production_sequence_repair.md`.
- Helper: `scripts/database/repair_monitoring_sequences.py`; default audit,
  explicit `--apply`. Production verification is complete; GIS recovery can
  resume separately, preserving the current production sequence state.

### 2026-10-08 - Live/PGREPAIRDB GIS comparison and proposed recovery

- Subsequent authorized copy preparation: portable PG 18.2 clients verified,
  protected 335958052-byte custom dump/TOC/hash prepared outside repository,
  gis_rehearsal_20261008 created with PUBLIC CONNECT revoked. User completed
  admin PostGIS bootstrap; dump restored and verified. All 71 evidence/qgis/
  revize table contents match current source. Helper search_path quoting fixed
  in target; catalog matches apart from reviewed CHECK deparser formatting.
  Sources and production sessions unchanged. GIS restoration subsequently
  completed in rehearsal only; production recovery remains pending.
- Copy runbook: `../plans/database/GIS_REHEARSAL_COPY_RUNBOOK_2026-10-08.md`;
  guarded admin script: scripts/database/gis_rehearsal_postgis_bootstrap.sql.
  Rehearsal ownership/ACL simplified; not a production-ready replacement.
  User completed ogr_fdw/MSSQL foreign-object restoration in rehearsal.
- 2026-10-08: complete admin MSSQL foreign-object SQL executed by user.
  Generator: scripts/database/prepare_rehearsal_mssql_foreign_tables.py.
  Private recovery file restore_mssql_foreign_tables.sql contains original
  server options plus exact five pg_dump table definitions; no user mappings
  in source. Guarded transactional extension/server/table setup assigns
  rehearsal DB owner. App-account SELECT proof passed for all five tables;
  counts electric 110, heat 14, pressure 3, gas 30, water 64. ogr_fdw 1.1
  namespace mssql verified. Evidence: artifacts/mereni/
  gis_rehearsal_mssql_verify_2026_10_08.json.
- 2026-10-08: scripts/database/rehearse_gis_recovery.py preflight, complete
  rollback proof, atomic apply and independent read-only verify passed.
  Restored 66 geometry columns / 4620 exact EWKB values, 9 GiST indexes,
  4 triggers, 20 readable views. All affected nonspatial data, existing
  trigger states, constraints and sequence owners preserved. All 29 map
  sources exist and convert to GeoJSON. Browser map/filter proof pending.
  Result: ../plans/database/GIS_REHEARSAL_RECOVERY_RESULT_2026-10-08.md.
  No source DB/app/.env change or production cutover. Fresh final copy and
  production ownership/ACL/service-window plan required before promotion.
- 2026-10-09: user confirmed correct rendering of restored geometry in QGIS.
  QGIS visual proof complete; dashboard map/filter proof remains separate.
  Next: reviewed fresh-state production recovery procedure, retaining the
  production sequence repairs recorded above. No deployment performed.
- User confirmed rehearsal on a current-DB copy, then stopping writes and
  applying the trained procedure to a fresh final state. Do not promote the
  older rehearsal snapshot over meanwhile-created production data.
- Copy preflight: CREATEDB true, superuser false, source directly owned by
  another role, 8 other connections left intact; proposed rehearsal name
  unused during initial preflight. Initial lack of native client tools and
  PostGIS admin bootstrap is resolved by the subsequent copy preparation.
- User added PGREPAIRDB as restored pre-incident source with shared credentials.
  Both DB identities verified; SELECT-only catalog/data/geometry checks passed.
- Reviewed report: `../plans/database/GIS_RECOVERY_COMPARISON_AND_PLAN_2026-10-08.md`.
  Artifacts: comparison suffix 110947, large-data and additional checks under
  artifacts/mereni. Initial comparison without suffix has deparser noise.
- Current ordinary nonspatial data/keys match repair for all evidence, qgis,
  revize tables. Missing: 34 evidence geom columns (3857), 32 qgis geometry
  columns (5514), 9 GiST indexes, 4 triggers, 20 app views and 5 foreign tables.
- Original FDW is ogr_fdw 1.1 over MSSQL; package available but current DB has
  no extension/server/foreign tables. Extension installation requires admin.
- Current data differs from backup also in dbo, web_search and dashboard;
  do not infer these writes happened after incident. Monitoring includes
  updates/replaced IDs, not only appends, and six newer outlier-review columns.
- Recommendation: preserve current DB/data/PostGIS service schema and repair
  lost objects from source, revising earlier provisional full-restore preference.
  No DB/app/.env changes; concrete migration and production apply pending.

### 2026-10-07 - GIS recovery structure baseline

- User is downloading the pre-public-removal backup and proposes restoring
  only geom into current evidence tables. Audit performed no DB writes.
- Single REPEATABLE READ / READ ONLY PG snapshot completed without errors:
  evidence has 37 tables / 1 view / 395 surviving columns / 36 PK / 80 btree
  indexes / 23 triggers. No spatial column remains in any surveyed schema.
- Report/table inventory: `../plans/database/GIS_RECOVERY_BASELINE_2026-10-07.md`;
  metadata: `artifacts/mereni/gis_recovery_baseline_2026_10_07.json`.
- Dropped slots: evidence 106 across 35 tables; qgis 36 across all 32 tables.
  These positions cannot identify original names or time of deletion.
  Compare all schemas to backup; do not assume only evidence was affected.
- Four evidence functions still mention geom; one surviving trigger directly
  uses such a function. Compare views, indexes and trigger behavior before
  accepting geom-only recovery. PATRA/ZDROJE_TEPLA have no dropped slots.
- Confirmed postgis PUBLIC USAGE without PUBLIC CREATE, function/type lookup.
  Actual DB and session search_path still include qgis; user's pasted SQL
  has an internal semicolon. No correction executed.

### 2026-10-07 - Project schema policy and qgis retirement audit

- User confirmed seven application-data schemas: dashboard, dbo, evidence,
  monitoring, mssql, revize, web_search; qgis is pending retirement (DEC-177).
- Read-only project-wide audit: 153 PG relations / 68 FK / 9 view links,
  31 MSSQL relations / 30 expression links, 486 source candidates. Report:
  `../plans/database/PROJECT_SCHEMA_AUDIT_2026-10-07.md`.
- Five monitoring FKs still target qgis; effective search_path contains qgis.
  Stored map sources use evidence/revize, but dynamic source validation has
  no schema allowlist and 16 configured map sources are absent. Dashboard
  schema presence check omits mssql and does not verify dependencies.
- Current catalog now confirms PostGIS 3.6.1 in postgis with available types
  and functions, unlike the 2026-10-06 snapshot. Spatial columns still absent
  in qgis/evidence/revize. New finding supersedes the earlier current-state
  PostGIS conclusion. User then explained that removing public during DB
  cleanup also removed its original PostGIS installation and, according to
  their report, GIS data across schemas. They are restoring data and have
  reinstalled PostGIS in postgis. Exact removal command/full impact unverified.
- Recheck spatial contracts after the user's recovery, before schema
  migration/qgis removal; current audit is a post-loss snapshot.
- MSSQL resolved links use dbo; one PosledniMereni/Mista_Elektro dependency
  remains unresolved. No identified cross-database/server dependencies.
- No application, database or .env changes. Resolve all 32 qgis table data
  dispositions, FK/helper policy, dynamic validation and search_path before
  migration and eventual removal.

### 2026-10-06 - Production evidence schema dependency audit

- User designated attached root `.env` as the production DB audit target.
  Direct-config READ ONLY checks completed without errors: 70 relation
  objects, 221 constraints, 113 indexes, sequence ownership, 23 triggers,
  28 functions and 25 duplicate-table comparisons; 15 pairs differ.
- Concrete migration review is in
  `../plans/mereni/POSTGRES_EVIDENCE_DEPENDENCY_AUDIT_2026-10-06.md`.
- Five water-meter FKs target `qgis.vodoměry`. Moving the same relation to
  `evidence` requires coordinated helper behavior: current runtime helpers
  would newly match and drop these FKs after the move.
- The audited DB lacks PostGIS, geometry types/columns and configured map
  views. Namespace changes alone cannot restore spatial/evidence contracts.
- Corrected earlier text-search finding: QGIS in `trg_fill_topeni_potrubi`
  is only a comment, not a schema dependency. No DB or application changes.

### 2026-10-06 - Read-only meter identity/database audit

- Source dependency map and MSSQL/PostgreSQL catalog/aggregate checks are in
  `../plans/mereni/METER_IDENTITY_AUDIT_2026-10-06.md`; plan checklists updated.
- All four MSSQL device registries already have unique, populated BIGINT
  IDENTITY `fid`, unmapped by current ORM. Stable/global identity design
  must evaluate this key before adding another surrogate.
- Checked PG registries are in `qgis`, while ORM expects `evidence`; gas
  registry serials disagree for 11 shared labels. Historical serials and
  incomplete/incorrect node mappings prevent blind identity backfill.
- No DB writes or application changes. Full audit remains open for historical
  physical identity, SČVK linkage and place semantics; aggregate local
  artifacts are under `artifacts/mereni/`.
- User follow-up approved evaluating/use of existing `fid`, confirmed PG
  evidence ownership under `evidence`, individual historical-serial review,
  and incomplete `node_id` as a conscious transitional state.
- Connection-origin review proved audit uses root `.env` without DB-key
  environment overrides. Direct catalog checks confirmed five water-meter
  FKs to `qgis` and absent configured evidence meter tables/map views in
  this DB. Running-process DB identity is not yet proven; see
  `../plans/mereni/METER_EVIDENCE_SCHEMA_REVIEW_2026-10-06.md`.

### 2026-10-06 - Meter identity and replacement implementation plan

- Recorded the user-approved design direction in
  `../plans/mereni/METER_IDENTITY_AND_REPLACEMENT_PLAN.md`: stable physical
  meter identities, gradual migration away from `identifikace` PKs, and one
  shared `monitoring.vymeny_meridel` table for four media.
- The plan separates device identity, measurement-place history, replacement
  audit, and SCVK branch membership, with ordered completion checklists.
- Next step is a read-only dependency audit. No application code or database
  was changed; concrete DDL and cross-database workflow remain to be designed.
- Linked the plan from backlog item `METER-REPLACEMENT-001`.

### 2026-10-02 - Evidence map empty-geometry rendering fix

- `Mapa - evidence` / `Vodovodni potrubi` failed to draw later pipe segments
  in the full unfiltered view even though the API payload and filter stage
  contained them. Browser diagnostics showed Leaflet stopped after 122
  features while target edge IDs `162`, `164`, `165`, `168`, `179`, `186`,
  `187`, `295`, and `296` were still present in the payload.
- Root cause: source row `edge_id=161` had a non-null geometry column but an
  empty normalized GeoJSON geometry. The map feature and filter-option
  queries now exclude rows where
  `ST_CurveToLine(ST_SetSRID(...))` is empty.
- The temporary Leaflet diagnostic panel was removed after the user confirmed
  the fix. DEC-176 records the durable map GeoJSON contract.
- Verification: direct service check after the fix returned 253 drawable
  features, excluded only `edge_id=161`, and retained all nine target edge IDs.
  `compileall` passed for the touched dashboard/API map modules and tests;
  targeted map tests returned `83 passed`.

### 2026-10-01 - Vodomery branch chart grain settled

- `Prehled vetve` remains a 15-minute operational dashboard view; backend
  allocation still uses internal 5-minute segments plus branch-history
  boundaries before returning 15-minute display rows.
- Daily vodomery branch PDF charts now aggregate the 15-minute report rows to
  hourly chart buckets before rendering SVG curves for smoother report graphs.
- Weekly and monthly branch PDF charts continue to render daily-period summary
  points from daily totals. DEC-175 records the dashboard/report grain
  contract.
- Verification: compileall passed for the daily branch report and branch
  report tests; `tests/test_daily_branch_report.py`,
  `tests/test_weekly_branch_report.py`, and
  `tests/test_monthly_branch_report.py` returned `13 passed`.

### 2026-09-29 - Live API inventory documented

- Added `agents/API.MD` as the maintained inventory of live FastAPI endpoints
  for dashboard and future frontend integrations. The inventory was generated
  from `services/api/main.py`, `services/api/routes/*.py`, and
  `tests/test_api_authorization_regression.py`, then reviewed by route group.
- Recorded DEC-174: every new, removed, renamed, or behavior-changing API
  endpoint must update `agents/API.MD` and keep the authorization regression
  inventory synchronized in the same reviewed change.
- Updated `AGENTS.md` and `agents/README.md` so future sessions know where the
  API inventory lives and when it must be changed.
- No runtime code, route behavior, permissions, Caddy rules, scheduler logic,
  database schema, or frontend behavior changed in this documentation step.

### 2026-09-21 - Follow-up dashboard outlier-review DDL lock fix

- After the restart, `API_dashboard_caddy` was running with
  `LastTaskResult=0`; FastAPI, Streamlit, Caddy, and the scheduler listener
  set were present. `/health/live` and Streamlit health responded OK.
- The dashboard `Review outlieru` error was still caused by
  `monitoring.kalorimetry_outlier_reviews`, not by
  `moduly/mereni/vodomery/SCVK/historie_vetve.py` directly. The linked module
  remained importable; the failure mode was a database lock behind the
  combined outlier-review page.
- New operational finding: even after the scheduler-session self-lock fix,
  dashboard read/update functions still called
  `ensure_*_outlier_review_table()` on ordinary Review outlieru requests. A
  dashboard/API request could therefore queue `CREATE INDEX IF NOT EXISTS`
  against `kalorimetry_outlier_reviews` while a scheduler import transaction
  held row/write locks, recreating a lock queue.
- Immediate operation performed on 2026-09-21: PostgreSQL backends `13360`,
  `16028`, `16072`, `16200`, and `17216` were terminated because they were
  either `idle in transaction` after inserting kalorimetry outlier rows or
  waiting on `CREATE INDEX IF NOT EXISTS
  ix_kalorimetry_outlier_review_status_date`. A follow-up lock check returned
  zero locks for the affected kalorimetry tables.
- Source fix added locally: vodomery, plynomery, and kalorimetry
  `list_outlier_reviews()` and `update_outlier_review()` no longer run DDL
  `ensure_*_outlier_review_table()` during normal dashboard operations. The
  earlier scheduler-session guard remains in place for supplied SQLAlchemy
  sessions.
- Verification: local service reads returned aggregate pending counts
  `vodomery=2`, `plynomery=0`, and `kalorimetry=8`; the `08:47:05+02:00`
  `quarter_hour_job` completed successfully with `DONE kalorimetry_db_import`
  and `JOB SUCCESS`. `python -m compileall -q` passed for the changed helpers
  and regression test. `tests/test_outlier_review_helpers.py`,
  `tests/test_kalorimetry_db_import.py`, `tests/test_vodomery_db_import.py`,
  and `tests/test_plynomery_db_import.py` returned `41 passed`.
- Current caveat: the running API/dashboard Python processes were started
  before the latest dashboard read/update fix, so their in-memory code can
  still perform the old DDL ensure until the aplikační stack is restarted.
  Restart is still required before treating the dashboard fix as deployed.
- `/health/ready` still returned `unavailable` after the DB locks were
  cleared; this endpoint reflects the API process readiness flag, not the
  detailed scheduler/import result. Use the scheduler log, listener checks,
  DB lock checks, and direct outlier-review service/API behavior for this
  incident follow-up.
- Follow-up source check for operator review found two UI/update issues on the
  same shared page. First, `parse_outlier_review_datetime()` converted aware
  ISO strings through the workstation timezone; outlier-review DB columns are
  timezone-naive operational measurement times, so the shared dashboard now
  strips timezone info without wall-clock conversion before formatting. Second,
  vodomery, plynomery, and kalorimetry `apply_outlier_review_update()` still
  ran DDL `ensure_*_outlier_review_table()` at the start of PATCH processing,
  and vodomery rebuild also called `ensure_event_tables()` inside the update
  transaction. These normal Review outlieru update paths now avoid DDL so the
  first click on `CONFIRMED_OUTLIER` is not exposed to the same lock/DDL race
  that previously affected page loads.
- Verification for this follow-up: compileall passed for the shared dashboard
  helper, shared page, three outlier apply modules, and updated tests.
  `tests/test_dashboard_outlier_review_shared.py`,
  `tests/test_outlier_review_helpers.py`, `tests/test_kalorimetry_db_import.py`,
  `tests/test_vodomery_db_import.py`, and `tests/test_plynomery_db_import.py`
  returned `46 passed`. `git diff --check` reported only LF/CRLF
  normalization warnings. Restart the app stack before treating these two
  dashboard fixes as deployed in the running Streamlit/API processes.
- On 2026-09-22, follow-up review of a reported kalorimetry confirmed
  consumption found no current review row for `Gmt6`; the active confirmed
  sequence was `Gmt5` from `2026-09-22T02:00:03` through
  `2026-09-22T07:15:03`. The affected rows remained `platne=false` with
  `delta=NULL` because each individual gap review rebuilt only from its own
  timestamp and loaded review overrides only from that timestamp forward.
  `moduly/mereni/kalorimetry/database/outlier_review_apply.py` now resolves
  `GAP_MEAN` rebuild start to `baseline_date` when available, and active score
  rebuild uses the same start. A one-time repair was applied for review
  `1958` (`Gmt5`, baseline `2026-09-21T16:30:03`): 61 actual rows were
  reinserted/rebuilt, 61 active scores were rebuilt, and verification from
  `2026-09-22T02:00:03` through `2026-09-22T07:30:03` showed 23 rows with
  zero `delta IS NULL` and zero `platne=false`. Regression coverage was added
  in `tests/test_kalorimetry_db_import.py`; targeted tests returned
  `21 passed`, compileall passed, and `git diff --check` reported only LF/CRLF
  normalization warnings.
- Post-restart verification on 2026-09-22 after the application stack restart:
  `API_dashboard_caddy` was running with `LastTaskResult=0`; FastAPI
  `/health/live` and `/health/ready` returned OK, Streamlit health returned
  OK, and Caddy/FastAPI/Streamlit listeners were present. The first
  post-restart `quarter_hour_job` at `2026-09-22T08:16:05+02:00` completed
  successfully at `08:16:14`, including `kalorimetry_db_import`, scoring, and
  event detection. PostgreSQL then showed zero waiting outlier-review locks and
  zero `idle in transaction` sessions. The repaired `Gmt5` confirmed window
  from `2026-09-22T02:00:03` through `2026-09-22T07:30:03` still had 23 rows
  with zero `delta IS NULL` and zero `platne=false`; today's kalorimetry data
  through `2026-09-22T08:15:13` had 476 rows with zero `delta IS NULL` and
  zero `platne=false`.
- Follow-up design and source step on 2026-09-22 for meter-replacement
  handling: the planned `monitoring.vymeny_meridel` table will be the
  authoritative confirmation source for real meter replacements, so a zero or
  negative cumulative reading should not by itself be treated as a reset unless
  it is backed by a replacement record. Existing `expected_zero` tables remain
  per-medium expected-zero lists, not replacement audit evidence. As a
  prerequisite, `node_id` was made consistent across operational device lists:
  the MS SQL table `dbo.Zarizeni_elektromery` was altered idempotently to add
  `node_id BIGINT NULL`, the four MS SQLAlchemy device models gained
  `node_id`, and the dashboard `Seznam` forms for vodomery, plynomery,
  elektromery, and kalorimetry now include `Node ID`. The requested
  replacement behavior is recorded for implementation with
  `vymeny_meridel`: the replaced meter gets `node_id=NULL`, a note
  `platnost do dd.mm.yyyy`, and identifikace suffixed
  ` - do dd.mm.yyyy`; the new meter receives the replaced meter's `node_id`
  and note `výměna dd.mm.yyyy`.

### 2026-09-21 - Follow-up restart handoff for kalorimetry outlier-review self-lock

- Post-restart finding: the workstation startup task `API_dashboard_caddy`
  completed with `LastTaskResult=0`, FastAPI listened on `127.0.0.1:8000`,
  Streamlit on `127.0.0.1:8001`, Caddy admin on `127.0.0.1:2019`, and Caddy
  listened on ports `80` and `443`. `/health/live` and Streamlit health were
  OK; `/health/ready` returned to `ready` after stale PostgreSQL locks were
  cleared.
- Operational cause found after restart: PostgreSQL had stale
  `idle in transaction` backends holding locks on
  `monitoring."Mereni_kalorimetry_vse"` and
  `monitoring.kalorimetry_outlier_reviews`. These blocked
  `kalorimetry_db_import` and the dashboard `Review outlieru` combined page
  when it tried to include kalorimetry outlier reviews.
- Immediate operation performed on 2026-09-21: stale PostgreSQL backends
  `3104`, `7444`, and `13332` were terminated to release those locks. The
  lock check for the kalorimetry measurement/import/outlier tables then
  returned zero locks, the isolated kalorimetry outlier-review read returned,
  and API readiness was `ready`.
- Root code defect fixed locally: the vodomery, plynomery, and kalorimetry
  outlier-review helpers no longer call their DDL `ensure_*_outlier_review_table`
  function through a second database connection when an active SQLAlchemy
  `Session` is supplied. This prevents self-locking while the scheduler import
  already holds a write transaction and is creating/upserting outlier review
  candidates.
- Source changes added in this follow-up:
  `moduly/mereni/vodomery/database/outlier_reviews.py`,
  `moduly/mereni/plynomery/database/outlier_reviews.py`,
  `moduly/mereni/kalorimetry/database/outlier_reviews.py`, and
  `tests/test_outlier_review_helpers.py`.
- Verification after the fix:
  `python -m compileall -q` passed for the three outlier-review helper files;
  `tests/test_outlier_review_helpers.py`, `tests/test_kalorimetry_db_import.py`,
  `tests/test_vodomery_db_import.py`, and `tests/test_plynomery_db_import.py`
  returned `38 passed`; `git diff --check` reported only LF/CRLF normalization
  warnings.
- Current production caveat: the running scheduler process still has the old
  Python code loaded. The `08:16:05+02:00` `quarter_hour_job` reached
  `kalorimetry_db_import` and then had to be released by terminating the old
  backend, so metrics show the latest `quarter_hour_job` and
  `kalorimetry_db_import` as `error`, with `consecutive_skip_count=0` and next
  scheduled run `2026-09-21T08:35:05+02:00`.
- Deployment expectation: production processes need another workstation
  restart for the outlier-review self-lock fix to take effect in the scheduler
  and API process. Without that restart, the next quarter-hour cycle can hit
  the same old-code self-lock when kalorimetry outlier candidates are present.
- Sensitive boundary: do not print `.env`, bearer tokens, cookies, SMTP
  credentials, raw meter rows, raw SQL parameter values, or raw operational
  payloads. Use aggregate statuses, counts, timestamps, and lock summaries.
- Post-restart verification steps for this follow-up:
  1. Confirm `API_dashboard_caddy` finished with `LastTaskResult=0`.
  2. Confirm FastAPI, Streamlit, Caddy, and the scheduler process/listeners are
     present.
  3. Confirm `/health/live`, `/health/ready`, and Streamlit health return OK.
  4. Confirm PostgreSQL has zero waiting or `idle in transaction` locks on
     `Mereni_kalorimetry_vse`, `kalorimetry_import_state`, and
     `kalorimetry_outlier_reviews`.
  5. Confirm the first post-restart `quarter_hour_job` logs
     `DONE kalorimetry_db_import` and `JOB SUCCESS`.
  6. Confirm `core/scheduler/logs/scheduler_metrics.json` records fresh
     `last_started` and `last_completed` for `quarter_hour_job`, with
     `consecutive_skip_count=0`.
  7. Confirm dashboard `Review outlieru` can load the combined queue including
     kalorimetry without hanging.
  8. Confirm `Vodomery / Prehled vetve` sees fresh unified vodomery data after
     the resumed quarter-hour import pipeline.

### 2026-09-21 - Restart handoff for stuck quarter-hour scheduler run

- Reason for restart: `quarter_hour_job` became stuck after the
  `2026-09-21 00:47:05+02:00` run. The log reached
  `START kalorimetry_db_import` and a kalorimetry invalid-outlier warning, but
  did not record `DONE kalorimetry_db_import` or `JOB SUCCESS` for that run.
  Later `quarter_hour_job` runs were skipped with `reason=max_instances`,
  leaving `monitoring."Mereni_vodomery_vse"` stale for dashboard pages such
  as `Vodomery / Prehled vetve`.
- Data state before restart: raw SCVK rows existed in
  `dbo."Mereni_vodomery_SCVK"` for `2026-09-21` through `06:40`, but unified
  `monitoring."Mereni_vodomery_vse"` had no `zdroj='SCVK'` rows for the same
  date and AREAL data stopped around `00:45:50`. This indicates a stalled
  quarter-hour import/scoring pipeline, not a page rendering defect.
- Source changes staged in the working tree but not committed:
  `core/scheduler/metrics.py` records `last_started`, `last_completed`, and
  `consecutive_skip_count`; `core/scheduler/scheduler.py` records job start
  after acquiring the scheduler lock; `local_monitoring_agents/scheduler_metrics.py`
  flags repeated `max_instances` and overdue starts without matching
  completion; `services/api/services/system_health.py` projects these cases as
  scheduler job `error`; tests were updated in
  `tests/test_scheduler_metrics.py`,
  `tests/test_scheduler_metrics_local_agent.py`, and
  `tests/test_system_health.py`.
- Verification before restart:
  `tests/test_scheduler_metrics.py`,
  `tests/test_scheduler_metrics_local_agent.py`, `tests/test_scheduler.py`,
  `tests/test_agent_management.py`, `tests/test_monitoring_facade.py`, and
  `tests/test_system_health.py` returned `116 passed`; compileall passed for
  the touched scheduler, local-agent, API service, and test modules;
  `git diff --check` reported only LF/CRLF normalization warnings.
- Current working tree before restart: the seven files above are modified.
  Existing untracked `agents/plans/vodomery/` remains present and was not
  touched for this task.
- Deployment expectation: production processes still need a workstation
  restart before these source changes affect the running scheduler/API.
  Restarting should also clear the current in-process APScheduler
  `max_instances` condition. No remote `MonitoringAgentTest` code change is
  required because the existing remote observer already polls
  `/api/v1/monitoring/health/system/scheduler`, whose response schema is
  unchanged and will now expose `status="error"` for stuck scheduled jobs.
- Sensitive boundary: do not print `.env`, bearer tokens, cookies, SMTP
  credentials, raw SCVK payloads, raw meter rows, or raw operational secrets.
  The restart and follow-up checks should use aggregate statuses and counts.
- Expected post-restart processes/listeners: FastAPI on `127.0.0.1:8000`,
  Streamlit on `127.0.0.1:8001`, Caddy on public ports `80` and `443` with
  admin API on `127.0.0.1:2019`, and the scheduler process from `main.py`.
- Post-restart verification steps:
  1. Confirm the startup task finished successfully and expected Python/Caddy
     listeners are present.
  2. Check local API readiness and Streamlit/Caddy routing through the
     supported local Caddy TLS/SNI path; do not treat public-hairpin timeout
     from the same host as an outage.
  3. Confirm `core/scheduler/logs/scheduler.log` has a fresh scheduler start
     and no continuing `quarter_hour_job` `max_instances` skips after restart.
  4. Confirm `core/scheduler/logs/scheduler_metrics.json` has a fresh
     scheduler heartbeat and new `last_started` / `last_completed` fields
     after a completed job.
  5. Confirm the next `quarter_hour_job` completes or run the existing safe
     dashboard/system health checks to verify scheduler status.
  6. Recheck aggregate vodomery data freshness for `2026-09-21` in
     `monitoring."Mereni_vodomery_vse"` and verify `Přehled větve` now sees
     updated data after the import pipeline resumes.
  7. Confirm `/api/v1/monitoring/health/system/scheduler` remains schema
     compatible and reports healthy once the scheduler catches up.
  8. Confirm the remote `MonitoringAgentTest` remains running and receives
     current system scheduler status on its normal polling cycle; no remote
     pull/restart is required for this change.

### 2026-09-09 - Agent overview and test alert email clarity improved

- Dashboard/API state: `services/api/services/agent_management.py` now adds
  human-readable `status_explanation` and `recommended_action` values to each
  agent summary. The admin-only `Sprava agentu` page shows those values before
  the technical metric table and labels each metric with a Czech operator name
  plus a short meaning where available.
- Email state: `monitoring_agent/runtime_delivery.py` now includes operator
  sections `Co se stalo`, `Co je potreba opravit`, and
  `Proc agent poslal alert` in automatic test delivery reports. The diagnosis
  is derived only from sanitized incident kind, subject, action, and normalized
  reason.
- Boundary: this remains presentation and interpretation of already-sanitized
  state. It adds no raw payload output, `.env` reads, new recipients, provider
  execution, production delivery, remediation, process control, alert
  suppression, or legacy-alert replacement.
- Standalone deployment source: commit
  `d29a30de9f292140f63c3de8be926fa3f74bee11` was pushed to
  `https://github.com/mtravnicekarmex/monitoring-agent-0.8.1.git` on
  2026-09-09 with the runtime e-mail diagnosis change and regenerated
  manifest files.
- Verification: agent-management, authorization, monitoring-agent delivery,
  runtime-delivery, state-store, incidents, and reporting tests returned
  `282 passed`; compileall passed for the touched service, dashboard, delivery,
  and test files; standalone runtime_delivery compileall and e-mail diagnosis
  smoke test passed; `git diff --check` returned only LF/CRLF normalization
  warnings.
### 2026-09-09 - Monitoring-agent test alert email format improved

- Source state: `monitoring_agent/delivery.py` now builds clearer plain-text
  test-delivery envelopes. Subjects use action labels such as
  `ALERT OPENED`, `ALERT REOPENED`, and `ALERT RECOVERED`, and subject
  truncation preserves readable content instead of replacing short subjects
  with the body truncation marker.
- Runtime email body state: `monitoring_agent/runtime_delivery.py` now renders
  a structured operator report with summary, current incident facts, outbox
  counts, and the existing safety boundary. It keeps plain text, no
  attachments, no HTML dependency, and the same redaction/bounds behavior.
- Boundary: the change affects only email presentation. It does not add
  production recipients, new delivery channels, provider execution, target
  mutation, remediation, process control, alert suppression, or legacy-alert
  replacement.
- Standalone deployment source: commit
  `694e1bc4b636ee6b41d2df0c0fa2c5ecb806324a` was pushed to
  `https://github.com/mtravnicekarmex/monitoring-agent-0.8.1.git` on
  2026-09-09 with the same `delivery.py` / `runtime_delivery.py` changes and
  regenerated `manifest.json` / `manifest.sha256`.
- Verification: focused delivery/runtime-delivery tests returned `15 passed`;
  the broader monitoring-agent delivery/state/incidents/reporting matrix
  returned `131 passed`; standalone compileall for `delivery.py` and
  `runtime_delivery.py` passed; standalone envelope smoke test passed;
  `git diff --check` returned only LF/CRLF normalization warnings.

### 2026-09-09 - Dashboard agent-management overview connected to remote audit file

- Source state: admin-only Streamlit page
  `moduly/apps/dashboard/pages/42_sprava_agentu.py` is registered in
  `moduly/apps/dashboard/navigation_config.py` as `agent_management`. The
  page calls `GET /api/v1/admin/monitoring-agents` through the dashboard API
  client and displays one remote observer plus the local DB-availability and
  scheduler-metrics agents.
- Backend state: `services/api/services/agent_management.py` aggregates safe
  agent records for the dashboard. The remote observer reads only sanitized
  audit-v8 file input from
  `data/monitoring_agents/remote-agent-audit.json`. Before each overview, the
  API automatically imports the newest valid JSON from
  `data/monitoring_agents/incoming/`, validates
  `event="agent_state_audit"` and `audit_contract_version=8`, computes
  freshness, and projects heartbeat, transport, lifecycle, timing, and shadow
  incident/outbox aggregate fields. Missing canonical and incoming audit files
  show as `unavailable`; invalid audit files show as `error`. Automation
  clients can still update the remote-audit file through
  `/api/v1/admin/monitoring-agents/remote-audit`.
- Operator helper: `scripts/update_remote_monitoring_agent_audit.ps1`
  validates a supplied remote audit JSON and atomically writes the dashboard
  input file. It rejects `.env` input, requires audit contract 8, and does not
  call network services or control the remote Scheduled Task.
- Supervision-station helper:
  `scripts/export_remote_monitoring_agent_audit.ps1` runs only safe
  `run_monitoring_agent.py --audit-state` in a supplied remote-agent checkout,
  validates audit contract 8, adds `captured_at`, and atomically writes the
  requested output path, normally the main workstation import share
  `data/monitoring_agents/incoming/`.
- Boundary: the dashboard remains read-only for agents. It does not start,
  stop, restart, configure, poll the supervision station live, read remote
  `.env`, send delivery, run providers, remediate, control processes, suppress
  alerts, or replace legacy alerts.
- Verification: the user confirmed the dashboard page displays. The missing
  `data/monitoring_agents/remote-agent-audit.json` file was identified as the
  cause of the remote row remaining unavailable/unknown before an audit JSON
  is supplied; the implementation now auto-imports from
  `data/monitoring_agents/incoming/` during overview reads. Focused
  regression for agent management, dashboard navigation, and API authorization
  returned `268 passed`; compileall passed for the touched backend/test files;
  both PowerShell audit helper scripts parsed; the audit-update helper smoke
  test passed against an existing sanitized remote-audit artifact;
  `git diff --check` returned only LF/CRLF normalization warnings.
- Runtime proof: on 2026-09-09 the supervision station registered
  `MonitoringAgentAuditExport`. `Get-ScheduledTaskInfo` reported
  `LastRunTime=09.09.2026 10:59:44`, `LastTaskResult=0`, and
  `NextRunTime=09.09.2026 11:04:44`. The exported JSON arrived on the main
  workstation at `data/monitoring_agents/incoming/remote-agent-audit.json`
  with `LastWriteTimeUtc=2026-09-09 08:59:45`; the backend auto-imported it
  to `data/monitoring_agents/remote-agent-audit.json` at
  `LastWriteTimeUtc=2026-09-09 09:00:12`. The dashboard projection had
  `state_source_connected=true`, `state_age_seconds=27.036729`,
  `complete_cycle_count=1111`, `active_state_count=0`,
  `outbox_pending_count=0`, and evidence gap
  `heartbeat_transition_history_not_persisted`. The remote row remained
  `degraded` because the remote audit itself reported
  `latest_heartbeat_status="degraded"` and
  `latest_transport_failure_count=1`, not because of import failure.
- Repository hygiene: `data/monitoring_agents/remote-agent-audit.json` and
  `data/monitoring_agents/incoming/*.json` are ignored runtime data.
  `data/monitoring_agents/.gitkeep` and
  `data/monitoring_agents/incoming/.gitkeep` keep the directory structure
  trackable without committing live audit snapshots.

### 2026-09-02 - Optional CUZK cadastral overlay added to dashboard maps

- Source state: `moduly/apps/dashboard/map_shared.py` adds
  `cadastralOverlayLayer` from the public CUZK WMTS Google/Pseudo-Mercator
  service (`local-km-wmts-google.asp`, layer `KN`, tile matrix set `KN`) to
  the Leaflet overlay layer control.
- Behavior: the cadastral map is display-only, off by default, and can be
  toggled over `Zakladni mapa`, `Letecka mapa (CUZK)`, or `Bez mapy`. If the
  overlay is enabled below its supported tile zoom, the map raises to zoom
  `17` so the layer also appears after mobile `fitBounds` views. No cadastral
  clicking, GetFeatureInfo, server proxy, or data persistence was added.
- Verification: `tests/test_dashboard_map_shared.py` asserts the CUZK WMTS
  overlay wiring; the targeted map shared tests returned `32 passed`, and
  compileall passed for the touched dashboard/test files.

### 2026-09-02 - Patra filter sync enabled for Revize and Pronajem maps

- Problem: `Prebirat filtr z Patra` did not work reliably outside Evidence.
  The Leaflet renderer accepted only exact source layer id `mistnosti` and
  Revize still depended on a hardcoded target; Pronajem used
  `mistnosti_pronajem`, and the live Revize layer was missing `budova`/`patro`
  in filter metadata.
- Source state: `moduly/apps/dashboard/map_shared.py` now detects Patra/
  Mistnosti source layers by id/title and supported room filters, then copies
  matching filter values to every layer in the current map payload with
  `sync_mistnosti_filters=true`. The rule is no longer limited to Evidence or
  a hardcoded Revize target.
- Backend state: `services/api/services/map_layers.py` keeps configured
  filter columns in `property_columns` so client-side Leaflet filtering has
  the needed feature values. Document-only columns remain excluded from normal
  GeoJSON properties.
- Database state: `ensure_map_layer_columns()` was run on 2026-09-02. Live
  metadata now has `budova` and `patro` present as filters and properties for
  `mistnosti`, `mistnosti_pronajem`, and `revize_terminy_zarizeni`; Revize
  and Pronajem target layers checked in the handoff have
  `sync_mistnosti_filters=true`.
- Verification: targeted map shared/service/admin tests returned `61 passed`;
  compileall passed for the touched dashboard/API/test files.

### 2026-09-02 - Pronajem map-layer create constraint fixed

- Problem reproduced from `C:\ProgramData\monitorovaci_platforma\logs\api.log`:
  `POST /api/v1/admin/map-layers` returned HTTP 500 while creating a
  `map_context="pronajem"` layer because PostgreSQL constraint
  `dashboard."Map_Layers".map_layers_map_context_check` still allowed only
  the older map contexts.
- Source state: `moduly/apps/dashboard/database/db_init.py` now normalizes
  invalid/blank map contexts to `evidence` and recreates
  `map_layers_map_context_check` with allowed values `evidence`, `revize`,
  `pronajem`, and `shared`. `scripts/postgres_dashboard_map_contexts.sql`
  now performs the same explicit constraint replacement.
- Database state: the live PostgreSQL constraint was updated through
  `ensure_map_layer_columns()` on 2026-09-02. A rollback-only insert probe for
  `map_context="pronajem"` was accepted and rolled back, leaving no test
  layer behind.
- Verification: targeted map-layer admin/service tests returned `28 passed`;
  compileall passed for the touched dashboard database, map-layer service, and
  test files.

### 2026-08-28 - SOFTLINK token request-context pipeline restored to scheduler

- Source state: `SOFTLINK_data_z_dotazu.py` and `SOFTLINK_data_zarizeni.py`
  now use Playwright Chromium only for SOFTLINK login/session state. API calls
  to `cem2.softlink.cz` use Playwright request context with the
  `cem_lds_auth.access_token` bearer token from localStorage, avoiding browser
  CORS-dependent `fetch`.
- Runtime recovery: stale `lds_auth.json` was moved out of the repository to
  `C:\ProgramData\monitorovaci_platforma\secrets\softlink_session_backups`.
  A fresh local storage state was created by a successful SOFTLINK login.
  Token values and raw SOFTLINK payloads were not printed.
- Verification: `SOFTLINK_dotaz(timeout_ms=60000)` returned HTTP `200` with
  213 measurement items. `SOFTLINK_save_to_database_all()` completed
  successfully through the existing database import path. `SOFTLINK_dotaz_zarizeni(timeout_ms=60000)`
  returned HTTP `200` with 96 device items, and
  `discover_new_softlink_devices()` reported 96 total, 96 matched, and 0 new
  devices.
- Scheduler state: `daily_job` again runs `meteo_sync` and
  `SOFTLINK_save_to_database_all` as independent steps. The SOFTLINK
  measurement import is again available as a manual internal step locked to
  `daily_job`. `weekly_job` continues to run
  `send_weekly_new_elektromery_report` for the SOFTLINK device inventory path.
  `elektromery_softlink_monitoring_import` remains outside the manual
  scheduler registry pending separate review.
- Commits: `8daa4a7` (`Fix SOFTLINK API token fetchers`) contains the fetcher
  and test changes. The scheduler restoration commit follows this handoff.

### 2026-08-28 - Map-layer Patra filter-sync checkbox

- Source state: dashboard map-layer configuration now includes
  `sync_mistnosti_filters`.
- Admin UI: `Sprava / Mapove vrstvy` exposes the flag as checkbox
  `Prebirat filtr z Patra` and shows the value in the layer overview.
- Map UI behavior: in `map_context=evidence`, filter changes on technical
  layer ID `mistnosti` copy supported values only to layers with
  `sync_mistnosti_filters=true`. The user-facing source layer name may be
  `Patra`; routing remains based on stable layer ID, not displayed title.
  Supported copied keys remain `budova`, `patro`, `mistnost_id`, and
  room-name variants when both layers expose compatible filter keys.
- Migration state:
  `scripts/postgres_map_layer_sync_mistnosti_filters.sql` was added and
  applied to PostgreSQL. Existing device layers and the previous context
  exceptions `vodovodni_potrubi`, `vodovodni_uzly`, and `VZT` were initialized
  to `true`.
- Runtime verification: PostgreSQL has non-null boolean column
  `dashboard."Map_Layers".sync_mistnosti_filters`. Current aggregate metadata
  state is 20 device layers with sync enabled, 2 context layers with sync
  enabled, and 5 context layers with sync disabled.
- Verification:
  targeted dashboard map shared/admin/service/route/device-map tests returned
  `103 passed`.
- Changed local source for this task:
  `moduly/apps/dashboard/database/db_init.py`,
  `moduly/apps/dashboard/database/models.py`,
  `moduly/apps/dashboard/map_shared.py`,
  `moduly/apps/dashboard/pages/35_mapove_vrstvy.py`,
  `scripts/postgres_map_layer_sync_mistnosti_filters.sql`,
  `services/api/schemas/admin.py`,
  `services/api/schemas/device_map.py`,
  `services/api/services/device_map.py`,
  `services/api/services/map_layers.py`,
  `tests/test_dashboard_map_layers_admin.py`,
  `tests/test_dashboard_map_shared.py`, and
  `tests/test_map_layers_service.py`.

### 2026-08-28 - MAR CPU and converters rack-location columns

- Database state:
  `scripts/postgres_mar_cpu_prevodniky_rack_location_columns.sql` was added
  and applied to PostgreSQL.
- `evidence."MAR CPU a převodníky"` now has `budova`, `patro`, and
  `místnost` columns, all `character varying`.
- Synchronization state:
  `trg_mar_cpu_prevodniky_sync_location_from_rack` fills these fields before
  insert or `připojeno_v_racku` change on `MAR CPU a převodníky`;
  `trg_racky_propagate_mar_cpu_prevodniky_location` propagates rack-location
  changes from `evidence."RACKY"`.
- Verification: `MAR CPU a převodníky` currently has 0 rows. The migration
  created 3 location columns, 1 rack-link index, and 3 trigger events. A
  rollback-only insert test against an existing rack proved that `budova`,
  `patro`, and `místnost` are copied from `RACKY`; a rollback-only `RACKY`
  update proved propagation into the linked MAR CPU row.
- Map-layer metadata state: no dashboard map layer for
  `MAR CPU a převodníky` currently exists, so no map metadata update was
  applied.
- Changed local source for this task:
  `scripts/postgres_mar_cpu_prevodniky_rack_location_columns.sql`,
  `agents/decisions/DECISIONS.md`, and
  `agents/history/SESSION_NOTES.md`.

### 2026-08-27 - Switche rack-location columns

- Database state: `scripts/postgres_switche_rack_location_columns.sql` was
  added and applied to PostgreSQL.
- `evidence."SWITCHE"` now has `budova`, `patro`, and `místnost` columns, all
  `character varying`.
- Synchronization state:
  `trg_switche_sync_location_from_rack` fills these fields before insert or
  rack change on `SWITCHE`; `trg_racky_propagate_switche_location` propagates
  rack-location changes from `evidence."RACKY"`.
- Verification: `SWITCHE` currently has 0 rows. The migration created 3
  location columns, 1 rack index, and 3 trigger events. A rollback-only insert
  test against an existing rack proved that `budova`, `patro`, and `místnost`
  are copied from `RACKY`.
- Map-layer metadata state: no dashboard map layer for `SWITCHE` currently
  exists, so no map metadata update was applied.
- Changed local source for this task:
  `scripts/postgres_switche_rack_location_columns.sql`,
  `agents/decisions/DECISIONS.md`, and
  `agents/history/SESSION_NOTES.md`.

### 2026-08-27 - Map GeoJSON supports curved PostGIS geometries

- Problem reproduced for layer `spalinova_cesta`: backend feature loading
  failed with PostGIS `lwgeom_to_geojson: 'CurvePolygon' geometry type not
  supported` when `ST_AsGeoJSON` was called directly on curved geometry from
  `evidence."v_SPALINOVÉ CESTY"`.
- Source state: the shared map feature SQL builder now wraps source geometry
  with `ST_CurveToLine(ST_SetSRID(...))` before `ST_Transform` and
  `ST_AsGeoJSON`, so curved PostGIS geometries are linearized for Leaflet.
- Runtime verification: loading `spalinova_cesta` through
  `load_requested_map_features(..., map_context="evidence")` returned 7
  features instead of raising an internal server error.
- Changed local source for this task:
  `services/api/services/device_map.py` and
  `tests/test_device_map_service.py`.
- Verification:
  `tests/test_device_map_service.py`, `tests/test_map_layers_service.py`, and
  `tests/test_map_routes.py` returned `64 passed`; `compileall` passed for
  the touched backend/test Python files.

### 2026-08-27 - Hydrant map photos prefer non-empty photo rows

- Problem reproduced for layer `hydranty`: the map feature payload marked 3
  features with `has_photo=true`, but the map image endpoint returned
  `MapFeatureImageNotFound` for all 3.
- Cause: `evidence."v_HYDRANTY"` has duplicate values in the configured
  identifier column. The feature payload could come from a row with `foto`,
  while the later image endpoint used `WHERE identifier = ... LIMIT 1` and
  could pick a duplicate row without `foto`.
- Source state: `_load_source_photo_value()` now prefers rows where `foto` is
  non-null and non-empty before resolving the file path.
- Runtime verification: all 3 hydrant features with `has_photo=true` resolved
  through `load_map_feature_image_file()` as `image/jpeg`.
- Verification:
  `tests/test_device_map_service.py`, `tests/test_map_layers_service.py`, and
  `tests/test_map_routes.py` returned `65 passed`; `compileall` passed for
  the touched backend/test Python files.

### 2026-08-27 - Main Leaflet layer control separates building and room layers

- Source state: the shared Leaflet renderer now decorates the main layer
  control so `budovy` and `mistnosti` are visually grouped before the other
  overlay layers.
- UI behavior: the first layer after `budovy`/`mistnosti` receives a subtle
  top border and spacing, matching the existing visual separation between
  base-map choices and overlay choices.
- The grouping is based on stable layer IDs, not on displayed Czech labels.
- Verification:
  `tests/test_dashboard_map_shared.py` and
  `tests/test_dashboard_map_page_layout.py` returned `33 passed`;
  `compileall` passed for the touched dashboard/test Python files.

### 2026-08-27 - Evidence map linked Mistnosti filters

- Source state: `Mapove podklady / Mapa` now extends the Leaflet linked-filter
  behavior to `map_context=evidence`.
- UI behavior: changing supported filters on layer `mistnosti` copies selected
  values into all other `layer_kind=device` layers that expose a matching
  filter key, plus explicitly approved infrastructure context layers
  `vodovodni_potrubi`, `vodovodni_uzly`, and `VZT`. Current linked keys are
  `budova`, `patro`, `mistnost_id`, and room-name variants when supported.
- Hidden-device behavior: the sync also writes target filter state for device
  layers and the approved infrastructure context layers that are currently
  hidden, so when the user later enables such a layer it is already
  constrained by the active `mistnosti` filter.
- Boundary: generic context layers such as `budovy` are not evidence-map sync
  targets. The Revize map keeps its existing one-target behavior from
  `mistnosti` to `revize_terminy_zarizeni`.
- Changed local source for this task:
  `moduly/apps/dashboard/map_shared.py` and
  `tests/test_dashboard_map_shared.py`.
- Verification:
  `tests/test_dashboard_map_shared.py` and
  `tests/test_dashboard_map_page_layout.py` returned `32 passed`;
  `compileall` passed for the touched dashboard/test Python files.
- Not done: browser runtime has not yet been manually checked after restart.

### 2026-08-27 - Opticke vany rack-location columns

- Database state: `scripts/postgres_opticke_vany_rack_location_columns.sql`
  was added and applied to PostgreSQL.
- `evidence."OPTICKÉ VANY"` now has `budova`, `patro`, and `místnost`
  columns, all `character varying`.
- Synchronization state:
  `trg_opticke_vany_sync_location_from_rack` fills these fields before insert
  or rack change on `OPTICKÉ VANY`;
  `trg_racky_propagate_opticke_vany_location` propagates rack-location
  changes from `evidence."RACKY"`.
- Verification: current data has 5 optical-tray rows, all 5 have a matched
  rack, and all 5 cached location values match the current rack values.
- Map-layer metadata state: dashboard layers `opticke_vany` and `racky`
  already exist in `map_context=evidence`; both have `budova`, `patro`, and
  `místnost` in property/popup configuration and `budova`, `patro` in
  filters. No map-layer metadata change was needed.
- Changed local source for this task:
  `scripts/postgres_opticke_vany_rack_location_columns.sql`,
  `agents/decisions/DECISIONS.md`,
  `agents/history/SESSION_NOTES.md`, and `agents/work/ACTIVE.md`.

### 2026-08-27 - Dashboard Pronajem map section

- Source state: dashboard navigation now includes section `pronajem`
  labeled `Pronájem`, ordered between `Revize` and `Mapove podklady`.
- Page state: new page `pronajem_map` at
  `moduly/apps/dashboard/pages/41_pronajem_mapa.py` is displayed in the
  sidebar as `Mapa - pronájem` and reuses the shared full-viewport Leaflet
  renderer with `map_context=pronajem`.
- Backend/admin state: map API query validation, admin map-layer request
  validation, backend map-context validation, and `Sprava / Mapove vrstvy`
  now accept `pronajem`. Non-admin access requires allowed section
  `pronajem`. `shared` layers remain available in the pronajem map.
- Boundary: no pronajem-specific default layer, database migration, source
  table, view, or filtering rule was added in this step. Pronajem layers are
  expected to be configured through `Sprava / Mapove vrstvy`.
- Changed local source for this task:
  `moduly/apps/dashboard/navigation_config.py`,
  `moduly/apps/dashboard/pages/35_mapove_vrstvy.py`,
  `moduly/apps/dashboard/pages/41_pronajem_mapa.py`,
  `services/api/routes/map.py`,
  `services/api/schemas/admin.py`,
  `services/api/services/map_layers.py`,
  `tests/test_dashboard_navigation_config.py`,
  `tests/test_dashboard_map_page_layout.py`,
  `tests/test_dashboard_map_layers_admin.py`,
  `tests/test_map_layers_service.py`, and `tests/test_map_routes.py`.
- Verification:
  targeted navigation/map/admin/service/route tests returned `73 passed`;
  `compileall` passed for touched dashboard/API/test Python files.
- Not done: browser runtime has not yet been manually checked after restart.

### 2026-08-27 - Revize map linked room filters

- Source state: the shared Leaflet map payload now includes `map_context`.
  The renderer uses this context to keep the new filter-linking behavior
  scoped to `Revize / Mapa`.
- UI behavior: in `map_context=revize`, changing a filter on layer
  `mistnosti` copies the selected values into
  `revize_terminy_zarizeni` for matching supported filter keys. Current
  production metadata supports `budova` and `patro`; `mistnost_id` and
  `mistnost` are prepared but activate only if both layers expose those
  filters.
- Follow-up UI behavior: the Leaflet `Filtry` control preserves the open
  state of each layer section while the panel is re-rendered after a filter
  change, so selecting `Budova` in `Mistnosti` does not require reopening the
  same layer section before choosing `Patro`.
- Boundary: synchronization is one-way from `mistnosti` to
  `revize_terminy_zarizeni`. Independent term filters such as
  `stav_terminu` and `typ_zarizeni` remain untouched. `Mapove podklady /
  Mapa` is unchanged because the rule is gated by `map_context=revize`.
- Changed local source for this task:
  `moduly/apps/dashboard/map_page_shared.py`,
  `moduly/apps/dashboard/map_shared.py`,
  `tests/test_dashboard_map_page_layout.py`, and
  `tests/test_dashboard_map_shared.py`.
- Verification:
  `tests/test_dashboard_map_shared.py` and
  `tests/test_dashboard_map_page_layout.py` returned `31 passed`;
  `compileall` passed for the touched dashboard/test Python files.
- Not done: browser runtime has not yet been manually checked after restart.

### 2026-08-27 - Dashboard map PDF document links

- Source state: map-layer configuration now includes `document_columns`, a
  JSON object mapping source columns to popup link labels for PDF documents.
  Document source values stay server-side and are excluded from ordinary
  GeoJSON `properties`; feature payloads expose only sanitized
  `document_links` with `key` and `label`.
- API/UI behavior: `GET /api/v1/map/documents` opens configured PDF documents
  by `layer_id`, `identifier`, and `document_key` using the same HttpOnly
  dashboard session-cookie boundary as map photos. Leaflet popups render the
  links as buttons opening a new browser tab; the iframe still does not get a
  bearer token or raw filesystem path.
- Revize layer state: `revize_terminy_zarizeni` uses
  `{"revize_soubor": "Zobrazit revizi", "servisni_smlouva": "Zobrazit servisni smlouvu"}`.
  `revize_soubor` and `servisni_smlouva` were removed from ordinary
  `property_columns`/`popup_columns` and kept as server-side document columns.
- Database state: `dashboard."Map_Layers".document_columns` was added and
  `scripts/postgres_revize_map_terms_revision_file_fields.sql` was applied on
  2026-08-27. Runtime checks confirmed 230 revize-map features, 91 features
  with document links, zero raw `revize_soubor`/`servisni_smlouva` feature
  properties, and all 91 current `revize_soubor` links resolving to PDF files.
  `servisni_smlouva` has no non-empty source values yet.
- Changed local source for this task:
  `moduly/apps/dashboard/database/db_init.py`,
  `moduly/apps/dashboard/database/models.py`,
  `moduly/apps/dashboard/map_page_shared.py`,
  `moduly/apps/dashboard/map_shared.py`,
  `moduly/apps/dashboard/pages/35_mapove_vrstvy.py`,
  `scripts/postgres_dashboard_map_contexts.sql`,
  `scripts/postgres_revize_map_terms_revision_file_fields.sql`,
  `services/api/routes/map.py`,
  `services/api/schemas/admin.py`,
  `services/api/schemas/device_map.py`,
  `services/api/services/device_map.py`,
  `services/api/services/map_layers.py`,
  and targeted map tests.
- Verification:
  targeted map service/routes/shared/admin/page tests returned `98 passed`;
  `compileall` passed for touched dashboard/API/test Python files;
  `git diff --check` returned only LF/CRLF normalization warnings.
- Not done: browser runtime has not yet been manually checked after restart.

### 2026-08-26 - Revize map term view revision file fields

- Source state: `revize.v_mapa_terminy_zarizeni` now exposes revision-file
  and service-contract data through appended output columns
  `servisni_smlouva` and `revize_soubor`. The existing 24 output columns keep
  their original order; the new columns are appended to preserve the
  PostgreSQL `CREATE OR REPLACE VIEW` contract for existing consumers.
- Map metadata: the default `revize_terminy_zarizeni` seed and current
  `dashboard."Map_Layers"` record now include `servisni_smlouva` and
  `revize_soubor` in popup/map properties and `property_labels`.
- Database state: `scripts/postgres_revize_map_terms_view.sql` and
  `scripts/postgres_revize_map_terms_revision_file_fields.sql` were applied
  on 2026-08-26. Runtime checks confirmed 230 map rows, output column tail
  `poznamka`, `servisni_smlouva`, `revize_soubor`, and feature payload keys
  for both new fields. `revize_soubor` is populated for 91 of 136 revision
  rows; source `revize_servisni_smlouva` is currently empty in all 13
  revision evidence views, so the new map field is present but has no
  non-null source values yet.
- Changed local source for this task:
  `scripts/postgres_revize_map_terms_view.sql`,
  `scripts/postgres_revize_map_terms_revision_file_fields.sql`,
  `scripts/postgres_dashboard_map_contexts.sql`,
  `services/api/services/map_layers.py`, and
  `tests/test_map_layers_service.py`.
- Verification:
  targeted map service/routes/shared/admin tests returned `63 passed`;
  `compileall` passed for `services/api/services/map_layers.py` and
  `tests/test_map_layers_service.py`.

### 2026-08-26 - Dashboard map label default visibility

- Source state: `dashboard."Map_Layers"` now has
  `map_labels_default_visible` with default `true`.
- Admin UI: `Sprava / Mapove vrstvy` adds checkbox `Popisek defaultne`
  between `Viditelna defaultne` and `Omezit podle zarizeni`. Every checkbox
  in that state row now has help text: `Aktivni`, `Mapove zobrazovani`,
  `Viditelna defaultne`, `Popisek defaultne`, `Omezit podle zarizeni`, and
  `Zobrazit foto`.
- Map UI behavior: Leaflet still uses the existing `Popisky` control for
  runtime label toggling. The new flag only sets the initial label visibility
  for a layer when the map iframe is rendered.
- Database state: `scripts/postgres_map_layer_label_default_visibility.sql`
  was applied on 2026-08-26. Follow-up checks confirmed the column exists and
  the map catalog includes `map_labels_default_visible` for every returned
  layer.
- Changed local source for this task:
  `moduly/apps/dashboard/database/db_init.py`,
  `moduly/apps/dashboard/database/models.py`,
  `moduly/apps/dashboard/map_shared.py`,
  `moduly/apps/dashboard/pages/35_mapove_vrstvy.py`,
  `services/api/schemas/admin.py`,
  `services/api/schemas/device_map.py`,
  `services/api/services/device_map.py`,
  `services/api/services/map_layers.py`,
  `scripts/postgres_map_layer_label_default_visibility.sql`,
  `tests/test_dashboard_map_layers_admin.py`,
  `tests/test_dashboard_map_shared.py`, and
  `tests/test_map_layers_service.py`.
- Verification:
  targeted map label/admin/service tests returned `63 passed`; the focused map
  regression set returned `111 passed`; `py_compile` passed for touched
  dashboard/API map modules; DB runtime checks confirmed column/catalog
  behavior.
- Not done: browser runtime has not yet been manually checked after this
  source change. A dashboard/API restart is required for the running services
  to load the new ORM/API/UI field.

### 2026-08-26 - Dashboard Revize map context and page

- Source state: dashboard map layers now carry `map_context` in
  `dashboard."Map_Layers"`. The existing `Mapove podklady / Mapa` wrapper
  passes `map_context="evidence"` and the new `Revize / Mapa` page passes
  `map_context="revize"`. API catalog/features/filter-options endpoints
  default to `evidence` and can load a requested context plus any `shared`
  layers.
- Layer operation: `Sprava / Mapove vrstvy` exposes a `Mapa` selector with
  `Evidence`, `Revize`, and `Sdilene`. The default revize layer is
  `revize_terminy_zarizeni`, sourced from
  `revize.v_mapa_terminy_zarizeni`, with initial filters on
  `stav_terminu`, `typ_zarizeni`, `typ_terminu`, `budova`, `patro`, and
  `mistnost`.
- UI structure: the full-viewport Leaflet page shell moved to
  `moduly/apps/dashboard/map_page_shared.py`; `36_mapove_podklady.py` and
  new `40_revize_mapa.py` are thin wrappers around the shared renderer.
- Database state: `scripts/postgres_dashboard_map_contexts.sql` was applied
  on 2026-08-26. Follow-up checks confirmed
  `revize_terminy_zarizeni` is active in `map_context=revize`, absent from
  the evidence catalog, present in the revize catalog, loads 230 features
  from `revize.v_mapa_terminy_zarizeni`, and returns filter options for
  `budova`, `mistnost`, `patro`, `stav_terminu`, `typ_terminu`, and
  `typ_zarizeni`.
- Authorization: map API access is checked by map context. A user with the
  `revize` section can load the revize map layer; a user with only
  `mapove_podklady` is forbidden from loading the revize layer directly
  through the map API.
- Changed local source for this task:
  `moduly/apps/dashboard/api_client.py`,
  `moduly/apps/dashboard/database/db_init.py`,
  `moduly/apps/dashboard/database/models.py`,
  `moduly/apps/dashboard/map_page_shared.py`,
  `moduly/apps/dashboard/map_shared.py`,
  `moduly/apps/dashboard/navigation_config.py`,
  `moduly/apps/dashboard/pages/35_mapove_vrstvy.py`,
  `moduly/apps/dashboard/pages/36_mapove_podklady.py`,
  `moduly/apps/dashboard/pages/40_revize_mapa.py`,
  `services/api/routes/map.py`,
  `services/api/schemas/admin.py`,
  `services/api/schemas/device_map.py`,
  `services/api/services/device_map.py`,
  `services/api/services/map_layers.py`,
  `scripts/postgres_dashboard_map_contexts.sql`,
  `tests/test_dashboard_map_layers_admin.py`,
  `tests/test_dashboard_map_page_layout.py`,
  `tests/test_dashboard_navigation_config.py`,
  `tests/test_map_layers_service.py`, and `tests/test_map_routes.py`.
- Verification:
  targeted map/context/navigation tests returned `64 passed`; the focused map
  regression set returned `110 passed`; `py_compile` passed for touched
  dashboard/API map modules; DB runtime checks confirmed the expected catalog,
  feature-load, filter-option, and map-context authorization behavior; `git
  diff --check` returned only LF/CRLF normalization warnings.
- Not done: browser runtime has not yet been manually checked after this
  source change. A dashboard/API restart is required for the running services
  to load the new page, route parameters, and ORM column.

### 2026-08-25 - Dashboard map legend for named style rules

- Source state: `Mapove vrstvy` admin now adds `Název pravidla` directly
  under each `Stylove pravidlo X` caption and stores the non-empty value as
  `name` on the corresponding `style.conditionalStyle.rules[]` item.
- Map UI behavior: `Mapove podklady / Mapa` now adds a Leaflet control
  `Legenda` when visible layers have conditional-style legend entries. The
  legend lists currently visible layers, shows color swatches from each rule's
  style override, and displays rule names from `name`; manual `title`/`label`
  aliases and unnamed legacy-rule fallbacks remain tolerated.
- Follow-up color fix: legend swatches now derive their geometry kind from
  layer features. Line layers render the swatch as an actual line using
  `style.color`; polygon/point swatches keep the stroke color separate and
  apply opacity only to fill color, not to the whole swatch.
- Follow-up control-stack fix: the top-right Leaflet control corner now has a
  viewport-bounded vertical scroll. If base layers, `Filtry`, `Popisky`, and
  `Legenda` are open at the same time, the lower controls remain reachable
  instead of dropping below the visible browser edge.
- Follow-up pointer-events fix: the scrollable Leaflet corner explicitly sets
  `pointer-events: auto`, because Leaflet corner containers default to
  disabled pointer events; without this, the scrollbar can be visible but not
  draggable/clickable.
- Follow-up zoom change: manual Leaflet zoom now allows level 24 for detailed
  vector-layer inspection. OSM/ČÚZK base layers also allow zoom 24 but keep
  their native tile limits at 19/20, so high detail can be used together with
  `Bez mapy` while background tiles remain contextual. Automatic `fitBounds`
  is capped at zoom 22.
- Follow-up draw-order fix: `poradi` / `draw_order` now controls stable
  overlay stacking through per-layer Leaflet panes. Lower values render below
  higher values, and toggling a layer off/on no longer lifts it above layers
  with higher `poradi`. The current-location marker uses its own higher pane
  so it remains visible above map overlays.
- Follow-up property-label fix: map-layer aliases and display labels are now
  separate. `Aliasy vlastnosti JSON` remains source-column -> GeoJSON-property
  mapping, while the new `Popisky vlastnosti JSON` field stores
  GeoJSON-property -> operator label mapping. Filter labels and configured
  popup row headers use `property_labels`; unnamed conditional-style legend
  fallbacks can also use these labels. Technical GeoJSON keys remain
  unchanged.
- Follow-up property-label runtime fix: the map page now explicitly merges
  `property_labels` from catalog metadata and loaded feature payloads when
  building the Leaflet iframe payload, preventing an empty/partial layer
  payload from erasing configured popup labels.
- Per-layer legend checkbox: turning a layer off in `Legenda` hides only that
  layer's legend entries. It does not hide geometry, filters, labels, popups,
  styles, or the layer itself.
- Changed local source for this task:
  `moduly/apps/dashboard/pages/35_mapove_vrstvy.py`,
  `moduly/apps/dashboard/map_shared.py`,
  `moduly/apps/dashboard/database/models.py`,
  `moduly/apps/dashboard/database/db_init.py`,
  `services/api/schemas/admin.py`,
  `services/api/schemas/device_map.py`,
  `services/api/services/map_layers.py`,
  `services/api/services/device_map.py`,
  `scripts/postgres_map_layer_property_labels.sql`,
  `moduly/apps/dashboard/pages/36_mapove_podklady.py`,
  `tests/test_dashboard_map_layers_admin.py`,
  `tests/test_dashboard_map_page_layout.py`,
  `tests/test_map_layers_service.py`, and
  `tests/test_dashboard_map_shared.py`.
- Documentation updated for this task:
  `agents/decisions/DECISIONS.md`,
  `agents/history/SESSION_NOTES.md`, and `agents/work/ACTIVE.md`.
- Verification:
  `tests/test_dashboard_map_shared.py` and
  `tests/test_dashboard_map_layers_admin.py` returned `24 passed`. After the
  legend color fix, the same focused test pair returned `24 passed`. After
  the control-stack scroll and pointer-events fixes,
  `tests/test_dashboard_map_shared.py` returned `23 passed`. After the
  zoom-limit fix, `tests/test_dashboard_map_shared.py` returned `24 passed`
  and the focused map regression subset returned `78 passed`. After the
  draw-order pane fix, `tests/test_dashboard_map_shared.py` returned
  `25 passed` and the focused map regression subset returned `79 passed`.
  After the property-label fix, targeted map-layer tests returned `46 passed`,
  the focused map regression subset returned `81 passed`, and `py_compile`
  passed for the touched dashboard/API map modules. After the property-label
  runtime merge fix, targeted map-page/renderer/admin tests returned
  `32 passed`, the focused map regression subset returned `82 passed`, and
  `py_compile` passed for `36_mapove_podklady.py` and `map_shared.py`.
- Not done: browser runtime has not yet been manually checked after this
  source change. The PostgreSQL property-label column script has not been
  applied in this session.

### 2026-08-25 - Dashboard map label visibility control

- Source state: `Mapove podklady / Mapa` now adds a Leaflet control
  `Popisky` when at least one accessible layer has configured
  `Sloupce zobrazene v mape` / `map_label_columns`.
- UI behavior: the `Popisky` panel lists only currently visible layers with
  configured map labels. Each listed layer has a checkbox. Turning it off
  removes Leaflet tooltip labels for that layer but keeps the layer geometry,
  filters, styles, popups, and layer visibility unchanged. Labels are visible
  by default after page load.
- Implementation note: label changes refresh the already loaded visible
  GeoJSON layer through the same filtered feature collection, so active layer
  filters stay applied while tooltip bindings are rebuilt.
- Changed local source for this task:
  `moduly/apps/dashboard/map_shared.py` and
  `tests/test_dashboard_map_shared.py`.
- Documentation updated for this task:
  `agents/decisions/DECISIONS.md`, `agents/history/SESSION_NOTES.md`, and
  `agents/work/ACTIVE.md`.
- Verification:
  `tests/test_dashboard_map_shared.py` returned `21 passed`; the focused map
  regression subset
  `tests/test_map_routes.py`,
  `tests/test_map_layers_service.py`,
  `tests/test_dashboard_map_shared.py`,
  `tests/test_dashboard_map_page_layout.py`,
  `tests/test_dashboard_map_layers_admin.py`, and
  `tests/test_device_map_service.py`
  returned `74 passed`; `py_compile` passed for
  `moduly/apps/dashboard/map_shared.py`; `git diff --check` returned no
  whitespace errors, only existing LF/CRLF normalization warnings.
- Not done: browser runtime has not yet been manually checked after this
  source change. No database migration, data write, credential change, Caddy
  config change, or iframe bearer-token exposure was made.

### 2026-08-24 - Pre-restart handoff: dashboard Revize renewal

- Reason for restart: load the updated FastAPI and Streamlit dashboard source
  for the `Prehled / Revize` renewal workflow.
- Source state: revize renewal variant 2 is implemented. `Obnovit revizi`
  calls `POST /api/v1/admin/revize/{revize_id}/renew`; the backend creates
  the renewed revision, writes linked-device rows, and marks the source row
  through `revize.revize.nahrazena_revizi_id`. The revision form `Budova`
  options now load from `"evidence"."BUDOVY".budova`; edit/renew forms still
  append the current record value if it is missing from the evidence table.
- Database state: `scripts/postgres_revize_replacement_link.sql` was applied
  on 2026-08-24. Follow-up schema verification returned
  `has_column=true`, `has_fk=true`, `has_check=true`, and `has_index=true`.
- Expected post-restart test:
  1. Open dashboard `Prehled / Revize`.
  2. With default sidebar filter `Zaznamy = Aktualni`, confirm replaced
     historical rows are hidden.
  3. Renew one suitable current revision through `Obnovit revizi`.
  4. Confirm the newly renewed revision is visible as current.
  5. Switch `Zaznamy` to include replaced records and confirm the source row
     appears as `Nahrazené`, not `Po platnosti`.
  6. Confirm `Obnovit revizi` is disabled for replaced rows.
  7. Open `Nová revize` and confirm the `Budova` selectbox shows values from
     `evidence.BUDOVY.budova`.
- Verification before restart: targeted revize/API/auth tests returned
  `255 passed`; `git diff --check` returned no whitespace errors, only
  existing LF/CRLF normalization warnings. After switching `Budova` options
  to `evidence.BUDOVY`, `tests/test_dashboard_revize_shared.py` returned
  `25 passed`.
- Changed local source for this task:
  `moduly/evidence/revize/database/models.py`,
  `services/api/services/revize_admin.py`,
  `services/api/routes/admin.py`,
  `moduly/apps/dashboard/api_client.py`,
  `moduly/apps/dashboard/revize_shared.py`,
  `moduly/apps/dashboard/pages/28_revize.py`,
  `tests/test_dashboard_revize_shared.py`,
  `tests/test_dashboard_admin_write_api_client.py`,
  `tests/test_api_authorization_regression.py`, and
  `scripts/postgres_revize_replacement_link.sql`.
- Runtime expectation after workstation restart:
  the startup Scheduled Task runs `start_api_dashboard.bat`; FastAPI listens
  on `127.0.0.1:8000`; Streamlit listens on `127.0.0.1:8001`; scheduler and
  Caddy return to their normal configured runtime. No credential, token,
  Caddy, or production revize row change was made by this handoff.

### 2026-08-24 - Dashboard Revize renewal replacement link

- Source state: `Prehled / Revize` now implements the approved
  history-preserving renewal flow. `Obnovit revizi` calls
  `POST /api/v1/admin/revize/{revize_id}/renew`; the backend creates the new
  revision row, writes its linked-device rows, and sets
  `revize.revize.nahrazena_revizi_id` on the source row in one transaction.
- UI behavior: the overview defaults to current records only. Historical
  replaced rows can be shown through the sidebar record-scope filter and are
  classified as `Nahrazené`, not `Po platnosti`. Replaced rows cannot be
  renewed again from the dashboard.
- Schema step: `scripts/postgres_revize_replacement_link.sql` was applied to
  PostgreSQL on 2026-08-24, and the follow-up schema check confirmed the new
  column, foreign key, check constraint, and index exist.
- Changed local source for this task:
  `moduly/evidence/revize/database/models.py`,
  `services/api/services/revize_admin.py`,
  `services/api/routes/admin.py`,
  `moduly/apps/dashboard/api_client.py`,
  `moduly/apps/dashboard/revize_shared.py`,
  `moduly/apps/dashboard/pages/28_revize.py`,
  `tests/test_dashboard_revize_shared.py`,
  `tests/test_dashboard_admin_write_api_client.py`,
  `tests/test_api_authorization_regression.py`, and
  `scripts/postgres_revize_replacement_link.sql`.
- Verification: targeted revize/API/auth tests returned `255 passed`.
  `git diff --check` returned no whitespace errors, only existing LF/CRLF
  normalization warnings.
- Not done: dashboard runtime has not yet been restarted after the schema and
  source change; no production revize row was intentionally changed.

### 2026-08-24 10:29 +02:00 - Pre-restart handoff: dashboard map WIP

- Reason for restart: user plans a workstation restart after iterative
  testing of the `Mapove podklady / Mapa` page layout and sidebar behavior.
- Current conversation state: the map edges now match the intended browser
  edges on the top, right, and bottom. The latest source change fixes the
  missing Streamlit sidebar arrows by keeping the header transparent/fixed and
  zero-height instead of `display:none`, and by fixing the collapsed-sidebar
  open control above the Leaflet iframe.
- Follow-up after restart: the first sidebar-arrow CSS still hid the open
  arrow because both project `.venv` and `.venv-production` use Streamlit
  1.57, which renders the collapsed-sidebar open control as
  `stExpandSidebarButton` inside `stToolbar`. The source now keeps
  `stToolbar` transparent, zero-height, and overflow-visible instead of
  hiding it, and fixes `stExpandSidebarButton` above the Leaflet iframe.
- Follow-up layout adjustment: after the arrow became visible, the collapsed
  sidebar state still left an unnecessarily wide white strip on the left. The
  source now sets normal map left padding to zero and applies only
  `--map-sidebar-toggle-gutter: 2.5rem` when `stExpandSidebarButton` is
  present; the arrow itself is fixed at `left: 0.25rem`.
- Follow-up Leaflet control adjustment: the first width alignment made both
  controls use the former wider `Filtry` width. The source now leaves the
  expanded Leaflet layer control at its natural content width, measures that
  width after rendering, and applies it only to `Filtry` through
  `--map-filter-panel-width`.
- Completed local source scope:
  - `Bez mapy` base layer renders overlays on a white background.
  - Leaflet owns base-layer, overlay, location, and visible-layer filter
    controls inside the map.
  - Hidden overlays lazy-initialize their GeoJSON on first `overlayadd`.
  - The in-map filter panel shows only currently visible filterable overlays
    and groups filters per layer.
  - Map-layer `style.conditionalStyle` supports old single conditions plus
    compound `all`/`any` rules; the `Mapove vrstvy` admin page can edit those
    modes.
  - GeoJSON property collection now includes conditional-style and configured
    filter columns needed by Leaflet, including boolean/string normalization
    fixes validated against `vodovodni_potrubi` and `vodovodni_uzly` use
    cases.
  - The Streamlit map page removes page padding, sizes the iframe and Leaflet
    map to the viewport height, and preserves sidebar controls above the map.
- Pending after restart/follow-up: browser-test the latest
  `stExpandSidebarButton` fix in both sidebar states. The expected collapsed
  left white gutter is now only about `2.5rem`, just enough for the sidebar
  open arrow. If the arrow still disappears after collapsing the sidebar,
  inspect whether the running production Streamlit frontend differs from
  local Streamlit 1.57 and adjust only the selector/positioning CSS. If the
  `Filtry` panel width still does not match the main layer panel, inspect the
  measurement feeding `--map-filter-panel-width` in `map_shared.py`; do not
  force the main Leaflet layer panel wider.
- Changed/uncommitted files at this handoff:
  `AGENTS.md`, `agents/decisions/DECISIONS.md`,
  `agents/history/SESSION_NOTES.md`,
  `moduly/apps/dashboard/map_shared.py`,
  `moduly/apps/dashboard/pages/35_mapove_vrstvy.py`,
  `moduly/apps/dashboard/pages/36_mapove_podklady.py`,
  `services/api/services/device_map.py`,
  `services/api/services/map_layers.py`,
  `tests/test_dashboard_map_page_layout.py`,
  `tests/test_dashboard_map_shared.py`, `tests/test_device_map_service.py`,
  `tests/test_map_layers_service.py`, and new
  `tests/test_dashboard_map_layers_admin.py`.
- Verification already run before restart:
  - `python -m pytest tests\test_dashboard_map_page_layout.py -q` returned
    `2 passed`.
  - The focused map regression set
    `tests\test_map_routes.py`, `tests\test_map_layers_service.py`,
    `tests\test_dashboard_map_shared.py`,
    `tests\test_dashboard_map_page_layout.py`,
    `tests\test_dashboard_map_layers_admin.py`,
    `tests\test_dashboard_navigation_config.py`,
    `tests\test_device_map_service.py`, and
    `tests\test_dashboard_responsive.py` returned `102 passed`.
  - AST syntax parsing for the touched map page/test passed.
  - `git diff --check` returned no whitespace errors, only expected LF/CRLF
    normalization warnings.
  - PyCharm lint on the map page reported only pre-existing weak/type
    warnings around `_layer_id`, `_request_header`, and
    `catalog_layer.get("filter_fields", [])`; no new CSS/layout warning was
    introduced.
- Deployment/runtime state: these changes are local working-tree source and
  are not committed yet. No database migration, production data write,
  credential change, cookie/token print, Caddy config change, or map bearer
  token exposure was made. The iframe JavaScript still receives no main API
  bearer token.
- Expected local post-restart runtime:
  - the startup Scheduled Task runs `start_api_dashboard.bat`;
  - FastAPI listens on `127.0.0.1:8000`;
  - Streamlit listens on `127.0.0.1:8001`;
  - the scheduler starts from `main.py`;
  - Caddy listens publicly on ports `80` and `443` and keeps its admin API on
    `127.0.0.1:2019`;
  - the local shared monitoring task `MonitoringLocalAgents` should continue
    on its five-minute schedule;
  - the separate supervision-center `MonitoringAgentTest` is not part of the
    local workstation restart, but later local health evidence can be
    correlated with its safe `--audit-state` output if needed.
- Post-restart verification checklist:
  1. Confirm expected listeners for `8000`, `8001`, `80`, `443`, and `2019`
     and confirm the scheduler process is running.
  2. Open `Health systemu` as an admin and verify API, Streamlit dashboard,
     scheduler, Caddy, startup task, expected listeners, and temporary
     listeners show safe/expected statuses.
  3. Verify dashboard routing through local Caddy TLS/SNI and with a real
     external client for `https://monitoring.armexholding.cz`; an on-host
     public-hostname timeout alone is not an outage on this multi-homed
     workstation.
  4. Log in through the normal dashboard flow and verify the authenticated
     session works after a browser refresh.
  5. Open `Mapove podklady / Mapa` and verify no top white gutter, no right
     margin, and no bottom margin.
  6. Test sidebar expanded and collapsed: the collapse/open arrows must stay
     visible and clickable, and the map must resize to the available width.
  7. Test map controls: `Bez mapy`, base-map switching, overlays,
     per-visible-layer filters, geolocation button, popups/photos where
     available, and repeated browser resize/sidebar toggles.
  8. Recheck the specific regression cases: `vodovodni_potrubi` filter
     `páteřní rozvod=True` must not hide all matching segments, and
     `vodovodni_uzly` filters `budova`/`patro` must not hide all matching
     nodes.

- 2026-08-24 dashboard map conditional-style handoff: map-layer
  `style.conditionalStyle` now supports compound rule conditions with `all`
  for AND and `any` for OR, while keeping old single
  `property`/`operator`/`value` rules valid. `Mapove vrstvy` admin can edit
  one-condition, AND, and OR style rules. Server and admin property-column
  collection recurse through compound conditions so referenced columns are
  automatically included in GeoJSON properties.
- 2026-08-24 dashboard map UI handoff: `Mapove podklady / Mapa` now uses a
  full-width Streamlit iframe with Leaflet-owned base-layer, overlay,
  location, and visible-layer filter controls. The map includes a `Bez mapy`
  white-base option; hidden overlays lazy-initialize their GeoJSON only when
  enabled, and the in-map filter panel shows only currently visible
  filterable layers grouped per layer. Streamlit still prepares the safe
  catalog/filter-options/features payload with bearer auth; iframe JavaScript
  receives no bearer token and does not call map feature/filter APIs directly.
- Active product work: `OPS-002`, the independent read-only scheduler
  monitoring agent.
- Remote `0.8.1-test` is deployed on the separate supervision center and runs
  continuously through the Windows Scheduled Task `MonitoringAgentTest`. The
  task owns the only continuous writer, runs as `SYSTEM`, and uses the
  project-local Python 3.14 virtual environment. Legacy alerts remain
  authoritative.
- Current pause point for the remote agent test: on 2026-08-21 the supervision
  station is running standalone commit
  `b6f4e047d59d14d0e34ac61c1a4e270b386f6ae9`
  (`Add automatic test delivery gate`) from
  `https://github.com/mtravnicekarmex/monitoring-agent-0.8.1.git`.
  `DELIVERY_AUTOMATION_ENABLED=true` is enabled in the remote local `.env`.
  This is still controlled test-only delivery: only `DELIVERY_TEST_RECIPIENT`,
  at most one due pending outbox item after a completed cycle, and no
  production recipients, provider execution, remediation, process control,
  alert suppression, or legacy-alert replacement.
- Latest supplied remote audit on 2026-08-21 after the start/restart check
  showed `MonitoringAgentTest` `Running`, audit contract 8, latest heartbeat
  `healthy`, nine latest observations, zero latest transport failures,
  `shadow_incidents.delivery_enabled=true`, `outbox_pending_count=0`,
  `outbox_sent_count=1`, `outbox_dead_letter_count=14`, and shadow update time
  `2026-08-21T11:08:28.897356+00:00`. The active state count remained 1,
  still tied to `endpoint:system_scheduler`; because pending outbox is zero,
  no immediate email should have been sent at activation. If that active
  scheduler incident later recovers, a recovery outbox item may be sent
  automatically to the configured test recipient.
- The 0.8.1 runtime uses the intentional clean
  `monitoring-agent-state-ops002` baseline. Env-v1 bridge recovery, the
  target scheduler-detail timezone restart, env-v2 nine-endpoint proof, and
  continuous Scheduled Task restoration all passed.
- On 2026-08-14 the latest audit-v7 heartbeat was `healthy` with nine
  observations and zero latest transport failures. The task was `Running`;
  `LastTaskResult=267009` / `0x41301` is the expected currently-running task
  status. Lifecycle was a clean open continuous run with no new
  concurrent-start, run-reentry, unclean, abandoned, incomplete, or overlap
  evidence.
- The standalone GitHub repository
  `https://github.com/mtravnicekarmex/monitoring-agent-0.8.1.git` is public
  on `master`; the active test-checkout identity is the commit pulled on the
  supervision station, currently
  `b6f4e047d59d14d0e34ac61c1a4e270b386f6ae9`. The user switched the test
  iteration workflow from per-change ZIP bundles to direct Git pulls. Treat
  the pulled Git commit hash as the active test-checkout identity; the
  original 0.8.1 ZIP manifest remains historical release evidence only.
- Roadmap items 1, 2, 3, 4, 5, and 6 are complete as of 2026-08-14; item 7 is
  complete as of 2026-08-17. Local source
  contains incident-rule version 1, bounded incident/outbox state,
  observation retention, pure report/programming-agent prompt rendering, and
  a disabled-by-default test-only Outlook delivery adapter, plus pure
  draft-only interpretation over confirmed incidents. The supervision station
  verified commit `5cfc5916d3e83cdcc1eecd34f3f2719d62ec351c`, loaded the
  configured test recipient only as a hash, prepared an isolated synthetic
  outbox/report, dry-ran one due item, and sent one explicitly confirmed
  synthetic test email through `send-due` with sanitized result
  `status="sent"`, `action="opened"`, `attempt_count=1`, and no error code.
  Independent center observation, real interpretation-provider execution,
  production delivery, and legacy-alert replacement remain separate later
  gates. Automatic delivery is now approved only for the controlled
  test-recipient runtime gate recorded above.
- After pulling commit `86ee42b058c74675976904c1e51a2f3677c5f138`, the
  supervision station reported `--check-config` valid with endpoint count 9,
  env contract 2, and mode `test`. Audit-v7 then reported 289 complete cycles,
  latest heartbeat `healthy`, nine latest observations, zero latest transport
  failures, valid endpoint/cycle order, valid retry/attempt bounds, clean open
  continuous lifecycle, and no new concurrent-start, run-reentry, unclean,
  abandoned, incomplete, or overlap evidence.
- After pulling commit `3e7b94e9045527a1254b10066a3a34493577f025`, the
  supervision station again reported `--check-config` valid with endpoint
  count 9, env contract 2, and mode `test`. Audit-v7 reported 323 complete
  cycles, latest heartbeat `healthy`, nine latest observations, zero latest
  transport failures, valid ordering/retry/timing, clean open continuous
  lifecycle, and no new lifecycle/writer anomalies.
- Local source on 2026-08-17 adds `monitoring_agent/runtime_shadow.py` and
  wires deterministic incident evaluation into the polling loop after each
  completed cycle. It persists bounded `incident_state.json`, emits sanitized
  `shadow_incidents`, and advances `--audit-state` to audit contract 8. It
  adds no `.env` key and does not enable automatic delivery, provider
  execution, remediation, process control, or legacy-alert replacement.
  Targeted runtime-shadow/agent tests passed with `91 passed`; the broader
  monitoring-agent matrix passed with `169 passed`. This was pushed to the
  standalone Git repository as commit
  `207fc1d38d066cdc642dc86bc0cc0b2b6c817cfc`
  (`Wire shadow incident persistence`) with 21-file Git manifest SHA-256
  `4011bb7de330b30371199123dca41aabaaddecd267293dadf990c91f57445287`. This
  exact commit did not become the final remote proof because activation found
  the env-v2 compatibility bug below.
- Remote activation of `207fc1d38d066cdc642dc86bc0cc0b2b6c817cfc` on
  2026-08-17 exposed a source bug before runtime-shadow proof: the Scheduled
  Task exited with `LastTaskResult=1`, and foreground `--once` reported
  `client setup error: external web URL is required by the endpoint set`.
  The remote `.env` was not missing a key; env contract 2 includes
  `MONITORING_AGENT_EXTERNAL_WEB_URL`, but `RuntimeSettings.load()` loaded
  that value only for env contract 3. Follow-up commit
  `e23f5f893d76951995a8b6df833e60aadb96a858` fixed and remote-proved the
  external web URL loading for env v2 and env v3.
- Follow-up standalone commit
  `e23f5f893d76951995a8b6df833e60aadb96a858`
  (`Load external web URL for env v2`) fixes that compatibility bug by loading
  `MONITORING_AGENT_EXTERNAL_WEB_URL` whenever the accepted env contract
  contains it, including env v2. The Git manifest still declares 21 runtime
  files and has SHA-256
  `b15c3d6288352c051a30e5693ea710b19b826d7c62bd6e803be0b79163e7d113`.
  Targeted env-v2/runner tests passed with `3 passed`; the broader
  monitoring-agent matrix passed with `169 passed`.
- Remote proof of `e23f5f893d76951995a8b6df833e60aadb96a858` completed on
  2026-08-17. `--check-config` returned env contract 2, endpoint count 9, and
  test mode. With the task stopped, foreground `--once` completed one
  nine-observation success cycle and created `incident_state.json`; audit-v8
  reported `shadow_incidents.present=true`, `mode="shadow_only"`,
  `delivery_enabled=false`, `state_count=0`, and `outbox_count=0`. After
  restarting `MonitoringAgentTest`, the task was `Running`; audit-v8 reported
  latest heartbeat `healthy`, nine latest observations, zero latest transport
  failures, current-run observation count 27, and shadow state updated at
  `2026-08-17T07:00:53.832229+00:00`. Retained lifecycle/sequence findings
  `unclean_restart_count=2`, `start_while_prior_run_open_count=2`,
  `abandoned_unclosed_run_count=1`, and `cycle_sequence_valid=false` are
  planned activation artifacts from the stopped long-running process and
  foreground `--once`.
- Local item-7 follow-up on 2026-08-17 adds
  `monitoring_agent/shadow_pilot_cli.py` plus parser/export helpers. It
  exports comparable monitoring-agent events from an explicit
  `incident_state.json`, consumes supplied sanitized `legacy_alert` event
  JSON, and writes operator-requested JSON/Markdown comparison output for a
  reviewed period. It does not read `.env`, inspect production DBs or
  mailboxes, poll endpoints, send email, claim outbox items, call providers,
  mutate state, control processes, remediate, or suppress/replace alerts.
  Local verification passed with `13 passed` for focused shadow-pilot tests,
  `159 passed` for `tests/test_monitoring_agent*.py`, Python compileall, and
  `git diff --check` with line-ending warnings only. The standalone GitHub
  repository was pushed to commit
  `3c6502c74d478a7518d3bbc37f7799951bbbaba4`
  (`Add shadow pilot file comparison CLI`) with 22-file Git manifest SHA-256
  `f10e0392b2e294956f522f62df270859fad7c153ba4dee6a7fbac2fbba760c11`.
  The supervision station pulled and verified this commit on 2026-08-17:
  `--check-config` returned env contract 2, endpoint count 9, and test mode;
  audit-v8 reported latest heartbeat `healthy`, nine latest observations,
  zero latest transport failures, current-run observation count 315, and
  `shadow_incidents.present=true`, `mode="shadow_only"`,
  `delivery_enabled=false`, `state_count=0`, `outbox_count=0`, updated at
  `2026-08-17T07:34:19.759021+00:00`. Retained lifecycle/sequence findings
  remain the planned activation artifacts from the earlier stopped process
  and foreground `--once`.
- Local legacy input preparation on 2026-08-17 adds
  `scripts/export_database_availability_shadow_events.py`, a read-only
  sanitizer/exporter for delivered rows in
  `core/scheduler/data/database_availability.sqlite3`. It maps
  `unavailable`/`recovered` to `alerted`/`resolved` for
  `endpoint:system_database`, omits raw `reason` text, does not read `.env`,
  does not call the email backend, and does not mutate the store. Local
  inspection found six delivered historical DB-availability events:
  MSSQL unavailable/recovered on 2026-06-13, PostgreSQL
  unavailable/recovered on 2026-06-13, and PostgreSQL
  unavailable/recovered on 2026-07-18. No matching scheduler/runtime
  alert/error patterns were found in current scheduler logs during the
  active shadow-runtime period. Exporter/CLI/shadow tests passed with
  `15 passed`; compileall passed for the exporter and its test.
- Remote no-event baseline comparison on 2026-08-17 covered the reviewed
  period `2026-08-17T07:00:00+00:00 <= event <
  2026-08-17T07:35:00+00:00`. The supervision station exported agent events
  from `incident_state.json`, used an explicitly empty sanitized
  `legacy_alert` event file, and ran `shadow_pilot_cli compare`. The generated
  report at `2026-08-17T07:52:10.639549+00:00` stayed
  `mode="shadow_only"` and reported zero matched detections, zero
  agent-only/legacy-only detections, zero matched recoveries, zero
  agent-only/legacy-only recoveries, zero duplicates, and zero blind spots.
  This proves the healthy current-alert no-event baseline.
- Remote synthetic comparison mechanics proof on 2026-08-17 covered the
  file-only period `2026-08-17T08:00:00+00:00 <= event <
  2026-08-17T09:00:00+00:00`. The generated report at
  `2026-08-17T08:07:12.386903+00:00` reported matched detections 1,
  agent-only detections/false positives 1, legacy-only detections/false
  negatives 1, matched recoveries 1, recovery mismatches 0, duplicates 0/0,
  blind spots 0/0/0, and both confirmation and recovery delay as agent later
  by 60 seconds. The safety boundary remained explicit: legacy alerts remain
  authoritative and no alert may be replaced, disabled, rerouted, or
  downgraded without separate approval. This completes item 7 without waiting
  for or inducing an operational incident.
- Roadmap item 8 started on 2026-08-17 with the first local data-bearing
  agent: `local_monitoring_agents/database_availability.py`. The agent reads
  the local scheduler `database_availability.sqlite3` store in SQLite
  read-only mode, writes bounded sanitized agent-owned state under the
  ignored `.local-monitoring-agent-state/` directory with its own writer lock,
  and exposes only aggregate service counts/statuses through the authenticated
  monitoring facade route
  `/api/v1/monitoring/health/local-agents/database-availability`. The direct
  local one-shot run returned sanitized `status="ok"`, `service_count=2`,
  `pending_event_count=0`, `unavailable_service_count=0`, and
  `stale_service_count=0`. No `.env` key, email delivery, provider execution,
  scheduler/application mutation, process control, remediation, raw reason
  text, service labels, SQLite path, SQL, or alert replacement was added.
  Targeted local-agent/facade tests passed with `19 passed`; compileall passed.
- Item 8 continued on 2026-08-17 with a controlled scheduling helper for the
  first local agent and a second local data-bearing agent:
  `local_monitoring_agents/scheduler_metrics.py`. The DB-availability task
  helper `scripts/register_database_availability_local_agent_task.ps1`
  registers a limited current-user recurring task with `IgnoreNew`, working
  directory set to the project root, and a two-minute execution limit; it does
  not start/stop/unregister tasks or read `.env`. The scheduler-metrics agent
  reads `core/scheduler/logs/scheduler_metrics.json` read-only, interprets
  naive scheduler timestamps as Europe/Prague local time, normalizes raw job
  `last_status` into bounded classes, writes sanitized agent-owned state under
  `.local-monitoring-agent-state/`, and exposes only safe aggregate fields at
  `/api/v1/monitoring/health/local-agents/scheduler-metrics`. The real local
  one-shot returned `status="degraded"`, `scheduler_running=true`,
  `job_count=51`, `success_count_24h=2594`, `failure_count_24h=0`,
  `error_job_count=2`, and `degraded_job_count=0`; this is fail-visible
  evidence of historical last-error job states, not a 24h failure count. No
  labels, descriptions, raw skipped reasons, logs, paths, `.env`, delivery,
  provider execution, mutation, process control, remediation, or alert
  replacement was added. Targeted local-agent/facade/shadow tests passed with
  `40 passed`; compileall passed. Item 8 remains open for controlled local
  scheduling/facade polling proof before any item-9 orchestrator work.
- Controlled local Scheduled Task proof for the first item-8 local agent
  completed on 2026-08-17. `MonitoringDatabaseAvailabilityLocalAgent` did not
  previously exist, was registered by
  `scripts/register_database_availability_local_agent_task.ps1` with the
  project `.venv` Python, project-root working directory, current-user limited
  principal, `IgnoreNew`, `StartWhenAvailable`, five-minute repetition, and a
  two-minute execution limit. A manual `Start-ScheduledTask` run finished with
  `LastTaskResult=0`. The first automatic trigger ran at
  `2026-08-17 13:23:21 +02:00`, finished with `LastTaskResult=0`, had
  `NumberOfMissedRuns=0`, and scheduled the next run for
  `2026-08-17 13:28:21 +02:00`. The facade aggregate immediately after the
  scheduled run was `status="ok"`, `service_count=2`,
  `pending_event_count=0`, `unavailable_service_count=0`, and
  `stale_service_count=0`. No remote polling set, remote `.env`, delivery,
  provider execution, scheduler/application mutation, process control,
  remediation, or alert replacement changed.
- The item-8 runtime direction was then changed to a shared local runner for
  multiple agents rather than one Scheduled Task per agent.
  `scripts/run_local_monitoring_agents.py` now runs approved local agents in
  deterministic order, currently DB availability and scheduler metrics, while
  each agent keeps its own state file and writer lock. The runner returns a
  sanitized aggregate `local_monitoring_agents_cycle`; agent-reported
  `degraded` or `error` is monitoring evidence and does not make the runner
  fail. Runner failure is reserved for execution/schema exceptions.
  `scripts/register_local_monitoring_agents_task.ps1` can register the shared
  runner as a limited current-user recurring task with `IgnoreNew`,
  project-root working directory, and a three-minute execution limit.
  It was parsed successfully. Manual shared-runner proof against real local
  sources returned overall `status="degraded"` with DB availability
  `status="ok"` and scheduler metrics `status="degraded"`,
  `scheduler_running=true`, `job_count=51`, `success_count_24h=2594`,
  `failure_count_24h=0`, `error_job_count=2`, and `degraded_job_count=0`.
  Verification returned `43 passed`, shared registrar parse OK, and compileall
  passed.
- Controlled migration to the shared local task completed on 2026-08-17.
  `MonitoringDatabaseAvailabilityLocalAgent` was stopped/removed and verified
  absent. `MonitoringLocalAgents` was registered with project `.venv` Python,
  project-root working directory, current-user limited principal, `IgnoreNew`,
  `StartWhenAvailable`, five-minute repetition, and a three-minute execution
  limit. A manual run completed at `2026-08-17 13:41:50 +02:00` with
  `LastTaskResult=0`. The first automatic trigger ran at
  `2026-08-17 13:42:32 +02:00` with `LastTaskResult=0`,
  `NumberOfMissedRuns=0`, and next run `2026-08-17 13:47:32 +02:00`. The
  sanitized facade projection after the scheduled run reported DB availability
  `status="ok"`, `service_count=2`, `pending_event_count=0`,
  `unavailable_service_count=0`, `stale_service_count=0`, and scheduler
  metrics `status="degraded"`, `scheduler_running=true`, `job_count=51`,
  `success_count_24h=2594`, `failure_count_24h=0`, `error_job_count=2`,
  `degraded_job_count=0`; both local-agent projections had no evidence gaps.
  Item 8 local-agent runtime proof is complete. No remote polling set, remote
  `.env`, delivery, provider execution, scheduler/application mutation,
  process control, remediation, or alert replacement changed.
- Roadmap item 9 design was prepared and accepted on 2026-08-17 in
  `../plans/monitoring/MONITORING_ORCHESTRATOR_DESIGN.md` and referenced from
  the supervision-center architecture. The draft is based on three verified
  agent surfaces: the remote external monitoring agent, the DB-availability
  local agent, and the scheduler-metrics local agent. It inventories shared
  contracts for stable agent identity, bounded status vocabulary,
  freshness/staleness, evidence gaps, safe aggregate projections,
  lifecycle/single-writer proof, incident/report references, and shadow
  comparison. The proposed v1 orchestrator is supervision-center-local and
  read-only: it may correlate center-owned audit summaries, file-only
  sanitized snapshots, and later separately approved GET-only facade reads.
  The user approved purpose/scope, evidence baseline, shared contracts,
  non-goals, placement/data flow, registry and snapshot contract, correlation
  rules, failure isolation, and pilot sequence. Roadmap item 9 is complete.
  The next approved implementation scope is file-only/shadow-only
  orchestrator CLI over sanitized sample snapshots. No runtime orchestrator,
  live polling, scheduling, polling-set change, `.env` change, delivery,
  provider execution, process control, remediation, or alert replacement was
  added.
- The approved item-9 file-only CLI scope was implemented locally on
  2026-08-17. `monitoring_agent/orchestrator.py` adds the static registry,
  normalized `AgentSnapshot`, status/freshness/evidence-gap/count handling,
  sanitized payload digests, bounded correlation findings, duplicate-key
  fail-closed validation, `.env` source rejection, and the approved v1
  correlation rules. `monitoring_agent/orchestrator_cli.py` adds
  `python -m monitoring_agent.orchestrator_cli run` over supplied sanitized
  files only. Supported payload kinds are `agent_snapshot_v1`,
  `local_agent_facade_v1`, and `remote_agent_audit_v8`. Verification returned
  `8 passed` for `tests/test_monitoring_agent_orchestrator.py` and
  `49 passed` for the focused orchestrator/shadow/local-agent/facade set.
  This source was later extended by the 2026-08-18 remote-audit timestamp
  wrapper. No live polling, scheduling, remote `.env` or polling-set change,
  delivery, provider execution, process control, remediation, or alert
  replacement was added.
- Item 9 remote-audit timestamp wrapper was added locally on 2026-08-18.
  `monitoring_agent/orchestrator_export_cli.py` provides
  `python -m monitoring_agent.orchestrator_export_cli wrap-remote-audit` for
  file-only wrapping of supplied sanitized remote `--audit-state` JSON with
  `captured_at`. It accepts file or stdin input, rejects `.env` paths and
  non-`agent_state_audit` payloads, and writes only a copied wrapped JSON
  output. The orchestrator remote-audit parser now uses `captured_at` before
  falling back to `checked_at` or `generated_at`.
- Item 9 local-only file preflight ran on 2026-08-18. The shared local runner
  refreshed local sanitized state and returned DB availability `status="ok"`
  plus scheduler metrics `status="degraded"`, `failure_count_24h=0`,
  `error_job_count=2`, and `job_count=51`.
  `scripts/export_monitoring_orchestrator_local_inputs.py` exported local
  facade aggregate snapshots to
  `artifacts/monitoring/orchestrator/2026-08-18-file-only-pilot/`, and
  `python -m monitoring_agent.orchestrator_cli run` over the local-only
  registry wrote `orchestrator-local-preflight.json` and
  `orchestrator-local-preflight.md`. The result was `status="degraded"` with
  two fresh sources, no evidence gaps, and correlation
  `scheduler_historical_error_states_no_recent_failures`. This is not the
  full three-surface pilot; the current remote `--audit-state` JSON from the
  supervision station is still required.
- Item 9 full three-surface file-only pilot completed on 2026-08-18. The
  supervision station supplied a sanitized audit-v8 `--audit-state` JSON. The
  full registry consumed `external_health`, `database_availability`, and
  `scheduler_metrics` from files only and wrote
  `artifacts/monitoring/orchestrator/2026-08-18-file-only-pilot/orchestrator-full-pilot.json`
  plus `.md`. Result: three fresh sources, two `ok` sources, one `degraded`
  source, no unavailable/error/invalid/stale sources, and overall
  `status="degraded"`. `external_health` was `ok` with evidence gaps
  `heartbeat_transition_history_not_persisted` and `source_timestamp_missing`;
  the latter is expected for raw `--audit-state` JSON because it has no
  generated/checked timestamp. DB availability was `ok` with no evidence gaps.
  Scheduler metrics was `degraded` with no evidence gaps,
  `failure_count_24h=0`, `error_job_count=2`, and `job_count=51`. The only
  correlation was `scheduler_historical_error_states_no_recent_failures`.
  Remote latest heartbeat was healthy with nine latest observations and zero
  latest transport failures; shadow incidents remained `mode="shadow_only"`
  and `delivery_enabled=false`, with two pending outbox intents. No live
  polling, deployment, scheduling, remote `.env` or polling-set change,
  delivery, provider execution, process control, remediation, or alert
  replacement was added.
- Item 9 captured-audit rerun completed on 2026-08-18. The same supplied
  remote audit was wrapped with `captured_at` and the file-only pilot was
  rerun, writing
  `artifacts/monitoring/orchestrator/2026-08-18-file-only-pilot/orchestrator-full-pilot-captured.json`
  plus `.md`. Result: overall `status="degraded"` remained unchanged,
  `external_health status="ok"` retained only
  `heartbeat_transition_history_not_persisted`,
  `database_availability status="ok"` had no evidence gaps, and
  `scheduler_metrics status="degraded"` had no evidence gaps with correlation
  `scheduler_historical_error_states_no_recent_failures`. Verification
  returned `18 passed` for focused orchestrator/export/helper tests,
  `190 passed` for the broader monitoring-agent/local-agent set, Python
  compileall passed, and `git diff --check` passed.
- Standalone GitHub commit
  `f6583d80a77695b3f4a094337251c6835b389b59` was pushed to `master` on
  2026-08-21 to make the item-9 file-only orchestrator wrapper available to
  the supervision station through the established `git pull` workflow. The
  commit adds `monitoring_agent/orchestrator.py`,
  `monitoring_agent/orchestrator_cli.py`,
  `monitoring_agent/orchestrator_export_cli.py`, updates
  `monitoring_agent/README.md`, and regenerates `manifest.json` plus
  `manifest.sha256`. The Git manifest now declares 25 runtime files and has
  SHA-256 `37e2967efa4edbf5cfcfdeaa5a9bb8e073ef417fd2499ed058cf7085a8daf61b`.
  A temporary standalone checkout compiled, the wrapper help loaded, a sample
  stdin wrap produced `captured_at`, and every manifest-declared file hash
  matched. The supervision station then verified the same commit:
  `git rev-parse HEAD` returned
  `f6583d80a77695b3f4a094337251c6835b389b59`,
  `run_monitoring_agent.py --check-config` returned endpoint count 9, env
  contract 2, and mode `test`, and
  `monitoring_agent.orchestrator_export_cli wrap-remote-audit` wrote
  `remote-audit.json` with `event="agent_state_audit"`,
  `audit_contract_version=8`, and
  `captured_at="2026-08-21T05:21:19.603716Z"`.
- Follow-up continuous-runtime sample on 2026-08-21, taken after a
  180-second wait on the supervision station, showed `MonitoringAgentTest`
  `State=Running` and audit contract 8. Latest heartbeat was `healthy` with
  nine latest observations, zero latest transport failures, and matches to
  the last complete cycle/run. Endpoint order and retry/attempt contracts were
  valid, with no in-progress or incomplete observations. Current-run
  observation count was 9,999, latest complete-cycle count was 1,111, and
  timing stayed within the configured 94.5-second cycle budget. Retained
  lifecycle artifacts increased to `unclean_restart_count=3`,
  `start_while_prior_run_open_count=3`, and
  `abandoned_unclosed_run_count=2`; current lifecycle history remained valid,
  single-writer history was valid, and there was no concurrent start,
  run-reentry, overlap, or process-run transition evidence in the current
  sample. Shadow incidents remained `mode="shadow_only"` and
  `delivery_enabled=false`, with `active_state_count=1`, `resolved_state_count=2`,
  `outbox_pending_count=11`, and update time
  `2026-08-21T05:28:14.530041+00:00`. Treat the active/pending shadow counts
  as follow-up evidence for analysis, not as delivery authorization.
- Follow-up sanitized incident-state inspection on 2026-08-21 explained the
  active shadow count. The only active state was
  `endpoint:system_scheduler`, opened at
  `2026-08-20T00:17:37.512339+02:00`, last observed at
  `2026-08-21T07:38:37.446088+02:00`, with
  `last_reason="endpoint_payload_status:degraded"`, `failure_count=1807`,
  and zero recovery confirmations. The user identified the operational source
  as the last two days' midnight `daily_job` failure in
  `SOFTLINK_save_to_database_all`. Outbox aggregation showed only one pending
  `opened` intent for `endpoint:system_scheduler`; the other pending intents
  belong to older `system_runtime` and `target_wide_outage` transitions. This
  is shadow-only evidence and not repeated email delivery.
- 2026-08-21 source review of the SOFTLINK failure found the direct failure in
  `moduly/mereni/elektromery/SOFTLINK/SOFTLINK_data_z_dotazu.py`: after
  submitting the SOFTLINK login form, Playwright waited 30 seconds for visible
  `text=Odhlásit` and timed out on both 2026-08-20 and 2026-08-21. The
  preflight database checks were healthy, so this was a SOFTLINK login/session
  problem, not a scheduler/database-lock problem. The user confirmed the
  SOFTLINK credentials changed. Source was updated so scheduled `daily_job`
  runs only `meteo_sync` while the SOFTLINK measurement import and
  `elektromery_softlink_monitoring_import` are paused and removed from the
  manual scheduler registry. `daily_job` now uses an independent-step runner
  that continues after a failed independent step and raises one aggregate
  scheduler error after attempting all configured steps. `SOFTLINK_save_to_database_all()`
  lazy-loads SOFTLINK credential-dependent modules only when explicitly called.
  Return gate: rework `SOFTLINK_data_z_dotazu.py` to the robust
  saved-session/API-validation pattern already used in
  `SOFTLINK_data_zarizeni.py`, then re-add the paused scheduler steps after
  login verification. Verification:
  `.venv\Scripts\python.exe -m pytest tests\test_scheduler.py -q` returned
  `58 passed`; `py -3.14 -m py_compile` passed for the touched scheduler
  modules/tests; `git diff --check` passed with line-ending normalization
  warnings only.
- Standalone commit
  `601a50587c73627835d4860b2212a82a92670f12`
  (`Collapse redundant incident updates`) was pushed to
  `https://github.com/mtravnicekarmex/monitoring-agent-0.8.1.git` on
  2026-08-21. It keeps incident state and outbox behavior unchanged but
  collapses redundant unchanged `updated` transition records so long-running
  active incidents do not evict meaningful history. It also updates the
  recommended steady-state `.env.example` profile to
  `MONITORING_AGENT_POLL_INTERVAL_SECONDS=300.0` and
  `MONITORING_AGENT_POLL_JITTER_SECONDS=30.0`, matching the user's remote
  `.env` change, and regenerates the 25-file Git manifest with SHA-256
  `07e08ccd56275a30e0169b863c60aee07241ba2f1c7126fb19989382c2c1a349`.
  Local verification returned `14 passed` for incident-store/runtime-shadow
  tests, `128 passed` for the broader monitoring-agent focused set,
  standalone compileall passed, and a line-ending-tolerant manifest check
  passed. The supervision station then pulled and verified this commit:
  `git rev-parse HEAD` returned
  `601a50587c73627835d4860b2212a82a92670f12`, `--check-config` returned
  endpoint count 9, env contract 2, and mode `test`, and audit contract 8
  reported `poll_interval_seconds=300.0`,
  `poll_jitter_seconds=30.0`, latest heartbeat `healthy`, and zero latest
  transport failures. The first audit after pull still reflected retained
  60-second runtime history, so the Scheduled Task was stopped; the process
  check found no remaining agent process. After restart and a 420-second wait,
  the audit showed a new 310.977-second scheduled interval inside the
  332-second allowed maximum, while `MonitoringAgentTest` remained `Running`.
  A transition-compaction check at `2026-08-21T10:02:52.185543+02:00`
  showed the last repeated `endpoint:system_scheduler` unchanged `updated`
  record at `2026-08-21T08:15:17.351985+02:00`, before the restarted
  300-second runtime, and no further unchanged scheduler `updated` records in
  the recent history.
- 2026-08-21 controlled alert-email test progression: standalone commit
  `19919303fe50a280ca7e2c84b10c9a66887c9f05` added sanitized
  `delivery_cli review-outbox`, and commit
  `7390aeb03303736a34d924dc6c229ab85bb1c1d5` added `skip-outbox`.
  The supervision station first reviewed 15 due pending items, then sent one
  manually confirmed test email for
  `incident-report:v1:endpoint:system_scheduler:opened:2026-08-19T22:17:37.512339+00:00`
  using `send-due --confirm SEND_TEST_DELIVERY`. The sanitized result was
  `status="sent"`, `action="opened"`, `attempt_count=1`, and no error code.
  Afterward the remaining 14 historical pending outbox intents were
  operator-skipped with `skip-outbox --confirm SKIP_PENDING_OUTBOX`; their
  terminal state became `dead_letter` with
  `last_error_code="operator_skipped"`. A follow-up `review-outbox` showed
  `due_pending_count=0`, `status_counts={"dead_letter":14,"sent":1}`.
  The task was restarted and audit-v8 remained healthy with
  `outbox_pending_count=0`, `outbox_dead_letter_count=14`,
  `outbox_sent_count=1`, `delivery_enabled=false`, and one active
  `endpoint:system_scheduler` state.
- Standalone commit
  `b6f4e047d59d14d0e34ac61c1a4e270b386f6ae9`
  (`Add automatic test delivery gate`) was pushed on 2026-08-21. It adds
  `monitoring_agent/runtime_delivery.py`, reads the explicit non-
  `MONITORING_AGENT_` gate `DELIVERY_AUTOMATION_ENABLED`, wires runtime
  delivery after completed polling cycles, refreshes the shadow summary after
  sent/failed delivery attempts, and documents controlled automatic
  test-only delivery. It sends at most one due pending outbox item per cycle,
  only to `DELIVERY_TEST_RECIPIENT`, using existing Outlook test credentials
  and sanitized deterministic report text generated from `incident_state.json`.
  It does not add production recipients, provider execution, monitored-target
  mutation, remediation, process control, alert suppression, or legacy-alert
  replacement. The standalone Git manifest declares 26 files and has SHA-256
  `429fac118d8e67bbadd8e1b53b55154953eba0a07aafd1225ec3ed40f68371cc`.
  Local verification passed with 19 runtime-delivery/shadow/delivery tests,
  89 main monitoring-agent tests, compileall, standalone env-v2
  `--check-config`, and fake-transport smoke proof that one due outbox item is
  marked `sent`.
- The supervision station pulled commit
  `b6f4e047d59d14d0e34ac61c1a4e270b386f6ae9`, validated config, enabled
  `DELIVERY_AUTOMATION_ENABLED=true` in the local `.env`, and restarted
  `MonitoringAgentTest`. The latest supplied audit on 2026-08-21 reported
  `MonitoringAgentTest` `Running`, audit contract 8, latest heartbeat
  `healthy`, nine latest observations, zero latest transport failures,
  `shadow_incidents.mode="shadow_only"`,
  `shadow_incidents.delivery_enabled=true`, `active_state_count=1`,
  `resolved_state_count=2`, `outbox_count=15`, `outbox_pending_count=0`,
  `outbox_sent_count=1`, `outbox_dead_letter_count=14`, and update time
  `2026-08-21T11:08:28.897356+00:00`. No immediate automatic email is
  expected because pending outbox is zero. If the active
  `endpoint:system_scheduler` incident later recovers, the recovery intent is
  expected to be sent automatically to the configured test recipient only.
  Retained lifecycle counters increased after the controlled stop/start work
  (`unclean_restart_count=7`, `start_while_prior_run_open_count=7`,
  `abandoned_unclosed_run_count=6`), but the current audit still showed no
  concurrent start, no run reentry, and no overlap evidence.
- While the Scheduled Task is running, do not start foreground continuous mode
  or `--once` against the same state. `--check-config` and `--audit-state`
  remain safe concurrent commands.

## Latest runtime verification

The read-only check after the 2026-08-05 restart found:

- Windows booted at `2026-08-05 08:13:22 +02:00` and startup task
  `API_dashboard_caddy` ran at `08:13:32` with result 0;
- listeners 80, 443, 2019, 8000, 8001, and tailnet-only 9443 were present;
  temporary listeners 8010/8011 were absent;
- local FastAPI live/ready, Streamlit health, and Caddy admin returned HTTP
  200, while the unauthenticated monitoring facade returned HTTP 401;
- tracked and deployed Caddyfile hashes matched;
- scheduler heartbeat was current and the 08:35 quarter-hour, database,
  import, plynomery, and kalorimetry steps were successful with zero failures
  in the preceding 24 hours.

The supervision-center verification completed on 2026-08-06:

- `MonitoringAgentTest` started automatically after boot and remained
  `Running` as one logical `SYSTEM` agent;
- the task definition, interpreter, working directory, startup trigger,
  duplicate suppression, and restart settings matched the reviewed contract;
- postboot state advanced from 1,036 to 1,162 complete cycles and recovered
  from transient connection errors/timeouts to a healthy four-observation
  heartbeat;
- audit sequence, endpoint order, retry bounds, lifecycle consistency, and
  latest-heartbeat consistency passed.

Treat these as dated observations, not guarantees of current runtime health.

## History index

- [Monitoring-agent rollout through 2026-09-09](archive/MONITORING_AGENT_ROLLOUT_THROUGH_2026-09-09.md)
  records the observer deployments, contracts, and standalone repository proofs.
- [Water-meter reference rollout on 2026-10-12](archive/VODOMERY_REFERENCE_2026-10-12.md)
  records the rehearsal, migration, approvals, and first live cycle.

- `archive/LEGACY_PREAMBLE.md`: original baseline, architecture snapshot,
  cleanup list, completed shared-prediction checklist, and templates that
  preceded the old monolithic session log.
- `archive/2026-06.md`: 98 session entries dated 2026-06-05 through
  2026-06-26.
- `archive/2026-07.md`: 173 session entries dated 2026-07-07 through
  2026-07-30.

Monthly archives are immutable historical evidence. Corrections belong in a
new current entry or durable decision, not in silent archive rewrites.

## Recording new work

For substantive sessions:

1. Update the applicable work index.
2. Add or supersede a durable decision when architecture, product behavior, or
   workflow changes.
3. Append only a concise current handoff here when future sessions need facts
   not already captured by `AGENTS.md`, decisions, plans, or work indexes.
4. Move accumulated dated entries into a monthly archive through the verified
   archival workflow before this file becomes a long-running journal again.

Restart handoffs must follow `templates/RESTART_HANDOFF.md`.
General session entries may use `templates/SESSION_ENTRY.md`.

## Pending restart handoff

The 2026-08-21 10:31 +02:00 restart handoff below is historical. The later
remote-agent state supersedes it: current supervision-station checkout is
`b6f4e047d59d14d0e34ac61c1a4e270b386f6ae9`,
`DELIVERY_AUTOMATION_ENABLED=true`, `MonitoringAgentTest` is running healthy,
and the outbox has `pending=0`, `sent=1`, `dead_letter=14`.

### 2026-08-21 10:31 +02:00 - Pre-restart handoff

Reason for restart:

- User-requested controlled Windows workstation restart to load the scheduler
  source change that pauses SOFTLINK electric-meter imports, keeps midnight
  `daily_job` on `meteo_sync` only, and makes independent `daily_job` steps
  continue after a failed independent step before raising one aggregate error.
- After restart, continue work on the remote supervision-station monitoring
  agent; do not broaden its delivery, provider, process-control, or
  alert-replacement boundary.

Current task and conversation state:

- Completed: diagnosed the last two midnight `daily_job` failures as a
  SOFTLINK login/session problem in
  `moduly/mereni/elektromery/SOFTLINK/SOFTLINK_data_z_dotazu.py`, where
  Playwright timed out waiting for visible `text=Odhlásit` after login
  submission on 2026-08-20 and 2026-08-21. The user confirmed changed
  SOFTLINK credentials.
- Completed: paused `SOFTLINK_save_to_database_all` and
  `elektromery_softlink_monitoring_import` from scheduled/manual scheduler
  execution. `daily_job` now contains only `meteo_sync`; SOFTLINK imports are
  lazy-loaded only if `SOFTLINK_save_to_database_all()` is explicitly called.
- Completed: scheduler regression verification passed:
  `.venv\Scripts\python.exe -m pytest tests\test_scheduler.py -q` returned
  `58 passed`; `py -3.14 -m py_compile` passed for touched scheduler modules
  and tests; `git diff --check` passed with line-ending normalization
  warnings only.
- Pending after restart: verify that the running scheduler process loaded the
  new source and that `daily_job` registry state is `Meteo sync.` with no
  SOFTLINK manual entries. The old `daily_job` error in scheduler metrics may
  remain visible until a later successful scheduled or separately approved
  manual `daily_job` run updates those metrics.
- First action after restart: read `AGENTS.md`,
  `agents/decisions/DECISIONS.md`, and this handoff; run
  `git status --short`; confirm the Windows boot time is after
  `2026-08-21 10:31 +02:00` and the startup task ran after that boot before
  checking services.

Remote supervision-station monitoring-agent state:

- Historical remote checkout at the time of this restart handoff:
  `601a50587c73627835d4860b2212a82a92670f12` in
  `https://github.com/mtravnicekarmex/monitoring-agent-0.8.1.git`. Do not use
  this as the current checkout after the later automatic-test-delivery
  activation; use `b6f4e047d59d14d0e34ac61c1a4e270b386f6ae9`.
- Remote config proof after pull: `--check-config` returned endpoint count 9,
  env contract 2, and mode `test`.
- Remote runtime proof after the explicit stop/no-process/start/wait cycle:
  `MonitoringAgentTest` was `Running`; audit contract 8 reported
  `poll_interval_seconds=300.0`, `poll_jitter_seconds=30.0`, latest heartbeat
  `healthy`, nine latest observations, and zero latest transport failures.
  The new observed scheduled interval was 310.977 seconds, inside the
  332-second allowed maximum.
- Remote state compaction proof: the transition check at
  `2026-08-21T10:02:52.185543+02:00` retained 2,000 bounded transition
  records and showed no new repeated unchanged
  `endpoint:system_scheduler` `updated` records after the restarted
  300-second runtime began.
- Historical latest known shadow state at the time still had
  `delivery_enabled=false`, `mode="shadow_only"`, one active
  `endpoint:system_scheduler` incident tied to the old SOFTLINK-backed
  `daily_job` failure, and pending outbox items. This was superseded later on
  2026-08-21 by the review/send/skip cleanup and automatic test-delivery
  activation: current known outbox counts are `pending=0`, `sent=1`,
  `dead_letter=14`, with `delivery_enabled=true`.
- While `MonitoringAgentTest` is running, safe concurrent commands remain
  `--check-config` and `--audit-state`. Do not start foreground continuous
  mode or `--once` against the same state unless the task is intentionally
  stopped and that action is separately approved.
- The local workstation restart may briefly produce remote target degradation
  while FastAPI/Streamlit/Caddy/scheduler are unavailable. Treat that as
  expected restart evidence if it aligns with the restart window. Do not treat
  retained lifecycle/sequence counters by themselves as current second-writer
  proof.

Working tree and deployment:

- `git status --short` is intentionally dirty. Existing monitoring-agent,
  local-agent, orchestrator, facade, docs, artifacts, and tests remain in the
  working tree; do not reset, delete, revert, or overwrite unrelated changes.
- Relevant new scheduler files for this restart:
  `core/scheduler/scheduler.py`, `core/scheduler/job_schedule.py`, and
  `tests/test_scheduler.py`.
- Relevant documentation updates:
  `AGENTS.md`, `agents/history/SESSION_NOTES.md`,
  `agents/work/ACTIVE.md`,
  `agents/plans/monitoring/MONITORING_AGENT_REPORTING_LAYER_HANDOFF.md`, and
  `agents/decisions/DECISIONS.md` (`DEC-147`).
- No Caddy configuration change is part of this restart. No `.env` change is
  required by the scheduler pause itself. SOFTLINK credentials remain a
  separate user-managed issue.

Sensitive and runtime artifacts:

- Do not print, change, delete, or commit `.env`, SOFTLINK credentials,
  `lds_auth.json`, cookies/session JSON, bearer tokens, app passwords,
  recipient values, raw scheduler logs with secrets, raw meter rows, or raw
  operational database data.
- Do not change the remote station `.env` beyond the already-approved
  `DELIVERY_AUTOMATION_ENABLED=true` test-only gate; if a future value is
  needed, ask the user to add the named variable and describe its expected
  content.
- Do not manually claim or send monitoring-agent outbox items while the
  scheduled agent is running. Delivery is now enabled only through the
  approved automatic test-only gate; production delivery and legacy-alert
  replacement remain unauthorized.

Expected processes after restart:

- FastAPI/Uvicorn: one runtime on `127.0.0.1:8000`.
- Streamlit: one runtime on `127.0.0.1:8001`.
- Scheduler: one `main.py` runtime holding the scheduler process lock.
- Caddy: one runtime owning TCP 80/443 and `127.0.0.1:2019`.
- Local monitoring agents: `MonitoringLocalAgents` should continue as the
  shared local Scheduled Task for DB-availability and scheduler-metrics
  snapshots.
- Remote supervision station: `MonitoringAgentTest` should remain the
  independent remote observer; the local workstation restart does not require
  changing its code, `.env`, task registration, or delivery settings.

Expected application state:

- FastAPI live/ready: HTTP 200 after startup settles.
- Streamlit health: HTTP 200.
- Caddy admin on `127.0.0.1:2019`: reachable locally.
- Protected monitoring facade without bearer token: HTTP 401 JSON.
- Scheduler heartbeat: current after `main.py` is running.
- `daily_job` schedule description: `Meteo sync.`
- Manual scheduler registry: `meteo_sync` present;
  `SOFTLINK_save_to_database_all` and
  `elektromery_softlink_monitoring_import` absent.
- Existing `daily_job`/`SOFTLINK_save_to_database_all` metric errors from
  2026-08-20 and 2026-08-21 may remain until a successful active `daily_job`
  run updates the metrics. This is expected retained state, not proof that the
  new source still calls SOFTLINK.

Required post-restart checks:

1. Run `git status --short` and confirm no unexpected files appeared.
2. Confirm Windows boot time is after `2026-08-21 10:31 +02:00` and
   `API_dashboard_caddy` or the active startup task has a post-boot successful
   run.
3. Confirm one FastAPI listener on `127.0.0.1:8000`, one Streamlit listener on
   `127.0.0.1:8001`, Caddy listeners on 80/443 and admin on
   `127.0.0.1:2019`, and no duplicate scheduler process.
4. Check FastAPI live/ready, Streamlit health, local Caddy admin, and
   unauthenticated monitoring facade 401.
5. Verify loaded scheduler source/registry with the project runtime:
   `daily_job` description equals `Meteo sync.`, `meteo_sync` is present in
   manual specs, and both SOFTLINK manual specs are absent.
6. Verify scheduler heartbeat/current metrics after startup. Do not manually
   run SOFTLINK.
7. On the remote supervision station, use only safe concurrent checks while
   the task is running:
   `git rev-parse HEAD`,
   `run_monitoring_agent.py --check-config`, and
   `run_monitoring_agent.py --audit-state`. Expect commit
   `b6f4e047d59d14d0e34ac61c1a4e270b386f6ae9`, env contract 2, endpoint count
   9, mode `test`, poll profile `300/30`, latest heartbeat healthy,
   `delivery_enabled=true`, and `outbox_pending_count=0`.
8. If remote `endpoint:system_scheduler` remains active immediately after the
   restart, first correlate it with retained scheduler metrics and the old
   SOFTLINK `daily_job` failure before treating it as a new incident.

Known risks or accepted gaps:

- SOFTLINK login is not fixed. The old measurement fetcher still needs to be
  rebuilt to the saved-session/API-validation pattern used by
  `SOFTLINK_data_zarizeni.py` before SOFTLINK returns to scheduler execution.
- The remote agent's historical pending outbox was reviewed on 2026-08-21.
  Current known counts are `pending=0`, `sent=1`, and `dead_letter=14`.
  Do not manually claim/send outbox items while automatic test delivery is
  enabled and the Scheduled Task is running.
- The worktree is dirty by design; preserve existing monitoring/orchestrator
  work and unrelated user changes.
- No production delivery, interpretation-provider execution, remediation,
  process control, or legacy-alert replacement is authorized by this restart.

### 2026-07-30 14:07 +02:00 - Pre-restart handoff

Reason for restart:

- User-requested controlled Windows workstation restart after completion and
  commit of the repository documentation cleanup.

Current task and conversation state:

- Completed: repository-root documentation cleanup, thematic `agents/`
  structure, monthly session-history archive split, and the read-only
  pre-restart runtime baseline.
- Pending: restart Windows and perform the complete post-restart verification.
- First action after restart: read `AGENTS.md`,
  `agents/decisions/DECISIONS.md`, and this handoff; run
  `git status --short`; confirm the new boot and startup task before checking
  services.

Working tree and deployment:

- `git status --short` was clean before this handoff was appended.
- This handoff intentionally modifies only
  `agents/history/SESSION_NOTES.md`.
- Tracked and deployed Caddyfile SHA-256 hashes matched before restart.
- No application code, configuration, runtime deployment, database data, or
  scheduler state was changed as part of restart preparation.

Sensitive and runtime artifacts:

- Do not print, change, delete, or commit `.env`, credentials, tokens, cookies,
  browser sessions, ProgramData proxy credentials, raw meter data, scheduler
  locks, or operational database contents.

Expected processes after restart:

- FastAPI/Uvicorn: one runtime on `127.0.0.1:8000`.
- Streamlit: one runtime on `127.0.0.1:8001`.
- Scheduler: one `main.py` runtime holding the scheduler process lock.
- Caddy: one runtime owning TCP 80/443 and `127.0.0.1:2019`.

Expected application state:

- Baseline Windows boot time was `2026-07-30 13:10:04 +02:00`; the new boot
  must be later than this handoff.
- Startup task `API_dashboard_caddy` was `Ready`; its last run was
  `2026-07-30 13:10:14 +02:00` with result 0. It must run again after the new
  boot with result 0.
- Expected listeners before restart were 80, 443, 2019, 8000, and 8001;
  temporary listeners 8010/8011 were absent.
- Local FastAPI live/ready, Streamlit health, and Caddy admin returned HTTP
  200.
- Scheduler reported `scheduler_running=true` with heartbeat
  `2026-07-30 14:05:24 +02:00`.
- The quarter-hour job, database-availability check, and kalorimetry import
  succeeded at approximately 14:05 with zero failures in the preceding 24
  hours.
- Protected kalorimetry prediction API access without a bearer token returned
  the expected HTTP 401.
- HTTP should redirect to HTTPS and the public dashboard should retain its
  existing authentication behavior.

Required post-restart checks:

1. Confirm the new Windows boot time is later than
   `2026-07-30 14:07 +02:00`.
2. Confirm `API_dashboard_caddy` ran after boot with result 0.
3. Confirm exactly the expected listeners 80, 443, 2019, 8000, and 8001 are
   present and temporary listeners 8010/8011 are absent.
4. Confirm local FastAPI `/health/live` and `/health/ready`, Streamlit
   `/_stcore/health`, and Caddy admin `/config/` return HTTP 200.
5. Confirm the scheduler heartbeat is newer than boot.
6. Wait for and confirm one post-boot quarter-hour job, database-availability
   check, and kalorimetry import with successful aggregate status.
7. Confirm the protected kalorimetry prediction route still returns HTTP 401
   without credentials.
8. Confirm tracked and deployed Caddyfile hashes still match.
9. Attempt the public HTTPS dashboard and users-exist route from the available
   environment; record a timeout as unverified rather than treating it as
   application failure when all local checks remain healthy.
10. Append the exact post-restart result here and stop to diagnose any
    listener, readiness, scheduler, import, hash, or authentication regression.

Known risks or accepted gaps:

- The public hostname previously timed out from the agent environment even
  while local Caddy and application health were good; external routing may
  require independent browser/network confirmation.
- Do not perform kalorimetry snapshot/scoring activation, scheduler feature
  activation, alert delivery, report delivery, or unrelated production writes
  during post-restart verification.

### 2026-07-30 14:20 +02:00 - Post-restart verification

- Windows booted at `2026-07-30 14:11:16 +02:00`, after the pre-restart
  handoff.
- Startup task `API_dashboard_caddy` ran at
  `2026-07-30 14:11:26 +02:00`, returned result 0, and was `Ready`.
- Expected listeners 80, 443, 2019, 8000, and 8001 were present under Caddy
  and the two Python application runtimes. Temporary listeners 8010/8011 were
  absent.
- Local FastAPI live/ready, Streamlit health, and Caddy admin returned HTTP
  200. The protected kalorimetry prediction route returned the expected HTTP
  401 without credentials.
- Scheduler heartbeat `2026-07-30 14:16:34 +02:00` was newer than boot.
  The first post-boot quarter-hour job completed successfully at 14:16, with
  successful database-availability check and kalorimetry import and zero
  failures for those checks in the preceding 24 hours.
- Tracked and deployed Caddyfile SHA-256 hashes matched.
- Public HTTPS dashboard, users-exist, protected API, blocked documentation
  routes, and HTTP redirect were unverified from the agent environment
  because every public-host request ended in `WebException`. This matches the
  known workstation reachability gap and is not classified as a local
  application regression.
- No application code, runtime configuration, production data, activation,
  alert delivery, report delivery, or manual scheduler job was changed.

### 2026-07-31 10:31 +02:00 - Monitoring-facade pre-restart handoff

- Reason: FastAPI runs elevated and can only be refreshed through the
  workstation startup sequence. A controlled full restart is required to
  load the new read-only monitoring facade and its configured credential
  digest.
- Before restart, API live/ready and Streamlit health returned HTTP 200.
  Scheduler heartbeat was current at `2026-07-31 10:26:41 +02:00`.
- Startup task `API_dashboard_caddy` was `Ready`; its preceding run at
  `2026-07-30 14:11:26 +02:00` returned result 0.
- Expected listeners 80, 443, 2019, 8000, and 8001 were present. Existing
  Tailscale Serve listeners on port 443 were unchanged. Ports 8010, 8011, and
  reserved monitoring port 9443 were absent.
- The new monitoring route correctly remained HTTP 404 in the old API process.
  `.env` contained one syntactically valid
  `MONITORING_AGENT_TOKEN_SHA256` setting; its value was not printed.
- The remote center holds the corresponding 64-character bearer secret in an
  ACL-restricted local file accessible only to its operating identity and
  `SYSTEM`. Only the SHA-256 digest was shared with the monitored station.
- Relevant tests passed before restart: 53 focused monitoring-agent,
  monitoring-facade, system-health, and API-startup tests.
- Working tree contains the reviewed monitoring-facade, credential-client,
  tests, documentation, and `0.2.0-test` bundle changes. Do not revert or
  overwrite them during restart verification.
- After boot, verify the new boot time and startup-task result, expected
  listeners, API live/ready, dashboard health, current scheduler heartbeat,
  and that the monitoring facade returns HTTP 401 without a bearer
  credential. Do not print or copy the bearer secret.
- Do not configure Tailscale Serve port 9443 until local post-restart checks
  pass. Existing Tailscale Serve port 443 must remain unchanged.

### 2026-08-03 - Monitoring facade remote HTTPS handoff

- The 2026-07-31 restart completed successfully: boot and startup task were
  new, expected local listeners and health checks passed, the scheduler
  heartbeat was fresh, and the first post-boot quarter-hour run, database
  availability check, and kalorimetry import succeeded with zero 24-hour
  failures. The monitoring facade loaded and returned HTTP 401 without a
  credential. Tracked and deployed Caddyfile hashes matched.
- After local verification, the user approved and configured a persistent
  tailnet-only Tailscale Serve HTTPS listener on port `9443` to loopback
  FastAPI. Existing Serve port 443 remained unchanged and 9443 was not broadly
  bound to LAN interfaces.
- The `0.2.0-test` bundle ZIP and its ten-file manifest verified on the remote
  supervision center. Its separately stored credential completed one
  authenticated three-endpoint cycle with HTTP 200, schema-valid normalized
  observations and an agent-owned heartbeat.
- Remote authorization checks returned HTTP 401 without the credential,
  HTTP 401 when the monitoring credential was presented to the human-admin
  Health route, HTTP 404 for an unknown monitoring route, and HTTP 405 for
  POST on monitoring liveness.
- No token, credential path, tailnet DNS name, address, raw response body,
  production mutation, external delivery, task registration, or alert change
  was made or recorded.
- Next: define polling, timeout, retry, jitter, and self-health behavior, then
  execute the non-production cross-host failure-isolation proof. Credential
  rotation and Scheduled Task registration remain separate later gates.

### 2026-08-03 - Kalorimetry activation gates 1-8 complete

- The coherent pre-week forecast, current-period dry-run, and explicit
  snapshot approval gates passed for `[2026-08-03, 2026-08-10)` Prague.
  The atomic activation persisted and independently verified 8 active model-2
  decisions and 5,376 profile points; 6 unavailable identifiers received no
  fallback snapshot.
- After separate approval, latest-only scoring/event activation created the
  reviewed tables and checkpoints without applying historical scores/events.
  Current catch-up ended with scoring checkpoint equal to latest measurement,
  event checkpoint equal to latest score, zero unprocessed scores, zero link
  mismatches, zero events, and no enabled alert plan.
- Scheduler step 25 is implemented: the quarter-hour job runs import, active
  scoring, and approved event detection without alert delivery; the weekly job
  runs an idempotent forecast-gated snapshot rebuild. Manual operations share
  their parent job locks. The current-week production rebuild returned
  `verified_existing` with no write.
- The targeted regression matrix passed with `454 passed`; the complete suite
  passed with `1278 passed`; `git diff --check` passed. Local API live/ready,
  Streamlit health, and Caddy admin were HTTP 200, and the protected
  prediction-series route was HTTP 401 without credentials.
- Remaining gate: prepare and obtain approval for one whole-stack restart,
  then verify the first post-restart quarter-hour scoring/event metrics,
  snapshots, API/dashboard availability, checkpoints, delivery-disabled
  alert state, and historical read-only reconciliation.

### 2026-08-03 12:18 +02:00 - Kalorimetry pre-restart handoff

- Reason: load the completed step-25 scheduler integration into the production
  scheduler and finish activation-runbook gate 9. Restart must use the existing
  whole-stack Windows startup procedure; do not stop or recreate individual
  processes.
- Pre-restart boot was `2026-07-31 10:57:05 +02:00`. Startup task
  `API_dashboard_caddy` was `Ready`; its 2026-07-31 10:57:15 run returned 0.
- Listeners 80, 443, 2019, 8000, 8001, and tailnet-only 9443 were present;
  temporary 8010/8011 were absent. Tracked and deployed Caddyfile SHA-256
  hashes matched.
- API live/ready, Streamlit health, and Caddy admin were HTTP 200. The
  protected kalorimetry prediction route returned HTTP 401 without a token.
  Scheduler, quarter-hour job, kalorimetry import, and weekly job reported
  success with zero 24-hour failures for the recorded jobs.
- Exact current-week invariants before restart: 8 active decisions, 5,376
  profile points in 8 complete groups, 6 explicitly unavailable identifiers,
  zero link mismatches, scoring checkpoint equal to latest measurement, event
  checkpoint equal to latest score, zero unprocessed scores, zero events, and
  no enabled alert plan.
- The working tree intentionally contains the reviewed monitoring pilot and
  calorimetry activation/scheduler changes. The root test ZIP deletion was
  user-confirmed; its reviewed replacement is under `artifacts/monitoring_agent/`.
  Do not revert, delete, or overwrite these changes during restart.
- After restart, require a newer boot/task run, the same listener and Caddy
  invariants, healthy local services, a fresh scheduler heartbeat, and one
  successful post-boot quarter-hour run that records successful
  `kalorimetry_db_import`, `score_new_kalorimetry_measurements`, and
  `detect_kalorimetry_events_from_scores` metrics. Then repeat aggregate
  snapshot/checkpoint/event/API and historical reconciliation checks.

### 2026-08-03 14:12 +02:00 - Kalorimetry post-restart verification and metric-identity correction

- The workstation booted at 12:22:19 and startup task
  `API_dashboard_caddy` ran at 12:22:29 with result 0. Expected local
  listeners and tailnet-only 9443 were present; temporary 8010/8011 listeners
  were absent. Local API live/ready, Streamlit health, and Caddy admin were
  HTTP 200, protected prediction and monitoring routes were HTTP 401 without
  credentials, and tracked/deployed Caddyfile hashes matched.
- The scheduler heartbeat and repeated quarter-hour/database/import runs were
  current and successful with zero 24-hour failures. Production aggregates
  remained exact: 8 active decisions, 5,376 profile points in complete
  672-slot groups, zero link mismatches, aligned measurement/scoring/event
  checkpoints, zero unprocessed scores, 16 valid event-state rows, and zero
  events.
- Historical reconciliation remained read-only with zero mismatched or
  unexpected scores/events and zero anomaly-flag or severity changes.
  Historical score/event persistence remains intentionally unapplied.
- The scoring/event functions ran, but scheduled metrics combined vodomery,
  plynomery, and kalorimetry under their shared underlying function names.
  The same inherited collision affected plynomery runtime-model lookup and
  the vodomery/plynomery rebuild metric.
- `safe_call` now accepts an explicit scheduler `step_id`, which controls
  metrics, logs, and wrapped error targets. Scheduled plynomery and
  kalorimetry calls use their existing unique manual-step identities while
  legacy vodomery identities remain unchanged. No production process or data
  was changed by this correction.
- The focused scheduler, metrics, System Health, monitoring facade/agent, and
  dashboard regression set passed with `122 passed`; the complete suite passed
  with `1279 passed`; `git diff --check` passed.
- A separately approved whole-stack restart is still required to load the
  metric-identity correction and confirm the distinct production keys. The
  public hostname remained unverified from the agent environment because its
  bounded requests did not complete, matching the known reachability gap.

### 2026-08-03 14:45 +02:00 - Scheduler metric-identity pre-restart handoff

Reason for restart:

- Load the reviewed `safe_call(step_id=...)` observability correction so
  scheduled plynomery and kalorimetry steps record distinct metric, log, and
  wrapped-error identities instead of inherited shared function names.

Current task and conversation state:

- Completed: the correction and regression tests; the focused
  scheduler/metrics/Health/monitoring/dashboard matrix passed with
  `122 passed`, the complete suite passed with `1279 passed`, Python compile
  checks passed, and `git diff --check` passed.
- Pending: one approved whole-stack restart and the first post-boot
  quarter-hour verification of the distinct metric keys.
- First action after restart: read the mandatory project context, run
  `git status --short`, confirm a boot later than this handoff and a successful
  post-boot `API_dashboard_caddy` task run, then perform only read-only checks.

Working tree and deployment:

- `git status --short` matches the reviewed monitoring-pilot,
  kalorimetry-activation, scheduler, tests, documentation, root test-ZIP
  deletion, and replacement bundle changes already recorded in this handoff.
  No unexpected files appeared during restart preparation.
- The metric correction is in `core/scheduler/scheduler.py` with regression
  coverage in `tests/test_scheduler.py`. It is not loaded in the currently
  running scheduler process.
- Tracked and deployed Caddyfile SHA-256 hashes match. No Caddy deployment
  change is part of this restart.

Sensitive and runtime artifacts:

- Do not print, change, delete, or commit `.env`, credentials, bearer tokens,
  cookies, browser sessions, ProgramData proxy credentials, raw meter data,
  scheduler locks, or operational database contents.

Expected processes after restart:

- FastAPI/Uvicorn: one runtime on `127.0.0.1:8000`.
- Streamlit: one runtime on `127.0.0.1:8001`.
- Scheduler: one `main.py` runtime holding the scheduler process lock.
- Caddy: one runtime owning TCP 80/443 and `127.0.0.1:2019`.
- Existing Tailscale Serve listeners on tailnet-only 443/9443 must remain;
  temporary listeners 8010/8011 must remain absent.

Expected application state:

- Pre-restart boot is `2026-08-03 12:22:19 +02:00`. Startup task
  `API_dashboard_caddy` is `Ready`; its 12:22:29 run returned 0.
- FastAPI live/ready, Streamlit health, and Caddy admin are HTTP 200.
  Protected kalorimetry prediction and monitoring-facade liveness routes are
  HTTP 401 without credentials.
- Scheduler heartbeat was current at `2026-08-03 14:42:38 +02:00`.
  Quarter-hour job, database check, kalorimetry import, shared-name scoring and
  shared-name event metrics were successful at approximately 14:35 with zero
  failures in the preceding 24 hours; weekly job was also successful.
- Current kalorimetry invariants are 8 active decisions, 5,376 profile points,
  zero incomplete groups, zero score/snapshot link mismatches, scoring
  checkpoint equal to latest measurement 885936, event checkpoint equal to
  latest score 144, zero unprocessed scores, 16 valid event-state rows, and
  zero events.
- The new `score_new_plynomery_measurements`,
  `score_new_kalorimetry_measurements`, and
  `detect_kalorimetry_events_from_scores` scheduled metric keys are absent
  before restart, as expected for the old loaded process.
- HTTP should retain its existing HTTPS redirect and public-dashboard
  authentication behavior.

Required post-restart checks:

1. Confirm a boot later than this handoff and a startup-task run after that
   boot with result 0.
2. Confirm listeners 80, 443, 2019, 8000, 8001, and tailnet-only 9443;
   confirm 8010/8011 remain absent.
3. Confirm local API live/ready, Streamlit health, Caddy admin, protected
   prediction HTTP 401, monitoring-facade HTTP 401, and matching Caddy hashes.
4. Confirm a scheduler heartbeat newer than boot and wait for one successful
   post-boot quarter-hour job/database check/kalorimetry import.
5. Confirm successful distinct metrics with zero failures for
   `get_plynomery_runtime_model_version`,
   `score_new_plynomery_measurements`,
   `detect_plynomery_events_from_scores`,
   `score_new_kalorimetry_measurements`, and
   `detect_kalorimetry_events_from_scores`. Confirm the legacy vodomery keys
   remain present. Do not manually run the weekly job merely to exercise
   `rebuild_plynomery_profiles`.
6. Repeat the aggregate snapshot/profile/checkpoint/event consistency query
   and the historical read-only reconciliation; stop on any mismatch,
   unexpected event, enabled delivery, or checkpoint regression.
7. Attempt the public HTTPS/dashboard routes from the available environment;
   record an unresolved timeout as unverified when local checks remain healthy.
8. Record the exact result and mark pipeline step 28 complete only after these
   checks pass.

Known risks or accepted gaps:

- Existing combined success counts under legacy vodomery-style metric keys
  will remain inflated until their preceding 24-hour samples age out. Do not
  edit or reset the metrics file; the new medium-specific keys must begin
  naturally with the first post-restart scheduled calls.
- The public hostname has repeatedly been unreachable from the agent
  environment while local services remained healthy.
- This restart does not authorize snapshots, historical scoring/event writes,
  manual scheduler jobs, alert delivery, reports, email, credential changes,
  or unrelated production mutations.

### 2026-08-04 06:46 +02:00 - Kalorimetry final post-restart verification

- Windows booted at `2026-08-03 20:00:41 +02:00`; startup task
  `API_dashboard_caddy` ran at `20:00:51`, returned 0, and was `Ready`.
- Expected listeners 80, 443, 2019, 8000, 8001, and tailnet-only 9443 were
  present. Temporary listeners 8010/8011 were absent. Tracked and deployed
  Caddyfile SHA-256 hashes matched.
- Local FastAPI live/ready, Streamlit health, and Caddy admin returned HTTP
  200. The protected kalorimetry prediction and monitoring-facade routes
  returned the expected HTTP 401 without credentials.
- Scheduler heartbeat `2026-08-04 06:41:02 +02:00` was current. The latest
  quarter-hour job, database-availability check, and kalorimetry import were
  successful with zero failures in the preceding 24 hours.
- Distinct scheduled metrics for plynomery runtime-model lookup, plynomery
  scoring/events, and kalorimetry scoring/events were present, current, and
  successful with zero 24-hour failures. Legacy vodomery metric identities
  remained present; the metric-identity correction is verified in production.
- Current kalorimetry aggregates were exact: 8 active decisions, 5,376
  profile points in 8 complete 672-slot groups, zero incomplete groups, zero
  score/snapshot link mismatches, scoring checkpoint 886832 equal to the
  latest measurement, event checkpoint 656 equal to the latest score, zero
  unprocessed scores, 16 valid event-state rows, and zero events. Kalorimetry
  alert delivery remains absent and every generated alert plan is
  delivery-disabled by contract.
- Historical reconciliation for `[2025-07-28, 2026-05-18)` remained read-only:
  401,365 measurements, 395,149 eligible, 6,216 ineligible, 285,766 expected
  scores, 3,456 expected created and resolved event episodes, and zero
  mismatched or unexpected scores/events, anomaly-flag changes, or severity
  changes. Historical score/event persistence remains intentionally unapplied.
- Public HTTPS dashboard, users-exist, protected API, and HTTP redirect were
  unverified because bounded requests returned `WebException`, matching the
  documented agent-environment reachability gap while all local checks were
  healthy.
- No runtime configuration, credentials, production data, snapshots,
  historical scores/events, manual jobs, alert/report delivery, or email was
  changed. Kalorimetry pipeline step 28 and work item KAL-025 are complete.

### 2026-08-04 - Monitoring-agent polling and self-health step complete

- Monitoring-agent config contract version 2 now defines serialized
  60-second start-to-start cycles with 0-5 seconds jitter, three-second
  request timeouts, at most three attempts, and exponential 0.5/1.0-second
  backoff only for connection errors and timeouts.
- HTTP errors, invalid JSON, and schema errors fail closed without retry.
  Approved HTTP 503 readiness remains application evidence rather than a
  transport failure.
- Agent-owned heartbeat state is written as `polling` at cycle start and
  `healthy` or `degraded` at completion. Scheduler degradation with successful
  transport does not degrade observer self-health; transport loss does not
  claim that the scheduler itself stopped.
- A reproducible explicit-allowlist builder created `0.3.0-test` with ten
  runtime files and verified manifests. ZIP SHA-256 is
  `872F2277B5A03AA00807846E1EFA08F4F792AD29F8F7F65A4A93C745E9F3D57E`.
- The monitoring/facade/authorization matrix passed with `254 passed`; the
  focused monitoring-agent file passed with `32 passed`; Python compile and
  `git diff --check` passed.
- The side-by-side foreground cross-host failure-isolation procedure is
  recorded in
  `agents/runbooks/MONITORING_AGENT_FAILURE_ISOLATION_TEST.md`. The new bundle
  has not been transferred or run remotely. Target-loss/recovery execution,
  credential rotation, Scheduled Task registration, and external delivery
  remain separate approval gates.

### 2026-08-04 - Monitoring-agent remote runtime reset to dotenv/PyCharm project

- The user stopped the incomplete 0.3 remote setup and selected a clean
  supervision-center workflow: all local runtime values live in one ignored,
  ACL-restricted `.env`, with no session/persistent process variables, JSON
  config, or separate credential file in new bundles.
- `run_monitoring_agent.py` is the single entry point for PyCharm foreground
  testing and any later separately approved Windows automatic-start
  registration. Agent state is required to remain outside the code/config
  directory.
- The strict dotenv parser accepts standard or BOM-prefixed UTF-8, requires an
  exact monitoring-only schema, rejects duplicates, unknown keys,
  placeholders, unsafe endpoints and state paths, and excludes the bearer
  from repr and safe output.
- `0.4.0-test` contains 11 explicit project/runtime files plus both manifests,
  `.env.example`, and `.gitignore`, but no real `.env` or operational state.
  ZIP SHA-256 is
  `A6C9DCF82137D252519A05E705CF05D6B1252A4DCA74974037602231088FC767`.
- The focused suite passed with `44 passed`; the combined
  monitoring/facade/authorization matrix passed with `267 passed`; Python
  compile and `git diff --check` passed.
- The new archive has not been transferred. Remote `.env` provisioning,
  foreground HTTPS verification, failure isolation, credential rotation, and
  Windows automatic startup remain separate next gates.

### 2026-08-05 - Monitoring-agent foreground loss and recovery observed

- The `0.4.0-test` project is provisioned and running from an isolated Python
  environment on the separate supervision center. Its real local `.env` and
  agent-owned state remain outside GitHub output and were not displayed.
- The standalone public repository
  `mtravnicekarmex/monitoring_agent_0.4.0` has one `master` commit,
  `88158812000c9a91b9a7da1c61045737549a3363`. Its 11 runtime files match the
  reviewed `0.4.0-test` manifest, `.env` is absent, and `.gitignore` excludes
  live configuration, IDE state, Python caches, and local agent state. The
  repository does not track the local virtual environment, but `.venv/` is not
  yet explicitly ignored and must be added before the next commit.
- One uninterrupted foreground output sequence showed healthy cycles,
  sustained three-endpoint `timeout` cycles during target loss, one mixed
  `success`/`timeout` cycle while the target returned, and stable successful
  cycles afterward. The mixed cycle is expected because endpoints are polled
  serially and recovery occurred during the cycle.
- This functionally proves remote target-loss detection and recovery without
  restarting the observer. Formal retained evidence is still required for
  bounded attempt counts, the `degraded` to `healthy` heartbeat transition,
  unchanged process identity, and serialized start-to-start timing.
- Current legacy alerts remain authoritative. No credential rotation,
  Windows automatic-start registration, external delivery, application or
  database mutation, manual job, or alert replacement was performed.

### 2026-08-05 - Monitoring-agent 0.4.1 integrity repair prepared

- Remote `master` commit `08362ec3ff504986109180bb9d1c89ea096ae19b`
  changed only `.gitignore` by adding `.venv/`. No real `.env`, virtual
  environment, state, PR, or issue was added.
- Repository preflight found the expected integrity failure: `manifest.json`
  still declared the preceding 88-byte `.gitignore`, while the hardened file
  is 95 bytes with SHA-256
  `E4924A6E050E0769863BAB798E453493383CEEB636727CA2210CF24D70C45470`.
- Local packaging source, README, and bundle regression coverage now include
  `.venv/`. Reproducible bundle `0.4.1-test` contains 11 declared runtime
  files, no real `.env`, no unexpected entries, zero file-hash mismatches, and
  a valid manifest digest.
- `0.4.1-test` ZIP SHA-256 is
  `1EEBB2E946A87E5300A72126AF9A3E358DC6EA121384D2BC8BBA568E3F5DB49B`;
  manifest SHA-256 is
  `3705F5458D2D9D4E8A8EDB556A34993FED17B4646CF61DBC1AF9AEBC2D68E437`.
- The bundle-builder regression passed and the complete
  monitoring-agent/facade/authorization matrix passed with `267 passed`.
  The new bundle has not yet been synchronized to the standalone repository
  or run on the center.

### 2026-08-05 - Remote 0.4.1 verified and local 0.5 audit ready

- Standalone repository `master` commit
  `3c171cf49615cf792211f3c992320dade539ccc4` synchronized the expected README,
  `manifest.json`, and `manifest.sha256` after the preceding `.gitignore`
  hardening. The resulting `0.4.1-test` manifest digest is exact and `.env`
  remains absent.
- New read-only CLI mode `--audit-state` validates the exact observation and
  heartbeat schemas, configured endpoint sequence, attempt bounds, retry
  exhaustion, inferred cycle health/recovery transitions, timing, overlap,
  and latest heartbeat consistency.
- Audit output excludes state paths, `.env`, bearer, instance/PID values,
  UUIDs, timestamps, endpoint keys, payloads, and raw records. It reports only
  PID presence and aggregate facts. Invalid JSON/schema fails closed without
  echoing raw content.
- The current atomic heartbeat records only the latest state. The audit
  therefore declares `heartbeat_transition_history_not_persisted` and
  `process_identity_history_not_persisted` instead of claiming those proofs.
- Reproducible `0.5.0-test` contains 12 declared files, no real `.env`, no
  unexpected entries, zero hash mismatches, and a valid manifest digest. ZIP
  SHA-256 is
  `739B6C57BE2BAF24CA2F4219F7FBF358859DE53D8AC5BAC07A5B6E4F420DB748`;
  manifest SHA-256 is
  `E94580B4EEBD74FCF653F2FC699CE7EA521012C68F824261304AAFF4E2B9269A`.
- Focused monitoring-agent tests passed with `48 passed`; the combined
  monitoring-agent/facade/API-authorization matrix passed with `270 passed`;
  Python compile and `git diff --check` passed. `0.5.0-test` has not yet been
  synchronized to or executed on the center.

### 2026-08-05 - Remote audit v1 found a target-loss timing blind interval

- Remote `0.5.0-test` audit v1 read the retained agent-owned state without
  network access or writes. It reported 405 observations in 135 complete
  three-endpoint cycles, with no trailing observations or endpoint-order
  mismatches.
- Outcomes were 90 healthy, 44 fully unreachable, and one partial-failure
  cycle. The 45 degraded cycles formed two closed episodes of one and 44
  cycles. Attempt bounds and retry exhaustion passed; 133 timeout observations
  exhausted three attempts and one success completed after retry.
- The latest heartbeat was healthy, matched the last complete cycle, and used
  the same configured observer instance as all observations. Historical
  heartbeat transitions and process identity remain explicitly unpersisted.
- Timing had no overlaps or early starts, but two intervals exceeded jitter.
  The maximum start-to-start interval was 4,545.121 seconds. The user confirmed
  that the monitored station, not the supervision center, was unavailable
  during this interval. This blocks formal failure-isolation closure because
  ordinary bounded target timeouts must not suspend observer cadence that long.
- Local `0.5.1-test` audit contract v2 now reports safe configured timeout
  budget, cycle-duration aggregates, the longest cycle, longest interval, and
  largest late interval. It can distinguish time accumulated inside the
  previous cycle from a between-cycle or wall-clock discontinuity without raw
  timestamps or identifiers and without repeating the outage.
- Reproducible `0.5.1-test` contains 12 declared files, no real `.env`, no
  unexpected entries, zero hash mismatches, and a valid manifest digest. ZIP
  SHA-256 is
  `85FFDEC8E807068DFF82AEE56422B2D0FB05C57D9C6D8F6902377519B24FBBE8`;
  manifest SHA-256 is
  `7B64B7579AB93B0A2A3BF82DB9473020FD3216ED3CB8E54BF8B97ABEFBDC78E3`.
- Focused tests passed with `50 passed`; the combined monitoring-agent,
  facade, and API-authorization matrix passed with `272 passed`.
- Next synchronize and verify `0.5.1-test`, then run `--audit-state` against
  the same retained state. Do not repeat the target outage before reviewing
  `longest_cycle`, `longest_interval`, and `largest_late_interval`.

### 2026-08-05 - Supervision restart identified and 0.6 lifecycle candidate prepared

- Remote audit contract v2 processed 549 observations in 183 complete cycles.
  Its longest request cycle was 31.816 seconds against a 31.5-second configured
  all-timeout budget and remained within the two-second audit tolerance.
- The 4,545.121-second interval ended at cycle 134 after a healthy 0.071-second
  cycle, exceeded the allowed 67 seconds by 4,478.121 seconds, and was
  classified `unexplained_between_cycles_or_clock_discontinuity`. Windows
  System event times matched a supervision-station shutdown/restart. The gap
  was not caused by a blocked target HTTP request.
- Local `0.6.0-test` assigns a new random run ID per process and persists it
  with cycle ID/sequence in observation contract 2 and the latest heartbeat.
  Append-only lifecycle contract 1 records process starts and controlled stops
  with local PID evidence.
- Audit contract 3 groups observations by run/cycle identity, retains partial
  cycles across abrupt restarts, and reports only aggregate process starts,
  clean/unclean restart counts, abandoned runs, stop reasons, sequence checks,
  and lifecycle consistency. Run IDs, PID values, timestamps, paths, and raw
  records remain excluded.
- `register_monitoring_agent_task.ps1` is included as an idempotent,
  `SupportsShouldProcess`-gated helper with `-WhatIf`. Its reviewed default is
  `SYSTEM` plus `AtStartup`, `StartWhenAvailable`, one-minute failure restarts,
  `IgnoreNew`, unlimited execution, and exact interpreter/working directory.
  It contains no secret command-line value and was parsed but not executed.
- A new empty state directory is mandatory; retained v0.5 state remains
  immutable evidence and cannot acquire retrospective process identity.
- Reproducible `0.6.0-test` contains 13 declared files, no real `.env`, no
  unexpected entries, zero hash mismatches, and a valid manifest digest. ZIP
  SHA-256 is
  `41636BDD70612F0A89471CC102B5640C59AADE9DCC63E5426789F39DD77481B3`;
  manifest SHA-256 is
  `F7361A19051145A6E7C03A30AC1BEAFC762026D12FD819FDA00EDC7A84E760F1`.
- Focused monitoring-agent tests passed with `55 passed`; the combined
  monitoring-agent/facade/API-authorization matrix passed with `277 passed`;
  Python compile, PowerShell parse, manifest/no-secret verification, and
  `git diff --check` passed.
- Next synchronize and re-verify `0.6.0-test`, provision a new empty remote
  state directory, and complete foreground lifecycle/audit checks. Preview
  startup registration only with `-WhatIf`; actual registration, task start,
  reboot proof, and rollback require separate approval.

### 2026-08-05 - Remote 0.6 lifecycle passed and cross-run timing corrected

- After switching away from incompatible v0.5 state, remote audit contract 3
  accepted observation contract 2 and lifecycle contract 1. It reported two
  healthy complete cycles from two process runs, valid endpoint/cycle order,
  a matching latest heartbeat, one abandoned unclosed run, and one controlled
  `once_completed` stop.
- The 46.83-second interval between those runs was incorrectly counted as
  `early_start_count=1` and classified `scheduled_interval`. This was limited
  to aggregate audit interpretation; polling, retries, lifecycle persistence,
  and target-health recognition remained valid.
- Local `0.6.1-test` raises the audit contract to 4. Scheduled interval,
  overlap, early/late, longest-interval, and largest-late findings now compare
  only consecutive cycles sharing one `run_id`. Cross-run timing is retained
  separately through safe `cross_run_*` aggregates and
  `process_run_transition` classification.
- Observation contract 2 and lifecycle contract 1 are unchanged, so the
  current remote 0.6 state must be reused. A new empty state remains mandatory
  only when migrating from pre-0.6.
- Reproducible `0.6.1-test` contains 13 declared files and no real `.env`.
  ZIP SHA-256 is
  `18B3A8784D37737365FF276CC4BE9D21E4A4CB844A31642D03642E36392D1EE0`;
  manifest SHA-256 is
  `E1F06F2363DEC0732F8BC7C27A9669DB119788EB590BB1B364392255CF274C38`.
  Manifest digest, declared content hashes/sizes, and exact allowlist passed.
- Focused monitoring-agent tests passed with `56 passed`; the combined
  monitoring-agent/facade/API-authorization matrix passed with `278 passed`.
  Scheduled Task registration, task start, supervision reboot proof, and
  rollback remain separate approval gates.

### 2026-08-05 - Remote overlap identified and 0.6.2 single-writer lock prepared

- Remote `0.6.1-test` audit v4 processed 72 successful observations in 24
  healthy cycles. The 20 same-run intervals averaged 62.268 seconds, ranged
  from 60.111 to 64.858 seconds, and had zero early, late, or overlap findings.
  Cross-run timing no longer contaminated scheduled cadence.
- Three distinct runs generated three run transitions. Lifecycle contained a
  later `keyboard_interrupt` stop for the earlier foreground run plus one
  `once_completed` stop, proving historical process interleaving even though
  individual HTTP cycles did not overlap.
- Local `0.6.2-test` holds a non-blocking OS file lock scoped to the state
  directory before lifecycle, heartbeat, observation, or HTTP activity. A
  multiprocess regression proved that a second writer exits with a sanitized
  error and creates no runtime file; forced process termination released the
  OS lock without deleting the persistent one-byte lock file.
- Audit contract 5 adds safe run-reentry and concurrent-start facts. The
  retained remote pattern is classified as one historical reentry and one
  concurrent start, not as an unclean restart. Observation contract 2 and
  lifecycle contract 1 remain unchanged and compatible.
- Reproducible `0.6.2-test` contains 13 declared files and no real `.env`.
  ZIP SHA-256 is
  `C14A694F650BED6948450BEFA3704BF62B29359537ADE51B67B25DC9A8DC8C5D`;
  manifest SHA-256 is
  `24CD22C4F41ED9A29FB74886EBF73ED8A1539917D34A96628CDE3BAEC99CB1D4`.
  Manifest digest, archive allowlist/content, and workspace-source equality
  passed with zero mismatches.
- Focused monitoring-agent tests passed with `59 passed`; the combined
  monitoring-agent/facade/API-authorization matrix passed with `281 passed`.
- Before remote 0.6.2 startup, stop every pre-lock 0.6.0/0.6.1 polling process.
  Then retain the existing state and verify rejection/release with two
  foreground consoles. Scheduled Task registration, task start, reboot proof,
  and rollback remain separate approval gates.

### 2026-08-05 - Remote 0.6.2 single-writer proof passed

- Audit v5 before contention contained four process runs, seven lifecycle
  events, one historical run reentry, one historical concurrent start, and no
  unclean restart. The active 0.6.2 foreground run was healthy.
- A concurrent `--once` exited with the sanitized expected error
  `agent startup error: state writer lock is unavailable`. While the rejected
  invocation was attempted, the first writer added four healthy cycles, but
  process-run, transition, lifecycle-event, start, and stop counts remained
  unchanged. The rejected process therefore made no runtime-state write.
- After the first writer stopped with Ctrl+C, a controlled `--once` acquired
  the released lock and completed successfully. Final audit v5 reported 47
  healthy cycles, 141 successful observations, five starts, five controlled
  stops, ten lifecycle events, zero unclosed/abandoned runs, and a matching
  healthy heartbeat.
- Historical `process_run_reentry_count=1` and `concurrent_start_count=1`
  remained unchanged, while `unclean_restart_count=0`. No new writer overlap
  was introduced by 0.6.2. The foreground single-writer rejection and release
  proof is complete.
- At this 2026-08-05 checkpoint Scheduled Task registration remained
  unexecuted and separately gated. The later 2026-08-06 entry records the
  approved registration and reboot proof.

### 2026-08-05 - Local 0.7 System Runtime endpoint prepared

- The private monitoring facade now reuses the existing safe System Runtime
  collector at authenticated GET-only
  `/api/v1/monitoring/health/system/runtime`.
- The client validates the complete source schema but retains only approved
  boot, startup-task, and listener facts. Free text, labels, local addresses,
  process IDs, and next-run data are discarded; schema mismatches fail closed
  without retry.
- Observation contract 3 records endpoint set 2 (`live`, `ready`,
  `system_scheduler`, `system_runtime`). Audit contract 6 supports both legacy
  contract-2/set-1 and current contract-3/set-2 cycles in the existing 0.6
  append-only state, with per-set ordering, heartbeat count, and timeout
  budgets.
- Focused monitoring-agent tests passed with `62 passed`; the combined
  monitoring-agent/facade/API-authorization matrix passed with `286 passed`,
  and the extended matrix including System Health collectors passed with
  `306 passed`.
  The reproducible 13-file ZIP SHA-256 is
  `0BA56B60FD8F5A229346D565FEA33F58F57F9239FE541F216C07E79E56D7BF20`;
  manifest SHA-256 is
  `39C06473793C92FB281D509C3468493E9562CF9CDB74F27DBEA4D249C4676ACB`.
- No API restart, remote synchronization, Scheduled Task registration, or
  external delivery was performed.

### 2026-08-05 - Pre-restart handoff for facade activation

- The operator confirmed that the monitored workstation's FastAPI/Caddy
  process tree is established by the Windows startup process. Loading the new
  System Runtime facade therefore requires a full restart of the monitored
  workstation; there is no supported independent API restart in the current
  workflow.
- The read-only pre-restart baseline on 2026-08-05 found Windows boot time
  `08:13:22 +02:00`; startup task `API_dashboard_caddy` last ran at
  `08:13:32 +02:00`, returned result `0`, and is currently `Ready`. Expected
  listeners are present on ports 80, 443, 2019, 8000, 8001, and tailnet-only
  9443; temporary ports 8010/8011 are absent. Local API liveness, readiness,
  and Streamlit health each returned HTTP 200.
- At this checkpoint the source contained the new route and local 0.7 agent,
  but the running production API still had the previous facade. The route was
  therefore undeployed on 2026-08-05; the later 2026-08-06 entry records its
  activation and verification.
- Leave the independent remote `0.6.2-test` foreground observer running through
  the monitored-station restart. It should record bounded target timeouts and
  then recovery while retaining the same observer process. Do not restart the
  supervision workstation for this step.
- After boot, verify aggregate-only facts: the startup task completed
  successfully, required API/proxy/private-facade listeners returned, existing
  facade liveness/readiness/scheduler routes recovered, and authenticated
  `/api/v1/monitoring/health/system/runtime` returns HTTP 200 with the expected
  safe schema. Do not print the bearer or raw operational response.
- If the new route is absent, unauthorized, or schema-invalid, keep the 0.7
  remote upgrade blocked. Preserve the current remote state and continue from
  the 0.6.2 baseline until the monitored facade is corrected and activated.
- Once the route passes, allow the old agent to record at least one healthy
  recovery cycle, stop it with Ctrl+C, and confirm no other writer remains.
  Transfer and integrity-check the 0.7 ZIP, reuse the same state directory and
  secret values, and change only `MONITORING_AGENT_ENDPOINT_KEYS` to
  `live,ready,system_scheduler,system_runtime`.
- Run `--check-config` first and require `endpoint_count=4`; then run one
  `--once` cycle and require four successful observations. Finally run
  `--audit-state` and require audit contract 6, valid cycle/endpoint ordering,
  retry invariants, a matching healthy heartbeat, legacy contract-2/set-1
  counts, and four new contract-3/set-2 observations. Historical
  single-writer validity may remain false because the old overlap evidence is
  immutable; no new reentry/concurrent-start finding may be introduced.
- Continuous 0.7 polling, `-WhatIf` startup review, actual task registration,
  supervision reboot, incident delivery, and remaining detailed
  Scheduler/Database endpoint extensions are later gates.
- The workspace remains intentionally non-clean with the cumulative monitoring
  source, documentation, scripts, tests, and versioned ZIP artifacts. No commit
  or push was performed in this handoff. The user-created
  `data/smartfuelpass/vypisy/` directory was not inspected or changed.

### 2026-08-06 - Remote 0.7 deployment, task registration, and reboot proof

- The monitored workstation completed its supported full restart. The existing
  local startup task and required runtime surfaces recovered, and the new
  authenticated monitoring System Runtime route returned HTTP 200 with the
  reviewed schema, `runtime_status=ok`, five expected listeners, zero non-OK
  expected listeners, and no temporary listener.
- The remote `0.6.2-test` writer was stopped cleanly after recording target
  recovery. Its audit had six starts and six stops, zero open/unclean runs, and
  the historical concurrent-start/run-reentry findings unchanged at one.
- The transferred `0.7.0-test` ZIP matched SHA-256
  `0BA56B60FD8F5A229346D565FEA33F58F57F9239FE541F216C07E79E56D7BF20`.
  The manifest matched SHA-256
  `39C06473793C92FB281D509C3468493E9562CF9CDB74F27DBEA4D249C4676ACB`.
  Corrected extracted verification found 13 declared files, 15 extracted
  entries including manifests, zero invalid relative paths, zero content or
  allowlist mismatches, and no real `.env`.
- An earlier archive verifier falsely reported path escapes because its Windows
  path containment test was incorrect; hash and manifest checks had already
  passed. The corrected verifier supersedes that tooling failure.
- The first configuration migration attempt tried to copy protected ACL
  metadata and failed with `PrivilegeNotHeldException`; rollback removed the
  incomplete target `.env`. The corrected migration recreated the file,
  preserved its full key set, credential, state path, and all other values,
  changed only the endpoint count from three to four, and applied restricted
  current-identity plus `SYSTEM` ACLs.
- `--check-config` returned environment contract 1, test mode, and four
  endpoints. A controlled `--once` produced four successes. Audit v6 then
  proved endpoint set 2, observation contract 3, a matching healthy
  four-observation heartbeat, valid order/retry/timing, and compatible retained
  contract-2/set-1 history. The first audit after promotion showed seven
  starts/seven stops and no open, unclean, or abandoned run.
- Continuous foreground 0.7 polling then produced three verified healthy
  cycles. Concurrent audit showed one current open writer, valid latest
  heartbeat, and no increment to the retained historical overlap counters.
- The 0.7 project received its own CPython 3.14 `.venv`. Static access checks
  proved `SYSTEM` read/execute access to project and interpreter and read access
  to `.env`. State Modify access initially failed; explicit inherited
  `SYSTEM:(OI)(CI)M` access was then applied and verified on five existing state
  objects. No secret or path was retained in the evidence.
- The checked-in task helper could not execute because effective PowerShell
  policy was `Restricted` and the script was unsigned. No policy scope was
  changed and no bypass was used. A first equivalent inline registration ran
  without elevation, failed `PermissionDenied`, and left the task absent. The
  same reviewed contract then ran in an elevated PowerShell and registered
  `MonitoringAgentTest` successfully in `Ready` state without starting it.
- The task contract uses `SYSTEM`, service-account logon, highest run level,
  one `AtStartup` trigger, the exact project `.venv` interpreter, only the
  quoted runner path as argument, the explicit project working directory,
  `StartWhenAvailable`, `IgnoreNew`, one-minute restart interval with count
  999, no execution time limit, and battery-safe settings. Its command line
  contains no bearer, credential, URL, token, or `.env` value.
- Before reboot, Ctrl+C produced the eighth controlled process stop. Audit
  showed eight starts/eight stops, zero open/unclean/abandoned runs, a healthy
  four-observation heartbeat, and no new historical writer finding. The task
  was `Ready`, the scheduler service was running, and no foreground agent
  process remained.
- The supervision center booted at `08:11:42 +02:00`; the task launched at
  `08:12:12`. Its venv launcher and interpreter appeared as two Python
  processes but one parent-child logical agent, both owned by `SYSTEM` and in
  continuous mode. The first lifecycle state change occurred at approximately
  `08:14:02`, about 110 seconds after task launch, so the initial 75-second
  postboot audit still showed the prior closed run.
- Later state metadata and audit proved continued Scheduled Task operation. The
  final aggregate contained 1,162 complete cycles: 1,155 healthy, 3 partial
  failure, and 4 unreachable; transport totals were 3,634 success, 12
  connection error, and 6 timeout. The latest degraded snapshot recovered on
  a subsequent complete cycle to a healthy four-observation heartbeat with
  zero transport failures.
- Final lifecycle was nine starts, eight stops, one current open run, zero
  unclean restarts, and zero abandoned runs. Historical
  `concurrent_start_count=1` and `process_run_reentry_count=1` remained
  unchanged. The supervision automatic-start and restart/resume proof is
  complete for the test pilot.
- Detailed next-phase boundaries are recorded in
  `../plans/monitoring/MONITORING_AGENT_REPORTING_LAYER_HANDOFF.md`. Reporting
  must begin with deterministic rules, thresholds, incident identity/state,
  bounded local persistence, and a pure renderer over normalized facts. No
  external delivery, interpretation-provider use, application mutation, or
  legacy-alert replacement is authorized.

### 2026-08-06 - Repository-root cleanup and hygiene contract

- The repository root was reviewed without reading secret values. The
  established production paths `main.py`, `Caddyfile`, and
  `start_api_dashboard.bat` remain in place; the ignored live `.env` remains a
  documented compatibility exception.
- The monitoring bundle runner source moved to
  `monitoring_agent/bundle_root/run_monitoring_agent.py` while preserving
  `run_monitoring_agent.py` as the ZIP-root destination. The dashboard
  compatibility launcher moved to `scripts/start_api_dashboard_compat.bat`,
  development notes moved from `run.txt` to
  `agents/runbooks/LOCAL_DEVELOPMENT_COMMANDS.md`, and the Windows shortcut
  moved under `scripts/shortcuts/` without changing its target.
- Three ignored monitoring credential-rotation backup files were retained
  without content inspection and moved from the repository root to protected
  external configuration storage.
- `AGENTS.md` and DEC-117 now require narrow subdirectory placement by default.
  `tests/test_repository_hygiene.py` enforces the explicit root-file allowlist.
- The user-approved monitoring implementation order is now maintained as a
  nine-item live checklist in
  `../plans/monitoring/MONITORING_AGENT_IMPLEMENTATION_ROADMAP.md`. No item is
  checked yet. Work starts with safe observation-contract expansion and the
  external public-web probe; the orchestrator remains deferred until two or
  three independently operable agents provide evidence of shared needs.

### 2026-08-06 - Local monitoring-agent 0.8 observation expansion

- Roadmap item 1 is locally implemented but remains unchecked pending runtime
  proof. Eight authenticated GET-only facade projections cover liveness,
  readiness, system scheduler, detailed scheduler, system runtime, database,
  proxy, and SmartFuelPass health. Dedicated safe response models exclude
  transient, identifying, sensitive, and capability-bearing fields before
  network serialization while reusing the existing collectors.
- A ninth `external_web` observation is performed directly from the
  supervision center. It requires a configured public HTTPS root outside
  loopback tests, sends no monitoring bearer, follows no redirect, reads no
  response body, expects HTTP 200 with HTML content type, and persists neither
  URL nor headers. TLS, redirect, HTTP, content-type, JSON, and schema failures
  fail closed; only connection errors and timeouts receive bounded retries.
- Environment contract 2 adds `MONITORING_AGENT_EXTERNAL_WEB_URL`.
  Observation contract 4 / endpoint set 3 uses the exact nine-key order and
  adds bounded absolute clock skew where source time exists. Audit contract 7
  enforces the exact contract-to-set mapping while preserving retained
  contract-2/set-1 and contract-3/set-2 append-only history.
- With nine serialized endpoints and the retained timeout/retry settings, the
  configured worst-case cycle budget is 94.5 seconds. A complete outage may
  extend the nominal 60-second cadence, but cycles remain bounded,
  non-overlapping, and protected by the existing single-writer lock.
- The targeted monitoring/facade/system-health/scheduler/root-hygiene matrix
  passed with 186 tests, and modified Python modules compiled successfully.
  The local `0.8.0-test` bundle contains 13 declared runtime files and 15 ZIP
  entries.
  ZIP SHA-256 is
  `29BEE64FEE267F1E74BE1AA89CA621E2930262E16C0C662580DA5D2B7EBF8EF0`;
  manifest SHA-256 is
  `282DFDDA162B4D4CB2C3CE656066D47E2B03504F1434277659E20CBCBB173ADF`.
  No real `.env` is present.
- No monitored-workstation restart, remote configuration change, task change,
  external delivery, or alert replacement was performed. The deployed
  supervision runtime remains `0.7.0-test`. Next activate and verify all eight
  facade routes through the supported monitored-workstation restart, then
  perform the controlled remote 0.8 migration and require a complete
  nine-observation cycle plus audit-v7 mixed-history proof before checking
  roadmap item 1 or starting item 2.

### 2026-08-06 13:35 +02:00 - Monitoring-agent 0.8 facade pre-restart handoff

Reason for restart:

- Load the locally reviewed 0.8 monitoring-facade expansion into the running
  FastAPI process. The established production FastAPI, Streamlit, scheduler,
  and Caddy process tree is created only by the Windows startup task, so a
  controlled full restart of the monitored main workstation is the supported
  activation path. Do not substitute an ad-hoc API-only restart.
- This restart activates only the target-side safe GET routes. It does not
  authorize stopping, restarting, upgrading, or reconfiguring the separate
  supervision workstation or its running `0.7.0-test` Scheduled Task.

Current task and conversation state:

- Completed: local `0.8.0-test` implementation of eight authenticated safe
  facade projections and one direct external-web probe; environment contract
  2; observation contract 4 / endpoint set 3; audit contract 7; synthetic and
  compatibility tests; documentation; deterministic bundle build.
- Completed verification: 186 targeted tests including repository-root
  hygiene passed, modified modules compiled, `git diff --check` passed, and a
  second bundle build reproduced the exact ZIP digest.
- Pending: restart only the monitored main workstation; prove normal runtime
  recovery and activation of all eight private facade routes; confirm the
  still-running remote 0.7 observer records target recovery. A controlled
  supervision-center migration to 0.8 remains a later, separate gate.
- Roadmap item 1 remains unchecked until the later remote 0.8 configuration
  check, complete nine-observation cycle, matching heartbeat, and audit-v7
  mixed-history proof all pass.
- First action after restart: read `AGENTS.md`,
  `agents/decisions/DECISIONS.md`, and this handoff; run
  `git status --short`; then confirm a Windows boot later than
  `2026-08-06 13:35 +02:00` and a successful postboot
  `API_dashboard_caddy` task run before testing application routes.

Working tree and deployment:

- The working tree is intentionally non-clean. Do not reset, checkout, clean,
  delete, overwrite, commit, push, or create a code-integrity baseline during
  restart handling.
- Monitoring implementation/documentation changes include `AGENTS.md`,
  `agents/decisions/DECISIONS.md`, `agents/history/SESSION_NOTES.md`,
  `agents/work/ACTIVE.md`, the monitoring plans/inventories/runbook,
  `monitoring_agent/`, `services/api/routes/monitoring.py`,
  `services/api/routes/scheduler_health.py`, the new
  `services/api/schemas/monitoring.py`, the new
  `services/api/services/monitoring_facade.py`, the new
  `services/api/services/scheduler_health.py`, the monitoring tests, the new
  repository-hygiene test, and versioned ZIPs under
  `artifacts/monitoring_agent/`.
- Root-hygiene work also leaves the intentional tracked moves/deletions of
  `run.txt`, root `run_monitoring_agent.py`, the duplicate dashboard launcher,
  and the shortcut, with replacements under `agents/runbooks/`,
  `monitoring_agent/bundle_root/`, and `scripts/`. Preserve these changes.
- Other already-present changed files include `.gitignore`,
  `agents/security/DASHBOARD_SECURITY_CHECKLIST.md`,
  `scripts/secret_hygiene_scan.py`, `tests/test_dashboard_security_config.py`,
  and `tests/test_production_runtime.py`. Do not infer that they belong to the
  restart or revert them.
- The user-owned untracked `data/smartfuelpass/vypisy/` directory was not
  inspected or modified and must remain untouched.
- The workspace bundle `monitoring-agent-0.8.0-test.zip` contains 13 declared
  runtime files and 15 entries, no real `.env`, and has SHA-256
  `29BEE64FEE267F1E74BE1AA89CA621E2930262E16C0C662580DA5D2B7EBF8EF0`;
  manifest SHA-256 is
  `282DFDDA162B4D4CB2C3CE656066D47E2B03504F1434277659E20CBCBB173ADF`.
- The separate supervision center remains deployed on `0.7.0-test`; its
  previously verified ZIP SHA-256 is
  `0BA56B60FD8F5A229346D565FEA33F58F57F9239FE541F216C07E79E56D7BF20`.
  Source presence or the local 0.8 ZIP does not prove remote deployment.
- The running main-workstation API still has the four-route 0.7 facade. Before
  restart, unauthenticated liveness, readiness, system-scheduler, and runtime
  routes returned 401, while the new detailed-scheduler, database, proxy, and
  SmartFuelPass routes returned 404. This is the expected pre-activation
  baseline; after restart all eight registered routes must return 401 without
  the monitoring identity.

Sensitive and runtime artifacts:

- Do not print, copy, replace, delete, commit, or expose the root `.env`, the
  protected monitoring-auth environment, dashboard proxy credentials, either
  station's bearer value, or the remote agent's ignored `.env`.
- Do not inspect, copy into Git, truncate, rewrite, or delete the remote
  observation JSONL, lifecycle JSONL, heartbeat, writer-lock file, or external
  state directory. Do not use lock-file modification time or a raw two-Python
  process count as writer identity.
- Do not retain raw authenticated Health responses, URLs, headers, process
  command lines, identifiers, or transient PIDs in the handoff. Record only
  the reviewed aggregate/schema facts.

Read-only pre-restart baseline:

- Captured at approximately `2026-08-06 13:28-13:35 +02:00`. Current Windows
  boot time is `2026-08-05 14:51:02 +02:00`.
- Startup task `API_dashboard_caddy` is `Ready`, last ran at
  `2026-08-05 14:51:12 +02:00`, and returned result 0.
- Exactly one `main.py` scheduler match, one Uvicorn/FastAPI match, one
  Streamlit match, and one Caddy process were found. Tailscale owns the private
  tailnet listeners.
- Expected listeners are present on TCP 80, 443, loopback 2019, loopback 8000,
  loopback 8001, and tailnet-only 9443. Temporary listeners 8010 and 8011 are
  absent.
- Local FastAPI `/health/live` and `/health/ready`, Streamlit
  `/_stcore/health`, and Caddy admin `/config/` each returned HTTP 200.
- Scheduler aggregate status is `ok`; the scheduler is running, its heartbeat
  is present and within TTL, all nine jobs are OK, and the aggregate has zero
  failures in the preceding 24 hours.
- Tracked and deployed Caddyfiles both have SHA-256
  `08CDF04AFC4F856FEC8DFE4AB2E07A746763B152CA91553E349CCCE8E6D3DF2C`.

Expected processes and listeners after restart:

- One FastAPI/Uvicorn runtime on `127.0.0.1:8000`.
- One Streamlit runtime on `127.0.0.1:8001`.
- One scheduler `main.py` runtime holding the scheduler process lock.
- One Caddy runtime owning TCP 80/443 and `127.0.0.1:2019`.
- Tailscale retains the existing tailnet-only 9443 facade listener and its
  existing tailnet 443 surface. Do not change Tailscale Serve configuration.
- TCP 8010/8011 remain absent.

Expected application state:

- FastAPI live/ready, Streamlit health, and Caddy admin return HTTP 200 after
  bounded startup convergence. A transient readiness 503 during startup is
  not itself a failed restart; wait for the established readiness contract.
- Scheduler reports `status=ok`, is running, has a fresh heartbeat within TTL,
  nine expected jobs, no non-OK job, and no new restart-related scheduler
  failure.
- Tracked and deployed Caddyfile hashes remain equal to the pre-restart hash.
- Public HTTP retains its HTTPS redirect. Public HTTPS retains the dashboard's
  existing authentication behavior. Main-workstation public-hostname hairpin
  failure is not sufficient to classify the public site unavailable; external
  reachability must be checked from the supervision center.
- Protected application APIs return HTTP 401 JSON without a bearer token.
- All eight `/api/v1/monitoring/health` facade routes return HTTP 401 without
  the dedicated monitoring identity. With that identity, each returns HTTP
  200 and only its reviewed safe schema. Do not print the identity or raw
  response.
- Existing external alerts remain authoritative. No email, outbox, agentic
  interpretation, remediation, manual job, data write, or alert replacement
  becomes enabled by this restart.

Required post-restart checks:

1. Confirm the boot is later than `2026-08-06 13:35 +02:00` and
   `API_dashboard_caddy` ran after that boot with result 0.
2. Confirm one expected FastAPI, Streamlit, scheduler, and Caddy runtime;
   listeners 80/443/2019/8000/8001 and tailnet-only 9443; and no 8010/8011
   listener. Do not use transient PIDs as durable evidence.
3. Require HTTP 200 from local FastAPI live/ready, Streamlit health, and Caddy
   admin. Stop and diagnose if readiness does not converge within its bounded
   startup allowance.
4. Verify the aggregate scheduler state: running, fresh heartbeat within TTL,
   nine expected jobs, no non-OK job, and no new 24-hour failure attributable
   to restart.
5. Recompute the tracked and deployed Caddyfile hashes and require equality.
   Check HTTP-to-HTTPS routing and public authentication without changing
   Caddy or Tailscale configuration.
6. Call all eight monitoring facade paths without credentials. Require 401 for
   every path; any remaining 404 means the new route set was not activated and
   blocks the 0.8 migration.
7. Using the existing dedicated monitoring identity without displaying it,
   require HTTP 200 and schema validity from liveness, readiness, system
   scheduler, detailed scheduler, system runtime, system database, system
   proxy, and system SmartFuelPass. Retain only aggregate pass/fail facts.
8. On the supervision center, leave `MonitoringAgentTest` running and use only
   the safe concurrent `--audit-state` diagnostic. Require fresh postboot
   four-endpoint cycles and a recovered healthy four-observation heartbeat;
   confirm no new concurrent-start, run-reentry, unclean, or abandoned-run
   evidence. Do not launch foreground continuous mode or `--once` beside the
   Scheduled Task.
9. If any target-side route, schema, listener, scheduler, Caddy, or recovery
   check fails, preserve the running remote 0.7 task and all state, block the
   0.8 migration, and diagnose the monitored runtime first.
10. Append the exact aggregate post-restart result to this file. Only after all
    target-side and 0.7 recovery checks pass may a separate handoff authorize
    stopping/updating the supervision task, migrating its protected
    environment to nine keys, or executing 0.8.

Known risks or accepted gaps:

- The working tree and deployment source are intentionally uncommitted. A
  restart loads this reviewed local source but does not make it committed or
  update the standalone public monitoring repository.
- The current 0.7 observer may record expected bounded target unreachability
  or partial failure during the main-workstation reboot. Require subsequent
  healthy recovery rather than treating the reboot samples as a new agent
  defect.
- New database, proxy, and SmartFuelPass collectors may expose a real degraded
  Health status while still returning a valid safe HTTP 200 schema. Record
  transport/schema success separately from payload health; do not suppress or
  rewrite a genuine degraded result.
- Public reachability from the main workstation remains an invalid substitute
  for the external supervision-station probe.
- No remote 0.8 deployment, incident persistence, reporting, email delivery,
  agentic interpretation, orchestration, remediation, or legacy-alert change
  is authorized by this handoff.

### 2026-08-06 14:18 +02:00 - Monitoring 0.8 target activation verified

- The monitored workstation booted at `13:40:32 +02:00` after the approved
  0.8-facade activation restart. `API_dashboard_caddy` ran at
  `13:40:43 +02:00` with result 0.
- FastAPI live/ready, Streamlit health, and Caddy admin returned HTTP 200.
  Expected listeners 80/443/2019/8000/8001 and tailnet-only 9443 were present;
  8010/8011 were absent. Runtime, database, and proxy safe projections were
  `ok`.
- Scheduler status was `ok`, its heartbeat was fresh within the 300-second
  TTL, all nine scheduled jobs were OK, and the 24-hour aggregate had zero
  failures. The first postboot `quarter_hour_job` succeeded at
  `13:47:13 +02:00`.
- Tracked and deployed Caddyfile hashes remained equal at
  `08CDF04AFC4F856FEC8DFE4AB2E07A746763B152CA91553E349CCCE8E6D3DF2C`.
  Local hostname/SNI returned dashboard HTTP 200 and HTTP redirect 308.
- All eight monitoring facade paths returned JSON HTTP 401 without the
  dedicated identity; the four new routes no longer returned 404. The API log
  contained at least 16 complete ordered four-endpoint remote 0.7 cycles with
  HTTP 200 after boot, proving target/private-path recovery without an observer
  restart.
- SmartFuelPass returned a schema-valid `error` payload because its import has
  been knowingly paused since the 2026-07-29 Cloudflare failure. The user
  confirmed this is not a restart incident. The later replacement will rename
  `Přihlášení SmartFuelPass` to `Import` and ingest an administrator-selected
  Excel file through a parser/database workflow, but all SmartFuelPass changes
  are deferred until the monitoring agent is finished.
- Roadmap item 1 remains open only for the supervision-center pre-migration
  audit, controlled 0.8 bundle/environment migration, one complete
  nine-observation cycle, and audit-v7 mixed-history proof. No remote task,
  agent state, credential, SmartFuelPass code/data, alert, or delivery setting
  was changed during this verification.

### 2026-08-06 - Monitoring 0.8.1 rolling-upgrade correction

- The supervision-center env-v1 configuration check passed with four
  endpoints. Audit v6 contained 1,389 complete cycles: 1,313 healthy, 71
  partial failure, and 5 unreachable. Its latest heartbeat was degraded with
  two failures; transport history included 68 schema errors and the global
  retry flag was false.
- Lifecycle remained valid with nine starts/eight stops/one current open run,
  zero unclean and abandoned runs, and unchanged historical concurrent-start
  and process-run-reentry counts of one.
- Exact inspection of the deployed 0.7 ZIP proved the failure boundary. Its
  `system_runtime` normalizer requires the former full nested response while
  the activated target correctly emits the strict server-side projection
  without transient details, labels, local addresses, next-run time, or PIDs.
- Local `0.8.1-test` now supports the exact env-v1/four-key configuration as
  observation contract 3/set 2 and the exact env-v2/nine-key configuration as
  contract 4/set 3. It rejects hybrids, keeps the safe target response, and
  adds current-run retry evidence to audit v7 without rewriting history.
- The focused monitoring/facade/system-health/scheduler/runtime/hygiene matrix
  passed 192 tests; modified Python modules compiled. The reproducible
  13-file/15-entry ZIP SHA-256 is
  `D17A88A10814D4CC645AD731B5C2B56B3B662E0662547ED9FCEA3443EF876884`;
  manifest SHA-256 is
  `18A3E477E724EEA61F3EFDCBE303BEBE4DC298A4D646D37FE643D6CD9C49CBB1`.
  Declared file hashes and the archive allowlist passed; no real `.env` is
  present.
- The remote 0.7 task and state remain unchanged and running. Do not deploy
  0.8.0. Transfer and SHA-256 verification of 0.8.1 may proceed while it runs.
  The stop mechanism is a separate lifecycle gate: `Stop-ScheduledTask` may
  terminate the process without the controlled lifecycle stop event, so it is
  not yet authorized as a clean stop. After a lifecycle-safe stop method or an
  explicitly qualified planned termination is approved, first prove a healthy
  unchanged-env-v1 bridge and audit-v7 current run, then migrate to env v2/nine
  keys and prove the final cycle/audit before restoring continuous Scheduled
  Task operation.

### 2026-08-07 - Monitoring 0.8.1 hash report and station correction

- A reported copy of `monitoring-agent-0.8.1-test.zip` matched the reviewed
  SHA-256 exactly:
  `D17A88A10814D4CC645AD731B5C2B56B3B662E0662547ED9FCEA3443EF876884`.
- A subsequent exact task lookup and broad Monitor/Agent task listing in the
  same console found no `MonitoringAgentTest`. The hash therefore does not
  prove transfer to the actual supervision center; the earlier provisional
  transfer conclusion is withdrawn.
- Repeat the hash and task-identity checks together on the station that
  produced audit v6. Before any stop, replacement, or restart, read that task's
  effective stop settings and separately approve a lifecycle-safe stop method
  or an explicitly qualified planned termination.
- The user then confirmed that this is the supervision station, that seamless
  observation continuity is not required during the test phase, and that the
  0.7 process may be terminated and `.env` transferred manually. The exact
  process tree must still be identified first; preserve state, do not display
  `.env`, and treat any new abandoned/unclean 0.7 run as explicitly planned
  migration evidence.
- The transferred 0.8.1 ZIP was located on that station and its reviewed hash
  was revalidated. The only two Python processes formed the known Session-0
  launcher/interpreter tree. An elevated fail-closed stop validated the old
  env file, ZIP, process identities, and parent/child relationship first.
  Afterward both targets and all Python processes were absent; env v1 remained
  present. This is the explicitly approved planned test migration stop. No
  Scheduled Task was created and no append-only state was altered.

### 2026-08-07 08:17 +02:00 - Monitoring 0.8.1 scheduler-detail timezone pre-restart handoff

Reason for restart:

- Activate a narrow target-side FastAPI fix required by remote
  `0.8.1-test`: `/api/v1/monitoring/health/scheduler` returned HTTP 200 but
  the remote client rejected it because `checked_at` was serialized without a
  timezone. The fix changes `collect_scheduler_health()` to use a
  timezone-aware `checked_at`. Under the current operating contract, the
  monitored workstation's FastAPI process is refreshed through the full
  Windows startup sequence, not an API-only restart.

Current task and conversation state:

- Completed: the supervision station intentionally started a new clean
  `monitoring-agent-state-ops002` state baseline for `0.8.1-test`.
  Env-v1 `--check-config`, `--once`, and `--audit-state` passed with one
  healthy four-endpoint bridge cycle and clean lifecycle.
- Completed: env-v2 `--check-config` passed. The nine-endpoint `--once`
  produced eight successes and one `schema_error` on `scheduler_detail`; a
  bounded diagnostic proved the schema error is
  `detailed scheduler payload.checked_at must include a timezone`.
  `external_web` succeeded and `system_smartfuelpass` remained a schema-valid
  known paused-import `error` payload.
- Completed locally: `services/api/services/scheduler_health.py` now writes
  timezone-aware `checked_at`; the targeted local matrix
  `tests/test_scheduler_metrics.py`, `tests/test_monitoring_facade.py`, and
  `tests/test_monitoring_agent.py` passed with 102 tests, and the modified
  service compiled.
- Pending: restart only the monitored main workstation to activate the
  target-side FastAPI fix. After it recovers, rerun the remote env-v2
  `--once` and `--audit-state` against the same clean state directory. Do not
  start continuous mode or register/return a Scheduled Task until the
  nine-endpoint proof is healthy.
- First action after restart: read `AGENTS.md`,
  `agents/decisions/DECISIONS.md`, and this handoff; run
  `git status --short`; then confirm a Windows boot later than
  `2026-08-07 08:17 +02:00` and a successful postboot
  `API_dashboard_caddy` task run before testing application routes.

Working tree and deployment:

- The working tree is intentionally non-clean from the monitoring-agent work.
  Do not reset, checkout, clean, delete, overwrite, commit, push, or create a
  code-integrity baseline during restart handling.
- Relevant new change for this restart:
  `services/api/services/scheduler_health.py` changed
  `checked_at=datetime.now()` to `checked_at=datetime.now().astimezone()`;
  `tests/test_scheduler_metrics.py` now asserts the scheduler-health
  `checked_at` has timezone information.
- Existing monitoring implementation, documentation, bundle artifacts, root
  hygiene changes, and unrelated previously changed files remain present and
  must not be reverted during this restart.
- No remote `.env`, bearer value, agent state file, credential, production
  database data, SmartFuelPass data, alert setting, or Scheduled Task was
  changed by the local code fix.

Sensitive and runtime artifacts:

- Do not print, copy, replace, delete, commit, or expose `.env`, the
  monitoring bearer, credential hashes, dashboard proxy credentials, raw
  authenticated Health responses, raw agent JSONL state, heartbeat/lifecycle
  identifiers, URLs from the private facade, process command lines, database
  rows, or SmartFuelPass/session data.
- The supervision station's clean state directory is now the intended
  `0.8.1` baseline and must not be deleted or rewritten. The earlier
  mistyped/pre-0.6 state remains historical/local evidence only.

Expected processes after restart:

- FastAPI/Uvicorn: one runtime on `127.0.0.1:8000`.
- Streamlit: one runtime on `127.0.0.1:8001`.
- Scheduler: one `main.py` runtime holding the scheduler process lock.
- Caddy: one runtime owning TCP 80/443 and `127.0.0.1:2019`.
- Tailscale retains the existing tailnet-only monitoring facade listener.
  Do not change Tailscale Serve configuration.

Expected application state:

- FastAPI live/ready: HTTP 200.
- Streamlit health: HTTP 200.
- Caddy admin: HTTP 200.
- Scheduler status: running, fresh heartbeat within TTL, expected jobs, and
  no new restart-related failures.
- Monitoring facade: all eight private facade paths return HTTP 401 without
  the dedicated monitoring identity. With that identity, the detailed
  scheduler route must return HTTP 200 with timezone-aware `checked_at` and
  validate under the 0.8.1 client.
- Public HTTP keeps HTTPS redirect behavior; public HTTPS dashboard keeps the
  existing authentication behavior. The monitored workstation's known
  public-hostname hairpin gap remains non-authoritative.

Required post-restart checks:

1. Confirm the boot is later than `2026-08-07 08:17 +02:00` and
   `API_dashboard_caddy` ran after that boot with result 0.
2. Confirm one expected FastAPI, Streamlit, scheduler, and Caddy runtime;
   listeners 80/443/2019/8000/8001 and the tailnet-only facade listener; and
   no temporary 8010/8011 listener.
3. Require HTTP 200 from local FastAPI live/ready, Streamlit health, and Caddy
   admin.
4. Verify scheduler aggregate health and a fresh heartbeat.
5. Verify the detailed monitoring scheduler facade no longer serializes naive
   `checked_at` and is accepted by the remote 0.8.1 client.
6. On the supervision station, keep using the same `.env` and
   `monitoring-agent-state-ops002`; run only env-v2 `--once` and
   `--audit-state`. Require nine successes, latest heartbeat healthy, clean
   lifecycle, endpoint order valid, and current-run retry/attempt facts valid.
7. Only after the nine-endpoint proof passes may a separate step restore
   continuous Scheduled Task operation. External delivery, incident/report
   layers, and legacy-alert replacement remain disabled.

Known risks or accepted gaps:

- This restart activates only the scheduler-detail timezone fix. It does not
  authorize remote task registration, email delivery, incident persistence,
  SmartFuelPass changes, manual scheduler jobs, database writes, or alert
  replacement.
- `system_smartfuelpass` may continue to report payload status `error` because
  the import is knowingly paused; this is not a transport/schema failure and
  must be qualified later by deterministic incident rules.

### 2026-08-07 - Monitoring 0.8.1 nine-endpoint proof and task-restore pause

- Post-restart local verification after the scheduler-detail timezone fix
  passed. The monitored workstation booted at `2026-08-07 08:20:55 +02:00`;
  `API_dashboard_caddy` ran at `08:21:05 +02:00` with result 0. FastAPI
  live/ready, Streamlit health, and Caddy admin returned HTTP 200. Expected
  listeners 80/443/2019/8000/8001 and tailnet-only 9443 were present, 8010
  and 8011 were absent, tracked and deployed Caddyfile hashes matched, local
  SNI HTTPS returned 200, and HTTP redirected to HTTPS with 308.
- All eight unauthenticated monitoring facade routes returned HTTP 401 on
  their correct `/api/v1/monitoring/health/system/...` paths. Earlier 404
  results were caused by using incorrect dashed paths, not by missing routes.
- The first postboot scheduler cycle succeeded at `08:35 +02:00`, including
  `check_database_availability`, `kalorimetry_db_import`,
  `score_new_kalorimetry_measurements`, `detect_kalorimetry_events_from_scores`,
  and `quarter_hour_job`. Scheduler heartbeat was fresh at
  `08:41:10 +02:00`; there were zero failure keys.
- On the supervision station, remote `0.8.1-test` env-v2 `--once` completed
  one nine-observation cycle with transport status `success`. Audit v7 then
  showed endpoint set 3, 27 contract-4 observations, three complete cycles,
  latest heartbeat `healthy`, nine latest observations, zero latest transport
  failures, valid endpoint/cycle order, valid retry contract, valid attempt
  bounds, clean lifecycle with three starts and three stops, and no
  concurrent-start, run-reentry, unclean, abandoned, incomplete, or writer
  evidence in the new clean state. The two earlier schema errors remain
  retained pre-fix env-v2 history; recovery is now proved.
- The standalone GitHub repository for the agent is
  `https://github.com/mtravnicekarmex/monitoring-agent-0.8.1.git`.
  PyCharm MCP was tested twice, but the available MCP backend remained bound
  to the main `monitorovaci_platforma` project and did not expose the remote
  `monitoring-agent-0.8.1-test` project or the user's test chat messages.
  Continue agent work through Git/repository evidence and explicit remote
  command output rather than MCP.
- The next approved step was to restore continuous operation through the
  reviewed `MonitoringAgentTest` Scheduled Task in
  `C:\Users\tra\PycharmProjects\monitoring-agent-0.8.1-test`.
  `.\register_monitoring_agent_task.ps1 -WhatIf` passed and reported the
  intended registration/update action. Running the registration from a
  non-elevated PowerShell failed with `Přístup byl odepřen` /
  `HRESULT 0x80070005`; no fallback user task was created.
- The supervision station entered maintenance and is unavailable until
  2026-08-08. Resume from this exact point: open elevated PowerShell on the
  supervision station, run
  `Set-Location C:\Users\tra\PycharmProjects\monitoring-agent-0.8.1-test`,
  then `.\register_monitoring_agent_task.ps1 -Confirm:$false`,
  `Start-ScheduledTask -TaskName MonitoringAgentTest`, wait 90-120 seconds,
  and run only read-only verification:
  `Get-ScheduledTask -TaskName MonitoringAgentTest | Select-Object TaskName,State,TaskPath`,
  `Get-ScheduledTask -TaskName MonitoringAgentTest | Get-ScheduledTaskInfo | Select-Object LastRunTime,LastTaskResult,NextRunTime`,
  and `py -3.14 run_monitoring_agent.py --audit-state`.
- Expected resume result: task `Running`, running task result such as
  `267009` / `0x41301`, audit v7 latest heartbeat healthy with nine
  observations, current continuous lifecycle unclosed, and no new
  concurrent-start, process-run-reentry, unclean, or abandoned evidence.
  Do not run foreground continuous mode or `--once` once the task is running;
  `--check-config` and `--audit-state` remain safe concurrent commands.

### 2026-08-07 14:11 +02:00 - Plynomery billing append-only pre-restart handoff

Reason for restart:

- Activate source changes for the admin-only `Plynomery / Fakturacni odecty`
  page after discovering that live entry overwrote rows instead of creating
  new records. The running Streamlit process may hold old imports and the
  database still has the old unique constraint; activation requires loading
  the new code and running the coordinated constraint drop under that code.

Current task and conversation state:

- Completed: repaired `.venv-production` after post-restart contamination; the
  dashboard stack and scheduler recovered.
- Completed in source: admin page for monthly plynomery billing readings;
  branch configuration; append-only billing table/model/service/report;
  report/submeter comparison uses branch-specific
  `previous_reading.reading_at` to `current_reading.reading_at` cutoffs;
  validation blocks missing readings, non-forward reading time, decreased
  cumulative state, and non-finite values; the latest saved row per
  meter/period is the effective current row.
- Pending: restart the workstation to load code and let the new
  `ensure_billing_readings_table()` remove
  `uq_plynomery_fakturacni_odecty_period`; then verify append-only behavior
  without overwriting existing rows.
- First action after restart: read `AGENTS.md`,
  `agents/decisions/DECISIONS.md`, this handoff, run `git status --short`,
  confirm boot after `2026-08-07 14:11 +02:00`, and confirm
  `API_dashboard_caddy` result 0 after boot.

Working tree and deployment:

- `git status --short` before this handoff:
  - `M moduly/apps/dashboard/navigation_config.py`
  - `M moduly/mereni/plynomery/database/models.py`
  - `M moduly/mereni/plynomery/database/plynomery_db_vse.py`
  - `M tests/test_dashboard_navigation_config.py`
  - `M tests/test_plynomery_model_rebuild_report.py`
  - `?? moduly/apps/dashboard/pages/34_plynomery_fakturacni_odecty.py`
  - `?? moduly/mereni/plynomery/branches.py`
  - `?? moduly/mereni/plynomery/reporting/monthly_billing_report.py`
  - `?? services/api/services/plynomery_billing.py`
  - `?? tests/test_plynomery_billing.py`
- Additional handoff files changed immediately before restart:
  `agents/decisions/DECISIONS.md`, `agents/work/ACTIVE.md`, and
  `agents/history/SESSION_NOTES.md`.
- Source changes are uncommitted and intentional. Do not reset, checkout,
  clean, or commit unless the user asks.
- Pre-restart runtime was healthy at `2026-08-07 14:11 +02:00`: Windows boot
  `2026-08-07 12:59:43 +02:00`; startup task `API_dashboard_caddy` last run
  `2026-08-07 13:08:42`, result 0; API live/ready 200; Streamlit 200; Caddy
  admin 200; protected `/api/v1/auth/me` without bearer 401; scheduler running
  with heartbeat `2026-08-07T14:08:44.956054`, quarter-hour job
  `2026-08-07T14:05:14.503530`, and zero failure keys.
- Tracked and deployed Caddyfile hashes both matched:
  `08CDF04AFC4F856FEC8DFE4AB2E07A746763B152CA91553E349CCCE8E6D3DF2C`.
- Production virtual-environment lock verification passed after repair.

Sensitive/runtime artifacts:

- Do not print, change, delete, or commit `.env`, database credentials, bearer
  tokens, cookies, ProgramData proxy credentials, raw authenticated Health
  responses, raw operational database rows, or SmartFuelPass/session data.
- Do not manually drop DB constraints while old code is still running.

Expected processes/listeners after restart:

- FastAPI/Uvicorn on `127.0.0.1:8000`.
- Streamlit on `127.0.0.1:8001`.
- Scheduler `main.py` holding the scheduler process lock.
- Caddy on TCP 80/443 and admin `127.0.0.1:2019`.
- Tailscale tailnet listeners 443 and 9443 retained; 8010/8011 absent.

Expected application state:

- API live/ready 200.
- Streamlit health 200.
- Caddy admin 200.
- Protected `/api/v1/auth/me` without bearer 401.
- Scheduler running, heartbeat fresh within 300 seconds, post-boot
  `quarter_hour_job` successful, and failure keys 0.
- Tracked/deployed Caddyfile hash remains equal to
  `08CDF04AFC4F856FEC8DFE4AB2E07A746763B152CA91553E349CCCE8E6D3DF2C`.
- Local Caddy/SNI HTTPS 200 and HTTP redirect 308; direct public hostname from
  this host may time out because of the known hairpin gap.
- The `Fakturacni odecty` page loads for an admin. New code removes the old
  unique constraint and subsequent saves append new rows; report creation
  remains blocked until valid current/previous reading pairs exist.

Required post-restart checks:

1. Confirm boot time is after `2026-08-07 14:11 +02:00` and
   `API_dashboard_caddy` ran after boot with result 0.
2. Confirm expected listeners 80/443/2019/8000/8001 plus tailnet 9443, with
   no 8010/8011.
3. Confirm local API live/ready, Streamlit, Caddy admin, and protected auth
   401 without bearer.
4. Confirm scheduler heartbeat is fresh and the first post-boot
   `quarter_hour_job`/database/import/scoring checks are successful with no
   new failure keys.
5. Verify the production virtual-environment lock still matches.
6. Verify tracked/deployed Caddyfile hashes match.
7. Trigger a read-only admin load of `Fakturacni odecty`; confirm the page
   renders fields and does not error.
8. Verify `ensure_billing_readings_table()` removed
   `uq_plynomery_fakturacni_odecty_period` after new code loaded. Use
   aggregate/schema evidence only; do not print raw rows.
9. Perform an explicit user-approved test save only if needed: save a harmless
   test/correction reading and verify row count increases rather than
   overwriting, then identify cleanup/rollback expectations before any test
   write. If not approved, stop after schema/source verification.
10. Re-run focused tests if appropriate from `.venv`, not `.venv-production`.

Known risks/gaps:

- Current changes are uncommitted.
- A manual test database write is not included in restart authorization.
- Browser/API boundary for this new Streamlit admin write remains a later
  hardening item; current source preserves the existing direct service pattern
  during this operational completion.
- Supervision-center monitoring task restoration remains a separate OPS-002
  gate and is not part of this restart.

### 2026-08-07 14:43 +02:00 - Plynomery billing report pre-restart handoff

Reason for restart:

- Activate the follow-up source fix for `Plynomery / Fakturacni odecty`.
  Saving is already append-only, but the running dashboard still shows
  `Report zatim nelze vytvorit` after the database corrections because the
  Streamlit process likely still has the old billing service import loaded.
- The source fix changes report input lookup from insertion/period-end
  ordering to actual `reading_at` semantics. For the July 2026 report,
  readings on `2026-07-01` are treated as the previous/start reading and
  readings on `2026-08-01` as the current/end reading.

Current task and conversation state:

- Completed: direct aggregate validation through the current source and
  production database returned `current_meter_count=7`,
  `previous_meter_count=7`, and `issue_count=0` for `[2026-07-01,
  2026-08-01)`.
- Completed: focused billing tests passed with `12 passed`, and
  `services/api/services/plynomery_billing.py` plus
  `tests/test_plynomery_billing.py` compiled.
- Pending: restart the monitored workstation through the existing whole-stack
  startup procedure so Streamlit loads the fixed billing service module.
- First action after restart: read `AGENTS.md`,
  `agents/decisions/DECISIONS.md`, and this handoff; run
  `git status --short`; confirm boot after `2026-08-07 14:43 +02:00` and
  confirm `API_dashboard_caddy` result 0 after boot.

Working tree and deployment:

- The working tree is intentionally non-clean from the plynomery billing work.
  Do not reset, checkout, clean, delete, overwrite, commit, push, or create a
  code-integrity baseline during restart handling.
- Relevant follow-up source changes:
  `services/api/services/plynomery_billing.py` now selects latest effective
  billing rows by `reading_at`, treats start-day readings as previous
  readings, and filters current lookup to configured billing meters.
  `tests/test_plynomery_billing.py` covers these cases.
- Current `git status --short` before this handoff:
  - `M agents/decisions/DECISIONS.md`
  - `M agents/history/SESSION_NOTES.md`
  - `M agents/work/ACTIVE.md`
  - `M moduly/apps/dashboard/navigation_config.py`
  - `M moduly/mereni/plynomery/database/models.py`
  - `M moduly/mereni/plynomery/database/plynomery_db_vse.py`
  - `M tests/test_dashboard_navigation_config.py`
  - `M tests/test_plynomery_model_rebuild_report.py`
  - `?? moduly/apps/dashboard/pages/34_plynomery_fakturacni_odecty.py`
  - `?? moduly/mereni/plynomery/branches.py`
  - `?? moduly/mereni/plynomery/reporting/monthly_billing_report.py`
  - `?? services/api/services/plynomery_billing.py`
  - `?? tests/test_plynomery_billing.py`
- Pre-restart runtime was healthy at `2026-08-07 14:43 +02:00`: Windows boot
  `2026-08-07 14:15:43 +02:00`; startup task `API_dashboard_caddy` last ran
  `2026-08-07 14:15:53` with result 0; API live/ready 200; Streamlit 200;
  Caddy admin 200; protected `/api/v1/auth/me` without bearer 401; scheduler
  running with heartbeat `2026-08-07T14:40:59.935885`, latest quarter-hour
  success `2026-08-07T14:35:13.650416`, latest database check success
  `2026-08-07T14:35:05.268077`, and zero failure keys.
- Tracked and deployed Caddyfile SHA-256 hashes both matched:
  `08CDF04AFC4F856FEC8DFE4AB2E07A746763B152CA91553E349CCCE8E6D3DF2C`.

Sensitive/runtime artifacts:

- Do not print, change, delete, or commit `.env`, database credentials, bearer
  tokens, cookies, ProgramData proxy credentials, raw authenticated Health
  responses, raw operational database rows, or SmartFuelPass/session data.
- The user corrected the E/F billing rows in the database; do not rewrite
  those values or perform additional test saves during restart verification
  unless explicitly approved.

Expected processes/listeners after restart:

- FastAPI/Uvicorn on `127.0.0.1:8000`.
- Streamlit on `127.0.0.1:8001`.
- Scheduler `main.py` holding the scheduler process lock.
- Caddy on TCP 80/443 and admin `127.0.0.1:2019`.
- Tailscale tailnet listeners 443 and 9443 retained; 8010/8011 absent.

Expected application state:

- API live/ready 200.
- Streamlit health 200.
- Caddy admin 200.
- Protected `/api/v1/auth/me` without bearer 401.
- Scheduler running, heartbeat fresh within 300 seconds, post-boot
  `quarter_hour_job` successful, and failure keys 0.
- Direct aggregate validation of the July 2026 plynomery billing report
  returns `current_meter_count=7`, `previous_meter_count=7`, and
  `issue_count=0`.
- The dashboard `Fakturacni odecty` page no longer shows
  `Report zatim nelze vytvorit` for the corrected July 2026 data and enables
  report creation.

Required post-restart checks:

1. Confirm boot time is after `2026-08-07 14:43 +02:00` and
   `API_dashboard_caddy` ran after boot with result 0.
2. Confirm expected listeners 80/443/2019/8000/8001 plus tailnet 9443, with
   no 8010/8011.
3. Confirm local API live/ready, Streamlit, Caddy admin, and protected auth
   401 without bearer.
4. Confirm scheduler heartbeat is fresh and the first post-boot
   `quarter_hour_job`/database/import/scoring checks are successful with no
   new failure keys.
5. Verify production virtual-environment lock still matches.
6. Verify tracked/deployed Caddyfile hashes match.
7. Re-run the aggregate July 2026 plynomery billing validation and require
   `issue_count=0`.
8. Load the admin `Fakturacni odecty` page and verify that report creation is
   available for the corrected July 2026 data. Do not perform a test database
   save during this check.

Known risks/gaps:

- Meter replacement/reset support for billing readings remains explicitly
  postponed; the current contract still rejects genuinely decreased
  cumulative states.
- Supervision-center monitoring task restoration remains a separate OPS-002
  gate and is not part of this restart.

### 2026-08-07 15:20 +02:00 - Plynomery billing PDF style pre-restart handoff

Reason for restart:

- Activate the follow-up PDF/HTML styling change for
  `Plynomery / Fakturacni odecty`. The report now creates successfully and the
  user confirmed the calculations are correct, but the running Streamlit
  process may still hold the previous report renderer import.
- The source renderer was changed to match the vodomery PDF report style:
  compact A4 layout, blue `#0f4c81` header line, centered ARMEX logo,
  right-side metadata, primary metric cards, and `branch-table` tables with
  blue headers.

Current task and conversation state:

- Completed: append-only billing-readings behavior, July 2026 current/previous
  reading lookup, report input validation, PDF generation, and calculation
  correctness were verified.
- Completed after the previous restart: table
  `monitoring.plynomery_fakturacni_odecty` existed, old unique constraint
  `uq_plynomery_fakturacni_odecty_period` was absent, July 2026 aggregate
  validation returned seven current readings, seven previous readings, and
  zero input issues.
- Completed in source: report presentation now reuses the vodomery visual
  structure and tests assert the key style classes.
- Pending: restart the monitored workstation through the existing whole-stack
  startup procedure so Streamlit loads the fixed report renderer.
- First action after restart: read `AGENTS.md`,
  `agents/decisions/DECISIONS.md`, and this handoff; run
  `git status --short`; confirm boot after `2026-08-07 15:20 +02:00` and
  confirm `API_dashboard_caddy` result 0 after boot.

Working tree and deployment:

- The working tree remains intentionally non-clean from the plynomery billing
  work. Do not reset, checkout, clean, delete, overwrite, commit, push, or
  create a code-integrity baseline during restart handling.
- Current `git status --short` before this handoff:
  - `M agents/decisions/DECISIONS.md`
  - `M agents/history/SESSION_NOTES.md`
  - `M agents/work/ACTIVE.md`
  - `M moduly/apps/dashboard/navigation_config.py`
  - `M moduly/mereni/plynomery/database/models.py`
  - `M moduly/mereni/plynomery/database/plynomery_db_vse.py`
  - `M tests/test_dashboard_navigation_config.py`
  - `M tests/test_plynomery_model_rebuild_report.py`
  - `?? moduly/apps/dashboard/pages/34_plynomery_fakturacni_odecty.py`
  - `?? moduly/mereni/plynomery/branches.py`
  - `?? moduly/mereni/plynomery/reporting/monthly_billing_report.py`
  - `?? services/api/services/plynomery_billing.py`
  - `?? tests/test_plynomery_billing.py`
- Relevant latest source changes:
  `moduly/mereni/plynomery/reporting/monthly_billing_report.py` was restyled;
  `tests/test_plynomery_billing.py` now asserts the report contains
  `page-header`, `page-logo`, `metric-card-primary`, `branch-table`, and the
  vodomery blue `#0f4c81`.
- Verification before restart: focused billing tests passed with `12 passed`;
  `monthly_billing_report.py` and `tests/test_plynomery_billing.py` compiled;
  a synthetic report HTML build produced the expected style classes.
- No production database row, billing reading, credential, Caddy runtime file,
  scheduler job, SmartFuelPass state, monitoring-agent state, or alert setting
  was changed by the styling fix.

Sensitive/runtime artifacts:

- Do not print, change, delete, or commit `.env`, database credentials, bearer
  tokens, cookies, ProgramData proxy credentials, raw authenticated Health
  responses, raw operational database rows, SmartFuelPass/session data, or
  monitoring-agent credentials/state.
- Do not perform a test database save during post-restart verification unless
  explicitly approved in a new instruction. It is not needed for this restart.

Expected processes/listeners after restart:

- FastAPI/Uvicorn on `127.0.0.1:8000`.
- Streamlit on `127.0.0.1:8001`.
- Scheduler `main.py` holding the scheduler process lock.
- Caddy on TCP 80/443 and admin `127.0.0.1:2019`.
- Tailscale tailnet listeners 443 and 9443 retained; 8010/8011 absent.

Expected application state:

- API live/ready 200.
- Streamlit health 200.
- Caddy admin 200.
- Protected `/api/v1/auth/me` without bearer 401.
- Scheduler running, heartbeat fresh within 300 seconds, post-boot
  `quarter_hour_job` successful, and failure keys 0.
- Production virtual-environment lock still matches
  `requirements-production.lock.txt`.
- Tracked/deployed Caddyfile hashes remain equal to
  `08CDF04AFC4F856FEC8DFE4AB2E07A746763B152CA91553E349CCCE8E6D3DF2C`.
- Direct aggregate validation of the July 2026 plynomery billing report
  returns `current_meter_count=7`, `previous_meter_count=7`, and
  `issue_count=0`.
- The dashboard `Fakturacni odecty` page can create/download the July 2026 PDF
  report and the PDF uses the vodomery-style visual treatment.

Pre-restart runtime status at `2026-08-07 15:20 +02:00`:

- Windows boot: `2026-08-07 14:45:47 +02:00`.
- Startup task `API_dashboard_caddy`: last run `2026-08-07 14:45:57 +02:00`,
  result 0.
- API live 200, API ready 200, Streamlit health 200, Caddy admin 200, and
  protected `/api/v1/auth/me` without bearer 401.
- Listeners 80/443/2019/8000/8001 were present; tailnet listeners 443 and
  9443 were present; temporary 8010/8011 were absent.
- Scheduler heartbeat `2026-08-07T15:16:05.060920`, `scheduler_running=True`,
  and failure key count 0.
- Latest relevant scheduler successes:
  `check_database_availability=2026-08-07T15:16:05.082137`,
  `kalorimetry_db_import=2026-08-07T15:16:13.450217`,
  `score_new_kalorimetry_measurements=2026-08-07T15:16:13.586755`,
  `detect_kalorimetry_events_from_scores=2026-08-07T15:16:13.613301`,
  and `quarter_hour_job=2026-08-07T15:16:13.653971`.
- Production virtual-environment verification returned
  `Production Python environment matches requirements-production.lock.txt.`
- Local Caddy/SNI HTTPS returned 200. Local HTTP returned 308 redirecting to
  `https://monitoring.armexholding.cz/`.

Required post-restart checks:

1. Confirm boot time is after `2026-08-07 15:20 +02:00` and
   `API_dashboard_caddy` ran after boot with result 0.
2. Confirm expected listeners 80/443/2019/8000/8001 plus tailnet 9443, with
   no 8010/8011.
3. Confirm local API live/ready, Streamlit health, Caddy admin, and protected
   auth 401 without bearer.
4. Confirm scheduler heartbeat is fresh and the first post-boot
   `quarter_hour_job`/database/import/scoring checks are successful with no
   new failure keys.
5. Verify production virtual-environment lock still matches.
6. Verify tracked/deployed Caddyfile hashes match.
7. Re-run aggregate July 2026 plynomery billing validation and require
   `current_meter_count=7`, `previous_meter_count=7`, and `issue_count=0`.
8. Load the admin `Fakturacni odecty` page, create/download the July 2026 PDF
   report, and verify the vodomery-style graphics are live. Do not perform a
   test database save.

Known risks/gaps:

- This restart is only for loading the report renderer styling into the live
  Streamlit process. It does not authorize database corrections, meter-reset
  billing support, alert/report delivery changes, Caddy changes, monitoring
  task restoration, or unrelated production writes.
- Supervision-center monitoring task restoration remains a separate OPS-002
  gate and is not part of this restart.

### 2026-08-10 07:37 +02:00 - Plynomery billing PDF style post-restart verification

- Windows booted at `2026-08-10 07:03:46 +02:00`, after the
  `2026-08-07 15:20 +02:00` pre-restart handoff. Startup task
  `API_dashboard_caddy` ran at `2026-08-10 07:03:56 +02:00` with result 0.
- Expected listeners 80, 443, 2019, 8000, 8001, and tailnet 9443 were
  present; temporary listeners 8010/8011 were absent. Sanitized port ownership
  showed Caddy on 80/2019, Caddy plus Tailscale on 443, Python on 8000/8001,
  and Tailscale on 9443.
- Local API live/ready, Streamlit health, and Caddy admin returned HTTP 200.
  Protected `/api/v1/auth/me` without a bearer token returned HTTP 401.
- Scheduler was running with fresh heartbeat `2026-08-10T07:29:02.429543`.
  The post-boot `quarter_hour_job`, database availability check, kalorimetry
  import, kalorimetry scoring, and kalorimetry event detection were successful
  at approximately 07:16 with zero 24-hour failure counts.
- Production virtual-environment verification returned
  `Production Python environment matches requirements-production.lock.txt.`
- Tracked and deployed Caddyfile SHA-256 hashes matched:
  `08CDF04AFC4F856FEC8DFE4AB2E07A746763B152CA91553E349CCCE8E6D3DF2C`.
  Local Caddy/SNI HTTPS returned 200 HTML, and local HTTP returned 308 to
  `https://monitoring.armexholding.cz/`.
- Read-only July 2026 plynomery billing validation returned
  `current_meter_count=7`, `previous_meter_count=7`, `branch_count=7`, and
  `issue_count=0`. The in-memory report HTML contained the reviewed style
  markers, and the in-memory PDF render produced valid PDF bytes.
- Focused billing regression passed: `13 passed` for
  `tests/test_plynomery_billing.py`.
- Authenticated browser loading/clicking of the Streamlit admin page was not
  performed from the agent environment because no admin browser session or
  credential was available. No test save, database write, runtime config
  change, secret readout, monitoring-agent state change, or unrelated
  production mutation was performed.

### 2026-08-10 - Plynomery billing PDF accepted as complete

- User confirmed the `Plynomery / Fakturacni odecty` PDF work is complete and
  satisfactory.
- Report creation remains a manual admin-dashboard action. No scheduler
  integration, scheduler manual-run entry, automatic email delivery, or report
  recipient configuration is needed.
- The report remains actual/billing-only, using manual billing readings and
  interval-bound submeter snapshots rather than prediction-profile data.
- `PLY-001` was moved from active work to completed work in the documentation.
  This documentation update changed no application code, production database
  row, runtime configuration, scheduler state, credential, or monitoring-agent
  state.

### 2026-08-10 - SmartFuelPass Excel import implemented

- The active SmartFuelPass dashboard workflow was changed from the paused
  Cloudflare/browser login page to `Nabijecky / Import`.
- Added an Excel parser for `ChargingSessions` `.xlsx` exports. It maps the
  workbook to the existing `monitoring.smartfuelpass_relace` shape, imports
  only `Stav = Dokončeno`, uses `Suma`, normalizes location to the existing
  short DB format, preserves existing interval time semantics, and sets
  `battery_status=NULL`.
- Added admin-only FastAPI preview/import endpoints. Preview is read-only and
  marks rows as new, existing, existing with differences, or ignored. Import is
  insert-only by `id_relace`; existing rows are never updated from Excel.
- The supplied sample was checked through the new preview path without writing
  to the database: 16 parsed rows, 4 completed rows, 2 new importable rows, 2
  existing rows with differences, and 12 ignored rows.
- Focused verification passed:
  `tests/test_smartfuelpass_excel_import.py`,
  `tests/test_smartfuelpass_interactive.py`,
  `tests/test_dashboard_navigation_config.py`, and
  `tests/test_api_authorization_regression.py` returned `263 passed`.
- `git diff --check` passed with only line-ending normalization warnings.
  Documentation was updated in AGENTS, decisions, backlog, completed work, and
  session notes. No production import/write was executed.

### 2026-08-10 - SmartFuelPass Excel import accepted as complete

- User confirmed the `Nabijecky / Import` page works as intended in operation.
- `SFP-001` remains completed; no further import-page work is tracked in the
  active or backlog work indexes.
- This update records operator acceptance only. The agent did not inspect raw
  imported data, read credentials/session artifacts, or execute a production
  import/write.

### 2026-08-10 - Plynomery billing PDF kalorimetry allocation added

- The manual `Plynomery / Fakturacni odecty` PDF now includes actual
  kalorimetry-based allocation detail for selected gas meters while remaining
  manual, actual/billing-only, and outside scheduler/report delivery.
- Static allocation mapping was added for `INNOGY_A` through `Amt1`-`Amt3`,
  `G_P1` through `Gmt1`-`Gmt5`, and `G_P3` through `Gmt6`-`Gmt8`. `Bmt1`-`Bmt3`
  were intentionally excluded because metadata identifies their source as the
  B-building electric boiler, not a gas meter.
- Allocation uses actual cumulative `spotreba_energie` snapshots from
  `monitoring.Mereni_kalorimetry_vse` at the same previous/current
  billing-reading timestamps as the gas comparison. It does not use
  kalorimetry predictions or selected-model/profile snapshots.
- Focused billing regression passed with `16 passed`; targeted modules
  compiled. A read-only July 2026 smoke check found seven branches, three
  allocation groups, 11 configured kalorimeters, no missing configured
  kalorimeters, complete `G_P1`/`G_P3` allocations, and a visible
  zero-energy-total state for `INNOGY_A`. The same read-only report rendered
  valid PDF bytes.
- No database write, scheduler change, runtime configuration change, report
  delivery, credential/session readout, or raw measurement dump was performed.

### 2026-08-11 11:57 +02:00 - Vodomery sustained high usage pre-restart handoff

Reason for restart:

- Load the new vodomery `SUSTAINED_HIGH_USAGE` event and alerting/UI allowlist
  changes into the production scheduler, FastAPI, and Streamlit processes.
- The supported production recovery model remains a whole Windows workstation
  restart through the existing `API_dashboard_caddy` startup task; do not stop
  or recreate individual production processes for this activation.

Current task and conversation state:

- Completed: diagnosed the missed 2026-08-10 `E_V1` alert as an alerting
  semantics gap. The old pipeline scored the data and created short resolved
  `SPIKE` events, but it did not have a direct prediction-relative sustained
  high-usage event.
- Completed in source: added `SUSTAINED_HIGH_USAGE`, defined as four
  consecutive 15-minute scores where actual consumption is at least 2.0 times
  the active prediction, absolute deviation is at least `0.05 m3`, and actual
  consumption is at least `0.08 m3`. Event duration starts at the first
  qualifying score.
- Completed in source: normal vodomery event detection and outlier-review
  event rebuild share the same trigger helper; vodomery alert-rule duration is
  inclusive; DB check constraints, API validation allowlists, and Streamlit
  labels/filters include the new event type.
- Pending: restart the workstation, verify the runtime stack, wait for one
  post-boot vodomery quarter-hour pipeline cycle, then configure the first
  production alert rule only after explicit operator confirmation of
  recipient, severity, and scope.
- First action after restart: read `AGENTS.md`,
  `agents/decisions/DECISIONS.md`, and this handoff; run
  `git status --short`; confirm boot after `2026-08-11 11:57 +02:00` and
  confirm `API_dashboard_caddy` result 0 after boot.

Working tree and deployment:

- The working tree is intentionally non-clean from the vodomery alerting work.
  Do not reset, checkout, clean, delete, overwrite, commit, push, or create a
  code-integrity baseline during restart handling.
- `git status --short` before writing this handoff showed:
  - `M AGENTS.md`
  - `M agents/decisions/DECISIONS.md`
  - `M agents/work/ACTIVE.md`
  - `M moduly/apps/dashboard/alerting_shared.py`
  - `M moduly/apps/dashboard/overview_shared.py`
  - `M moduly/apps/dashboard/pages/4_vodomery_anomalie_eventy.py`
  - `M moduly/apps/dashboard/pages/7_vodomery_alerting.py`
  - `M moduly/mereni/vodomery/alerting/service.py`
  - `M moduly/mereni/vodomery/database/alerting.py`
  - `M moduly/mereni/vodomery/database/models.py`
  - `M moduly/mereni/vodomery/database/outlier_review_apply.py`
  - `M moduly/mereni/vodomery/vodomery_events.py`
  - `M tests/test_dashboard_alerting_shared.py`
  - `M tests/test_vodomery_alert_rule_validation.py`
  - `?? tests/test_vodomery_alert_service.py`
  - `?? tests/test_vodomery_events.py`
- This handoff additionally modifies `agents/history/SESSION_NOTES.md`.
- Relevant source behavior:
  `moduly/mereni/vodomery/vodomery_events.py` owns the new event constants,
  trigger config, event-table ensure path, DB event check-constraint update,
  duration handling, and opening aggregate calculations.
  `moduly/mereni/vodomery/database/outlier_review_apply.py` uses the same
  trigger/duration helpers during event rebuilds. `moduly/mereni/vodomery/alerting/service.py`
  changed alert duration matching from strictly greater-than to inclusive.
  Dashboard pages and shared modules now expose `SUSTAINED_HIGH_USAGE`.
- Verification before restart: production compile passed for the touched
  vodomery/dashboard modules. Focused pytest in `.venv` passed with
  `13 passed`:
  `tests/test_vodomery_events.py`,
  `tests/test_vodomery_alert_service.py`,
  `tests/test_vodomery_alert_rule_validation.py`,
  `tests/test_dashboard_alerting_shared.py`, and
  `tests/test_dashboard_overview_shared.py`.
- No production alert rule was created, no historical events were backfilled,
  no email delivery was triggered, and no production database data row was
  intentionally changed by the implementation session.
- Runtime schema note: after the new code is loaded, the event engine and
  alert-rule write path may update PostgreSQL check constraints to allow
  `SUSTAINED_HIGH_USAGE`. This is the intended additive compatibility update;
  it is not a manual data backfill.

Sensitive and runtime artifacts:

- Do not print, change, delete, or commit `.env`, database credentials, bearer
  tokens, cookies, ProgramData proxy credentials, raw authenticated Health
  responses, raw meter data, scheduler locks, SmartFuelPass/session data,
  monitoring-agent credentials/state, or operational database row dumps.
- Do not create a test alert recipient, send a test email, run a historical
  event backfill, or execute unrelated manual scheduler/database operations
  during post-restart verification unless explicitly approved.

Expected processes/listeners after restart:

- FastAPI/Uvicorn on `127.0.0.1:8000`.
- Streamlit on `127.0.0.1:8001`.
- Scheduler `main.py` holding the scheduler process lock.
- Caddy on TCP 80/443 and admin `127.0.0.1:2019`.
- Tailscale tailnet listeners 443 and 9443 retained; temporary 8010/8011
  absent.

Expected application state:

- API live/ready: HTTP 200.
- Streamlit health: HTTP 200.
- Caddy admin `/config/`: HTTP 200.
- Protected `/api/v1/auth/me` without bearer token: HTTP 401.
- Scheduler running with a heartbeat newer than boot.
- First post-boot vodomery quarter-hour cycle should complete
  `check_database_availability`, `vodomery_db_import`,
  `score_new_measurements`, `detect_events_from_scores`, and
  `process_vodomery_alerts` successfully.
- Production virtual environment still matches `requirements-production.lock.txt`.
- Tracked and deployed Caddyfile SHA-256 hashes remain equal to
  `08CDF04AFC4F856FEC8DFE4AB2E07A746763B152CA91553E349CCCE8E6D3DF2C`.
- Dashboard/API alert-rule validation recognizes `SUSTAINED_HIGH_USAGE`.
- No `SUSTAINED_HIGH_USAGE` alert email is expected until an enabled
  production alert rule exists and a qualifying event is active.

Pre-restart runtime status at `2026-08-11 11:56 +02:00`:

- Windows boot: `2026-08-11 11:07:04 +02:00`.
- Startup task `API_dashboard_caddy`: `Ready`, last run
  `2026-08-11 11:07:14 +02:00`, result 0.
- Listeners were present on 80/443/2019/8000/8001 and tailnet 443/9443.
  Sanitized process names: Caddy owned 80/443/2019, Python owned 8000/8001,
  and Tailscale owned tailnet 443/9443. Temporary 8010/8011 were absent.
- API live 200, API ready 200, Streamlit health 200, Caddy admin 200, and
  protected `/api/v1/auth/me` without bearer 401.
- Scheduler was running with heartbeat `2026-08-11T11:52:20.871395`.
  Latest relevant successes: `check_database_availability`
  `2026-08-11T11:47:07.835505`, `vodomery_db_import`
  `2026-08-11T11:47:09.282869`, `score_new_measurements`
  `2026-08-11T11:47:14.774861`, `detect_events_from_scores`
  `2026-08-11T11:47:14.933628`, `process_vodomery_alerts`
  `2026-08-11T11:47:14.949453`, and `quarter_hour_job`
  `2026-08-11T11:47:16.573035`. No latest failure timestamp was present for
  those checked keys.
- Production virtual-environment verification returned
  `Production Python environment matches requirements-production.lock.txt.`
- Tracked and deployed Caddyfile SHA-256 hashes matched:
  `08CDF04AFC4F856FEC8DFE4AB2E07A746763B152CA91553E349CCCE8E6D3DF2C`.

Required post-restart checks:

1. Confirm Windows boot time is after `2026-08-11 11:57 +02:00` and
   `API_dashboard_caddy` ran after boot with result 0.
2. Confirm expected listeners 80/443/2019/8000/8001 plus tailnet 9443, with
   no 8010/8011.
3. Confirm local API live/ready, Streamlit health, Caddy admin, and protected
   auth 401 without bearer.
4. Confirm scheduler heartbeat is fresh and newer than boot.
5. Wait for the first post-boot vodomery quarter-hour cycle and require
   successful `check_database_availability`, `vodomery_db_import`,
   `score_new_measurements`, `detect_events_from_scores`,
   `process_vodomery_alerts`, and `quarter_hour_job`.
6. Verify production virtual-environment lock still matches.
7. Verify tracked/deployed Caddyfile hashes match.
8. Verify the loaded source recognizes `SUSTAINED_HIGH_USAGE` in
   `EVENT_CONFIG` and vodomery alert-rule `EVENT_TYPE_OPTIONS`.
9. In the admin dashboard, verify the vodomery alerting event-type selector
   contains `SUSTAINED_HIGH_USAGE`. If no authenticated browser session is
   available to the agent, record this as operator-verification required, not
   as a failed backend check.
10. After operator confirmation of recipient/severity/scope, create the pilot
    alert rule. Recommended initial rule:
    `event_type=SUSTAINED_HIGH_USAGE`, `send_on=ACTIVE`,
    `min_duration_minutes=0`, scoped either to `E_V1` or to the selected
    vodomery scope.

Known risks/gaps:

- The changes are uncommitted. A reset/checkout/clean before restart would
  remove the intended production activation.
- `SUSTAINED_HIGH_USAGE` will not necessarily appear immediately after
  restart; it requires qualifying post-checkpoint scores or later rebuilt
  history.
- A production alert rule still has to be created explicitly. Until then the
  new event type can be generated but will not send email.
- Public browser verification may require an existing admin session or
  operator action; do not print credentials or tokens to automate it.
- This restart does not authorize monitoring-agent task restoration,
  unrelated Caddy changes, database data corrections, historical alert
  delivery, or any non-vodomery production write.

### 2026-08-11 12:08 +02:00 - Vodomery sustained high usage post-restart verification

- Windows booted at `2026-08-11 12:00:51 +02:00`, after the
  `2026-08-11 11:57 +02:00` pre-restart handoff. Startup task
  `API_dashboard_caddy` was `Ready`, ran at `2026-08-11 12:01:01 +02:00`,
  and returned result 0.
- Expected listeners 80, 443, 2019, 8000, 8001, and tailnet 9443 were
  present. Temporary listeners 8010/8011 were absent. Sanitized ownership
  showed Caddy on 80/443/2019, Python on 8000/8001, and Tailscale on tailnet
  443/9443.
- Local API live/ready, Streamlit health, and Caddy admin returned HTTP 200.
  Protected `/api/v1/auth/me` without a bearer token returned HTTP 401. Local
  Caddy/SNI HTTPS returned 200 HTML, and local HTTP returned 308.
- Scheduler was running with fresh heartbeat `2026-08-11T12:06:06.132729`,
  newer than boot. The first post-boot vodomery cycle completed successfully:
  `check_database_availability` at `2026-08-11T12:05:05.086434`,
  `vodomery_db_import` at `2026-08-11T12:05:06.773278`,
  `score_new_measurements` at `2026-08-11T12:05:12.090305`,
  `detect_events_from_scores` at `2026-08-11T12:05:12.263307`,
  `process_vodomery_alerts` at `2026-08-11T12:05:12.292403`, and
  `quarter_hour_job` at `2026-08-11T12:05:13.945753`. No latest failure
  timestamp was present for those checked keys.
- Production virtual-environment verification returned
  `Production Python environment matches requirements-production.lock.txt.`
  Tracked and deployed Caddyfile SHA-256 hashes matched:
  `08CDF04AFC4F856FEC8DFE4AB2E07A746763B152CA91553E349CCCE8E6D3DF2C`.
- Production-venv imports confirmed `SUSTAINED_HIGH_USAGE` in vodomery
  `EVENT_CONFIG`, vodomery alert-rule `EVENT_TYPE_OPTIONS`, and dashboard
  alerting labels/options. PostgreSQL check constraints
  `ck_event_type_valid` and `ck_alert_rule_event_type_valid` also contain
  `SUSTAINED_HIGH_USAGE`.
- Authenticated Streamlit admin selector verification was not performed from
  the agent environment because no admin browser session or credential was
  available. Treat this as operator-verification required, not a backend
  failure.
- No production alert rule, historical backfill, email delivery, credential
  readout, raw operational row dump, runtime configuration change, unrelated
  production write, or monitoring-agent action was performed.

### 2026-08-11 - Vodomery sustained high usage operator confirmation

- User confirmed the `SUSTAINED_HIGH_USAGE` event type appeared in the
  dashboard alerting selector and configured a production rule from it.
- `VOD-001` was moved from active work to completed work. This documentation
  update records operator confirmation only; the agent did not create or edit
  the rule, inspect recipient details, send email, backfill history, or change
  production data.

### 2026-08-11 13:38 +02:00 - Plynomery long high usage pre-restart handoff

Reason for restart:

- Load the corrected plynomery `LONG_HIGH_USAGE` event timing and inclusive
  alert-duration matching into the production scheduler, FastAPI, and
  Streamlit processes.
- The supported production recovery model remains a whole Windows workstation
  restart through the existing `API_dashboard_caddy` startup task; do not stop
  or recreate individual production processes for this activation.

Current task and conversation state:

- Completed in source: existing plynomery `LONG_HIGH_USAGE` now stores
  event `start_time` at the first qualifying score in the consecutive run,
  not at the later eighth score that opens the event.
- Completed in source: opening `duration_minutes`, `max_z_score`,
  `avg_z_score`, and `total_deviation` are computed over the complete
  qualifying run that opened the event.
- Completed in source: plynomery alert-rule duration matching is inclusive,
  so a rule with `min_duration_minutes=30` matches a stored 30-minute event.
- Completed in source: normal plynomery event detection and outlier-review
  event rebuild share trigger, duration, and opening-stat helpers.
- Pending: restart the workstation and verify the runtime stack plus one
  post-boot plynomery quarter-hour cycle.
- First action after restart: read `AGENTS.md`,
  `agents/decisions/DECISIONS.md`, and this handoff; run
  `git status --short`; confirm boot after
  `2026-08-11 13:38 +02:00` and confirm `API_dashboard_caddy` result 0 after
  boot.

Working tree and deployment:

- The working tree is intentionally non-clean from the plynomery alert timing
  source update and documentation handoff. Do not reset, checkout, clean,
  delete, overwrite, commit, push, or create a code-integrity baseline during
  restart handling.
- Source changes:
  `moduly/mereni/plynomery/plynomery_events.py`,
  `moduly/mereni/plynomery/database/outlier_review_apply.py`,
  `moduly/mereni/plynomery/alerting/service.py`,
  `tests/test_plynomery_events.py`, and
  `tests/test_plynomery_alert_service.py`.
- Documentation changes:
  `agents/decisions/DECISIONS.md`, `agents/work/ACTIVE.md`,
  `agents/work/COMPLETED.md`, and `agents/history/SESSION_NOTES.md`.
- Verification before restart: direct plynomery alert/event tests passed with
  `14 passed`; broader adjacent regression for plynomery, outlier review,
  scheduler, dashboard alerting, and API authorization passed with
  `304 passed`; production Python compile passed; `git diff --check` passed
  with line-ending normalization warnings only.
- No production database row was intentionally changed, no historical event
  backfill was run, no alert email was sent, no alert rule or recipient was
  changed by the agent, and no runtime configuration was changed by the source
  update.
- Runtime rule context: one enabled plynomery rule exists for
  `LONG_HIGH_USAGE` with `severity_min=LOW`, `min_duration_minutes=30`, and
  `send_on=ACTIVE`; recipient details were not printed.

Sensitive and runtime artifacts:

- Do not print, change, delete, or commit `.env`, database credentials, bearer
  tokens, cookies, ProgramData proxy credentials, raw authenticated Health
  responses, raw meter data, scheduler locks, SmartFuelPass/session data,
  monitoring-agent credentials/state, or operational database row dumps.
- Do not send a test email, run historical event backfill, create or edit
  alert rules, or execute unrelated manual scheduler/database operations
  during post-restart verification unless explicitly approved.

Expected processes/listeners after restart:

- FastAPI/Uvicorn on `127.0.0.1:8000`.
- Streamlit on `127.0.0.1:8001`.
- Scheduler `main.py` holding the scheduler process lock.
- Caddy on TCP 80/443 and admin `127.0.0.1:2019`.
- Tailscale tailnet listeners 443 and 9443 retained; temporary 8010/8011
  absent.

Expected application state:

- API live/ready: HTTP 200.
- Streamlit health: HTTP 200.
- Caddy admin `/config/`: HTTP 200.
- Protected `/api/v1/auth/me` without bearer token: HTTP 401.
- Scheduler running with a heartbeat newer than boot.
- First post-boot plynomery quarter-hour cycle should complete
  `check_database_availability`, `plynomery_db_import`,
  `score_new_plynomery_measurements`,
  `detect_plynomery_events_from_scores`, `process_plynomery_alerts`, and
  `quarter_hour_job` successfully.
- Production virtual environment still matches `requirements-production.lock.txt`.
- Tracked and deployed Caddyfile SHA-256 hashes remain equal to
  `08CDF04AFC4F856FEC8DFE4AB2E07A746763B152CA91553E349CCCE8E6D3DF2C`.
- Loaded production source recognizes `EVENT_LONG_HIGH_USAGE`, stores
  qualified-run start time through the shared helper, and treats
  `min_duration_minutes` inclusively in plynomery alert matching.
- No plynomery alert email is expected until a qualifying active
  `LONG_HIGH_USAGE` event exists and matches an enabled rule.

Pre-restart runtime status at `2026-08-11 13:38 +02:00`:

- Windows boot: `2026-08-11 12:00:51 +02:00`.
- Startup task `API_dashboard_caddy`: `Ready`, last run
  `2026-08-11 12:01:01 +02:00`, result 0.
- Listeners were present on 80/443/2019/8000/8001 and tailnet 443/9443.
  Sanitized process names: Caddy owned 80/443/2019, Python owned 8000/8001,
  and Tailscale owned tailnet 443/9443. Temporary 8010/8011 were absent.
- API live 200, API ready 200, Streamlit health 200, Caddy admin 200, and
  protected `/api/v1/auth/me` without bearer 401.
- Scheduler was running with heartbeat `2026-08-11T13:36:07.039081`.
  Latest relevant successes: `check_database_availability`
  `2026-08-11T13:35:05.092367`, `plynomery_db_import`
  `2026-08-11T13:35:11.111572`, `score_new_plynomery_measurements`
  `2026-08-11T13:35:11.566749`,
  `detect_plynomery_events_from_scores`
  `2026-08-11T13:35:11.646509`, `process_plynomery_alerts`
  `2026-08-11T13:35:11.668035`, and `quarter_hour_job`
  `2026-08-11T13:35:12.344473`. No latest failure timestamp was present for
  those checked keys.
- Production virtual-environment verification returned
  `Production Python environment matches requirements-production.lock.txt.`
- Tracked and deployed Caddyfile SHA-256 hashes matched:
  `08CDF04AFC4F856FEC8DFE4AB2E07A746763B152CA91553E349CCCE8E6D3DF2C`.

Required post-restart checks:

1. Confirm Windows boot time is after `2026-08-11 13:38 +02:00` and
   `API_dashboard_caddy` ran after boot with result 0.
2. Confirm expected listeners 80/443/2019/8000/8001 plus tailnet 9443, with
   no 8010/8011.
3. Confirm local API live/ready, Streamlit health, Caddy admin, and protected
   auth 401 without bearer.
4. Confirm scheduler heartbeat is fresh and newer than boot.
5. Wait for the first post-boot plynomery quarter-hour cycle and require
   successful `check_database_availability`, `plynomery_db_import`,
   `score_new_plynomery_measurements`,
   `detect_plynomery_events_from_scores`, `process_plynomery_alerts`, and
   `quarter_hour_job`.
6. Verify production virtual-environment lock still matches.
7. Verify tracked/deployed Caddyfile hashes match.
8. Verify loaded production source imports `EVENT_LONG_HIGH_USAGE`, preserves
   the first qualifying timestamp through `_record_triggered_score`, and
   matches a plynomery alert rule when event duration equals
   `min_duration_minutes`.
9. Confirm no unexpected plynomery alert delivery failure appeared after the
   first post-boot cycle. Do not print recipient details or raw delivery rows.
10. Record the exact post-restart result here and stop to diagnose any
    listener, readiness, scheduler, import, event, alerting, hash, or
    authentication regression.

Known risks/gaps:

- The changes are uncommitted. A reset/checkout/clean before restart would
  remove the intended production activation.
- Corrected `LONG_HIGH_USAGE` timing does not rewrite existing historical
  event rows by itself. Future approved outlier-review rebuilds will use the
  corrected timing.
- A matching active event may not appear immediately after restart; it depends
  on future qualifying post-checkpoint scores.
- Public browser verification may require an existing admin session or
  operator action; do not print credentials or tokens to automate it.
- This restart does not authorize monitoring-agent task restoration,
  unrelated Caddy changes, database data corrections, historical alert
  delivery, or any non-plynomery production write.

### 2026-08-14 - Monitoring 0.8.1 continuous task restoration proof

- On the supervision station, elevated registration/start of
  `MonitoringAgentTest` from
  `C:\Users\tra\PycharmProjects\monitoring-agent-0.8.1-test` succeeded. The
  task was `Running`; `LastTaskResult=267009` / `0x41301` is the expected
  currently-running task status.
- The first audit after start retained degraded startup/recovery cycles with
  connection-error evidence. A later sanitized latest-cycle endpoint summary
  showed all nine endpoint keys (`live`, `ready`, `system_scheduler`,
  `scheduler_detail`, `system_runtime`, `system_database`, `system_proxy`,
  `system_smartfuelpass`, `external_web`) returning HTTP 200 / `success` on
  attempt 1.
- Audit v7 then reported eight complete contract-4/set-3 cycles, first
  recovery at cycle 5, latest heartbeat `healthy`, nine latest observations,
  zero latest transport failures, valid endpoint/cycle order, valid
  retry/attempt bounds, clean open continuous lifecycle, and no new
  concurrent-start, run-reentry, unclean, abandoned, incomplete, late/early, or
  overlap evidence.
- Roadmap item 1 is complete. Continue with roadmap item 2 only; do not run
  foreground continuous mode or `--once` while the Scheduled Task is running.
  `--check-config` and `--audit-state` remain safe concurrent diagnostics.
- The GitHub repository
  `https://github.com/mtravnicekarmex/monitoring-agent-0.8.1.git` is public at
  commit `02a90a4ae887867d20819e4b2b618d86f750c48d`; its manifest SHA-256
  matches
  `18A3E477E724EEA61F3EFDCBE303BEBE4DC298A4D646D37FE643D6CD9C49CBB1`.
  Runtime files matched the manifest with `core.autocrlf=false`, but
  `monitoring_agent/README.md` does not match the manifest and should be fixed
  before using GitHub checkout as a strict integrity source.

### 2026-08-14 - Monitoring item 2 incident lifecycle implemented locally

- `monitoring_agent/incidents.py` adds incident-rule version 1 as a pure local
  deterministic layer. It consumes already-normalized observation facts or
  complete-cycle snapshots and returns sanitized incident states/transitions.
  It does not read `.env`, perform network access, write state, create an
  outbox, send email, mutate the target application, or replace legacy alerts.
- The default rule table distinguishes `endpoint`, `target_wide_outage`,
  `observer_self_health`, and `supervision_center_blind_spot`. It defines
  confirmation thresholds, recovery thresholds, deterministic stale evidence
  checks, recurrence cooldown, target-wide suppression of per-endpoint
  retryable transport noise, and historical-evidence suppression for retained
  upgrade artifacts.
- `monitoring_agent/README.md` now records the item-2 rule table and explicit
  lifecycle semantics. `DEC-128` records the no-persistence/no-delivery
  boundary. `scripts/build_monitoring_agent_bundle.py` includes the new module
  in the future bundle allowlist, and the README warns not to rebuild changed
  source under the already verified 0.8.1 identity.
- Focused verification passed:
  `.venv\Scripts\python.exe -m pytest tests\test_monitoring_agent_incidents.py -q`
  returned `7 passed`; `.venv\Scripts\python.exe -m compileall
  monitoring_agent scripts\build_monitoring_agent_bundle.py` passed.
- Roadmap item 2 is complete locally. Continue with item 3 only: bounded
  incident store and delivery outbox. External delivery, report rendering,
  interpretation, process control, application/database writes, and
  legacy-alert replacement remain unauthorized.

### 2026-08-14 - Monitoring item 3 bounded incident store implemented locally

- `monitoring_agent/incident_store.py` adds bounded local
  `incident_state.json` persistence for normalized incident states, sanitized
  transition records, report references, and delivery-intent outbox items.
  The outbox has deterministic idempotency keys,
  pending/in-progress/sent/dead-letter state, due-claim state, retry backoff,
  and abandoned-claim
  recovery, but no sender adapter, recipients, credentials, message body,
  network access, or delivery authorization.
- Environment contract 3 now requires explicit local bounds for observation
  records, incident states, transition records, outbox items, delivery
  attempts, retry backoff, and abandoned-claim timeout. Legacy env v1/v2 remain
  loadable with conservative code defaults for controlled upgrade
  compatibility only.
- `ObserverStore.retain_recent_observations()` keeps whole recent cycles and
  atomically rewrites `observations.jsonl` after each runtime cycle. Corrupt
  incident state and corrupt observation history fail closed without overwrite.
- `monitoring_agent/.env.example`, `monitoring_agent/README.md`,
  `monitoring_agent/__main__.py`, `monitoring_agent/store.py`,
  `monitoring_agent/settings.py`, `monitoring_agent/__init__.py`, and
  `scripts/build_monitoring_agent_bundle.py` were updated for the candidate
  source. Do not rebuild or deploy this changed source under the already
  verified 0.8.1 identity.
- Focused verification passed:
  `.venv\Scripts\python.exe -m pytest tests\test_monitoring_agent_state_store.py -q`
  returned `8 passed`; `.venv\Scripts\python.exe -m pytest
  tests\test_monitoring_agent.py tests\test_monitoring_agent_incidents.py
  tests\test_monitoring_agent_state_store.py -q` returned `101 passed`;
  `.venv\Scripts\python.exe -m pytest tests\test_monitoring_facade.py
  tests\test_monitoring_agent.py tests\test_monitoring_agent_incidents.py
  tests\test_monitoring_agent_state_store.py -q` returned `114 passed`;
  `.venv\Scripts\python.exe -m compileall monitoring_agent
  scripts\build_monitoring_agent_bundle.py` passed.
- Roadmap item 3 is complete locally. Item 4 was completed later on
  2026-08-14; continue with item 5 only after separate delivery-boundary
  approval. External delivery, process control, application/database writes,
  recipient configuration, real email sending, and legacy-alert replacement
  remain unauthorized.

### 2026-08-14 - Monitoring item 4 pure report and draft prompt implemented locally

- `monitoring_agent/reporting.py` adds pure deterministic report and
  programming-agent prompt renderers over supplied normalized incident facts
  and optional bounded incident-store snapshots. The renderers do not read
  `.env`, inspect runtime state files, claim outbox items, send messages, open
  network connections, mutate incident state, or control processes.
- Reports separate verified facts, deterministic rule conclusions, historical
  qualifications/evidence gaps, and hypotheses. The outbox section reports
  delivery-disabled counts and never treats a pending outbox item as delivery
  authorization.
- The programming-agent prompt is bounded and explicitly draft-only. It asks
  for read-only diagnostic planning and does not authorize command execution,
  network contact, state mutation, service restart, delivery attempt, or
  legacy-alert replacement.
- Defensive redaction covers likely secret assignments, bearer values, URL
  query/fragment content, Windows user paths, and synthetic private
  identifiers. Raw credentials, `.env` contents, endpoint bodies, recipients,
  and private runtime state remain invalid report inputs.
- `monitoring_agent/README.md`, `monitoring_agent/__init__.py`,
  `scripts/build_monitoring_agent_bundle.py`, the roadmap, active work index,
  reporting handoff, `AGENTS.md`, and `DEC-130` were updated for the candidate
  source. Deployed 0.8.1 behavior is unchanged.
- Focused verification passed:
  `.venv\Scripts\python.exe -m pytest tests\test_monitoring_agent_reporting.py -q`
  returned `8 passed`; `.venv\Scripts\python.exe -m pytest
  tests\test_monitoring_agent.py tests\test_monitoring_agent_incidents.py
  tests\test_monitoring_agent_state_store.py tests\test_monitoring_agent_reporting.py -q`
  returned `109 passed`; `.venv\Scripts\python.exe -m pytest
  tests\test_monitoring_facade.py tests\test_monitoring_agent.py
  tests\test_monitoring_agent_incidents.py
  tests\test_monitoring_agent_state_store.py
  tests\test_monitoring_agent_reporting.py -q` returned `122 passed`;
  `.venv\Scripts\python.exe -m compileall -q monitoring_agent
  scripts\build_monitoring_agent_bundle.py
  tests\test_monitoring_agent_reporting.py` passed; `git diff --check` passed
  with line-ending normalization warnings only.
- Roadmap item 4 is complete locally. Continue with item 5 only: test-only
  delivery adapter design and approval. Production recipients, real delivery,
  programmer-agent execution, process control, application/database writes,
  and legacy-alert replacement remain unauthorized.

### 2026-08-14 - Monitoring item 5 delivery adapter source preflight implemented locally

- `monitoring_agent/delivery.py` adds a disabled-by-default test-only delivery
  adapter for incident outbox items. It is not wired into the polling loop and
  does not run unless called explicitly by a later operator-controlled
  workflow.
- Disabled mode does not claim outbox items, mutate `incident_state.json`,
  build a message, or call a transport. Enabled mode is restricted to
  `mode="test"` and requires one controlled test recipient from
  `DELIVERY_TEST_RECIPIENT`, an in-memory allowlist derived from the same
  recipient, supplied report text by `report_reference`, and an explicit
  transport object.
- Sanitized results include only outbox identity, incident key, action, report
  reference, recipient hash, attempt count, status, and coarse error code.
  Raw recipients, SMTP usernames, passwords, sender values, message bodies,
  credential values, and transport exception text are excluded from state and
  results.
- `OutlookEmailTransport` calls the standalone monitoring-agent
  `send_email_outlook()` function. It mirrors the existing local alarm-email
  Office365 STARTTLS pattern with TLS upgrade, login, send message, and retry
  only for known transient SMTP response codes, using `O_EMAIL` and `O_APP`
  for SMTP login/default sender, with `EMAIL`/`APP` accepted only as
  compatibility fallback. Tests use fake SMTP only; no real network connection
  or email send was performed.
- `monitoring_agent/delivery_cli.py` adds optional recipient hashing
  diagnostics, synthetic local outbox preparation, dry-run without claim, and
  confirmed `send-due` entry points. Synthetic preparation requires
  `--confirm PREPARE_SYNTHETIC_DELIVERY_TEST_STATE` and refuses an existing
  state file unless explicitly overridden. `send-due` requires
  `--confirm SEND_TEST_DELIVERY`, one exact `report_reference`, a claim id, a
  sanitized report file, `DELIVERY_TEST_RECIPIENT`, the existing alarm
  credential names `O_EMAIL` and `O_APP`, and optional exact `idempotency_key`;
  `.env` files are rejected as report input. No separate recipient-hash
  configuration is required. Delivery-test recipient variables use
  `DELIVERY_TEST_*`, not `MONITORING_AGENT_*`, to avoid the strict runtime
  schema. The polling runtime validates only `MONITORING_AGENT_*` keys from
  the env file, so `O_EMAIL`, `O_APP`, and `DELIVERY_TEST_RECIPIENT` may
  remain in the same local `.env` without changing the observer runtime
  contract.
- `monitoring_agent/README.md`, `monitoring_agent/__init__.py`,
  `monitoring_agent/.env.example`, `monitoring_agent/settings.py`,
  `scripts/build_monitoring_agent_bundle.py`, the roadmap, reporting handoff,
  active work index, `AGENTS.md`, and `DEC-131` were updated for the source
  preflight and the non-prefixed delivery-key env-loader compatibility.
- Focused verification passed:
  `.venv\Scripts\python.exe -m pytest
  tests\test_monitoring_agent_delivery_cli.py
  tests\test_monitoring_agent_delivery.py
  tests\test_monitoring_agent.py -q` returned `109 passed`; the broader
  monitoring matrix
  `.venv\Scripts\python.exe -m pytest tests\test_monitoring_facade.py
  tests\test_monitoring_agent.py tests\test_monitoring_agent_incidents.py
  tests\test_monitoring_agent_state_store.py
  tests\test_monitoring_agent_reporting.py tests\test_monitoring_agent_delivery.py
  tests\test_monitoring_agent_delivery_cli.py -q` returned `146 passed`;
  `.venv\Scripts\python.exe -m compileall -q monitoring_agent
  scripts\build_monitoring_agent_bundle.py tests\test_monitoring_agent.py
  tests\test_monitoring_agent_delivery.py
  tests\test_monitoring_agent_delivery_cli.py` passed.
- At this source-preflight point, roadmap item 5 remained open. Completion
  still required explicit approval of the exact recipient, credential boundary,
  runtime command, expected sanitized evidence, rollback/stop criteria, and one
  controlled message. The later same-day runtime proof is recorded below.
  Production recipients and legacy alerts remain unchanged.

### 2026-08-14 - Monitoring agent Git checkout update pushed

- The user chose direct Git iteration for the test-mode monitoring agent
  instead of creating a new ZIP/version for every change.
- The standalone repository
  `https://github.com/mtravnicekarmex/monitoring-agent-0.8.1.git` was cloned,
  updated with the local item 2-5 candidate source, committed, and pushed to
  `master` as `5cfc5916d3e83cdcc1eecd34f3f2719d62ec351c`
  (`Add monitoring agent test delivery flow`).
- The pushed checkout includes incident rules, bounded incident/outbox state,
  pure report/programming-agent prompt rendering, and the test-only delivery
  path using `O_EMAIL`, `O_APP`, and `DELIVERY_TEST_RECIPIENT`. `EMAIL`/`APP`
  remain accepted only as compatibility fallback.
- The standalone checkout compiled successfully. Runtime settings loaded from
  a synthetic env v3 file containing `O_EMAIL`, `O_APP`, and
  `DELIVERY_TEST_RECIPIENT`; delivery CLI `hash-recipient` loaded a synthetic
  env file and printed only a recipient hash.
- At push time, the next supervision-station step was to stop
  `MonitoringAgentTest`, pull `master`, run `--check-config`, then start the
  task again. The later same-day runtime proof is recorded below.

### 2026-08-14 - Monitoring item 5 controlled delivery test passed

- The supervision station verified `git rev-parse HEAD` at
  `5cfc5916d3e83cdcc1eecd34f3f2719d62ec351c` and `--check-config` returned
  configuration valid with endpoint count 9, env contract 2, and mode `test`.
- `hash-recipient --env-file .\.env` loaded `DELIVERY_TEST_RECIPIENT` and
  printed only the recipient hash.
- `prepare-synthetic` created one isolated synthetic
  `endpoint:system_database` outbox item and sanitized report under a temp
  delivery-test state, not the live agent state.
- `dry-run` for
  `controlled-test-report:v1:synthetic-endpoint-system-database` returned
  `due_count=1`, `mode="test"`, and `status="dry_run_ok"`.
- The explicitly confirmed `send-due` command returned sanitized success:
  `status="sent"`, `action="opened"`, `attempt_count=1`, and
  `error_code=null`.
- A follow-up `dry-run` for the same `idempotency_key` returned
  `due_count=0`, proving the sent synthetic outbox item was not pending for
  re-send.
- Roadmap item 5 is complete for the test-only delivery boundary. The polling
  loop remains unwired to automatic delivery; production recipients,
  production delivery channels, programmer-agent execution, remediation, and
  legacy-alert replacement remain unauthorized.

### 2026-08-14 - Monitoring item 6 draft interpretation contract implemented locally

- `monitoring_agent/interpretation.py` adds interpretation contract version 1
  over supplied `MonitoringReportSnapshot` objects.
- Interpretation runs only with explicit in-memory
  `InterpretationPolicy(enabled=True, mode="draft")`, an injected provider
  object, and at least one confirmed active incident. Candidate-only evidence,
  disabled policy, missing provider, provider exception, invalid output, or
  unsafe output falls back to the deterministic report.
- The policy records provider/model names, timeout, cost ceiling,
  prompt/output bounds, and item-count bounds. Permission-style flags for
  network, state mutation, process control, delivery, and alert suppression
  must remain false.
- The module adds no `.env` keys, provider credentials, network client,
  polling-loop integration, state writes, delivery, process control,
  remediation, or alert suppression. Real provider execution remains a later
  approval gate.
- `monitoring_agent/README.md`, `monitoring_agent/__init__.py`,
  `scripts/build_monitoring_agent_bundle.py`, roadmap, reporting handoff,
  active work index, `AGENTS.md`, and `DEC-134` were updated.
- Verification:
  `.venv\Scripts\python.exe -m pytest tests\test_monitoring_agent_interpretation.py -q`
  returned `9 passed`;
  `.venv\Scripts\python.exe -m pytest tests\test_monitoring_facade.py
  tests\test_monitoring_agent_interpretation.py
  tests\test_monitoring_agent_reporting.py tests\test_monitoring_agent_delivery.py
  tests\test_monitoring_agent_delivery_cli.py
  tests\test_monitoring_agent_incidents.py
  tests\test_monitoring_agent_state_store.py tests\test_monitoring_agent.py -q`
  returned `155 passed`; compileall passed; `git diff --check` passed with
  line-ending normalization warnings only.
- The standalone GitHub test repository was updated through the direct
  Git-pull workflow and pushed to `master` as
  `86ee42b058c74675976904c1e51a2f3677c5f138`
  (`Add draft interpretation contract`). The commit contains the new
  `monitoring_agent/interpretation.py`, package export, README updates, and
  regenerated manifest files with 19 declared runtime files.

### 2026-08-14 - Monitoring item 6 pulled and audited on supervision station

- The supervision station verified `git rev-parse HEAD` at
  `86ee42b058c74675976904c1e51a2f3677c5f138`.
- `py -3.14 run_monitoring_agent.py --check-config` returned configuration
  valid with endpoint count 9, env contract 2, and mode `test`.
- Audit-v7 reported endpoint set 3, 289 complete cycles, outcome counts
  283 healthy and 6 partial failure, latest heartbeat `healthy`, nine latest
  observations, zero latest transport failures, valid endpoint/cycle order,
  valid retry/attempt bounds, no incomplete/trailing observations, clean open
  continuous lifecycle, and zero concurrent-start, run-reentry, unclean,
  abandoned, or overlap evidence.
- This proves the pulled item-6 checkout did not regress the continuous
  observer. It does not authorize real interpretation-provider execution,
  automatic delivery, remediation, process control, or legacy-alert
  replacement.

### 2026-08-14 - Monitoring item 7 shadow comparison source preflight

- `monitoring_agent/shadow_pilot.py` adds shadow-pilot comparison contract
  version 1 for supplied sanitized monitoring-agent and legacy-alert
  detection/recovery events.
- The comparison is start-inclusive/end-exclusive by reviewed period,
  deduplicates each source stream, matches by `incident_key` inside a
  configured match window, and reports matched detections, confirmation delay,
  recoveries, recovery delay, duplicate counts/rates, false positives, false
  negatives, agent/legacy-only recoveries, and blind spots.
- Output is explicitly `mode="shadow_only"` and carries a safety boundary that
  legacy alerts remain authoritative.
- The module does not read `.env`, inspect databases, poll endpoints, call an
  interpretation provider, send email, mutate state, control processes,
  remediate, or suppress/replace legacy alerts. No new `.env` variables are
  required.
- `monitoring_agent/README.md`, `monitoring_agent/__init__.py`,
  `scripts/build_monitoring_agent_bundle.py`, roadmap, reporting handoff,
  active work index, `AGENTS.md`, and `DEC-135` were updated.
- Verification:
  `.venv\Scripts\python.exe -m pytest tests\test_monitoring_agent_shadow_pilot.py -q`
  returned `10 passed`;
  `.venv\Scripts\python.exe -m pytest tests\test_monitoring_facade.py
  tests\test_monitoring_agent_shadow_pilot.py
  tests\test_monitoring_agent_interpretation.py
  tests\test_monitoring_agent_reporting.py tests\test_monitoring_agent_delivery.py
  tests\test_monitoring_agent_delivery_cli.py
  tests\test_monitoring_agent_incidents.py
  tests\test_monitoring_agent_state_store.py tests\test_monitoring_agent.py -q`
  returned `165 passed`.
- The standalone GitHub test repository was updated through the direct
  Git-pull workflow and pushed to `master` as
  `3e7b94e9045527a1254b10066a3a34493577f025`
  (`Add shadow pilot comparison contract`). The commit contains the new
  `monitoring_agent/shadow_pilot.py`, package export, README updates, and
  regenerated manifest files with 20 declared runtime files. The new
  `manifest.sha256` is
  `80f0539d3a4de8410e137664cc7122cdc47b8baa4b7190d323d3eea9b3ca5155`.
- This was only the 2026-08-14 source preflight for item 7. The remaining
  reviewed-period requirement was completed later on 2026-08-17 by the
  no-event baseline and synthetic file-comparison proof.

### 2026-08-14 - Monitoring item 7 pulled and audited on supervision station

- The supervision station verified `git rev-parse HEAD` at
  `3e7b94e9045527a1254b10066a3a34493577f025`.
- `py -3.14 run_monitoring_agent.py --check-config` returned configuration
  valid with endpoint count 9, env contract 2, and mode `test`.
- `Start-ScheduledTask -TaskName MonitoringAgentTest` initially failed from a
  non-elevated PowerShell with access denied, then succeeded from an elevated
  shell. The task state was `Running`.
- Audit-v7 reported endpoint set 3, 323 complete cycles, outcome counts
  317 healthy and 6 partial failure, latest heartbeat `healthy`, nine latest
  observations, zero latest transport failures, valid endpoint/cycle order,
  valid retry/attempt bounds, no incomplete/trailing observations, clean open
  continuous lifecycle, and zero concurrent-start, run-reentry, unclean,
  abandoned, or overlap evidence.
- This proved the pulled item-7 checkout did not regress the continuous
  observer. At that time it did not complete the reviewed-period shadow pilot;
  the remaining item-7 comparison requirement was completed later on
  2026-08-17. It did not authorize automatic delivery, real
  interpretation-provider execution, remediation, process control, or
  legacy-alert replacement.

### 2026-08-14 - End-of-day monitoring handoff

- Stop point, later superseded on 2026-08-17: roadmap item 7 had source
  preflight and remote non-regression proof, but still needed the
  reviewed-period shadow pilot.
- Last verified supervision-station checkout:
  `3e7b94e9045527a1254b10066a3a34493577f025`.
- Last verified runtime: `MonitoringAgentTest` was running after elevated
  start; audit-v7 latest heartbeat was `healthy` with nine observations and
  zero latest transport failures.
- Last verified aggregate: 323 complete cycles, 317 healthy and 6 partial
  failure, no incomplete/trailing observations, valid retry/order/timing, and
  zero concurrent-start, run-reentry, unclean, abandoned, or overlap evidence.
- Current implementation boundary: incident lifecycle, bounded store/outbox,
  deterministic reporting, test-only delivery, draft-only interpretation, and
  shadow-only comparison source exist. Automatic delivery, production
  recipients, real interpretation provider execution, remediation, process
  control, and legacy-alert replacement remain unauthorized.
- That next-session instruction was completed on 2026-08-17 by confirming the
  task, adding runtime shadow/file comparison proof, and closing item 7. Do
  not launch `--once` or a foreground continuous writer while the Scheduled
  Task is running.

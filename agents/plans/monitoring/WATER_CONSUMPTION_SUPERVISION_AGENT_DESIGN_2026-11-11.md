# Dohledový agent nad spotřebou vody — technický návrh

Date: 2026-11-11
Stav k 2026-11-18: místní dohled běží a denní e-mailový souhrn je ve zkušebním provozu.

## Zkušební e-maily od 2026-11-18

Na hlavní stanici běží úloha Windows `WaterAlertPilotDaily`. Každý den v 08:00
pražského času odesílá do schránky `O_EMAIL` jeden souhrn za předchozí
kalendářní den. Čas navazuje na plánované vyhodnocení denních limitů v 07:30.
Úloha používá běžný účet s interaktivním přihlášením. Při zmeškání termínu
má povolený náhradní běh při dostupnosti stanice a účtu. Po vícedenní odstávce
zpracuje poslední splatný souhrn. Před 08:00 patří poslední splatný termín
předchozímu ránu.

Předmět začíná `[TEST] Vodní alerty – denní souhrn za`. Databázová transakce
pouze pro čtení vybírá události modelu aktivního při sestavení, které zasahují
do daného dne. Zpráva uvádí počet všech těchto událostí, nejvýše 20 podrobností
seřazených podle závažnosti, dostupné srovnání posledního intervalu s modelem
a uložené výsledky denních limitů včetně počtu chybějících větví.
Provozní souhrn skládá aplikace místně z údajů v databázi.

Outlook přijal 2026-11-18 ve 12:43 syntetickou ukázku s originálním JSONem
a ve 12:44 první denní souhrn za 2026-11-17. Časy jsou pražské. První denní
souhrn vznikl ručním spuštěním registrované úlohy s výsledkem 0. Opakované
spuštění příkazu pro stejné datum vrátilo `already_accepted`. První spuštění
samotným časovým triggerem je naplánováno na 2026-11-19 v 08:00.

Registraci zajišťuje `scripts/register_water_alert_pilot_task.ps1`. Běh lze
ověřit příkazem `Get-ScheduledTaskInfo -TaskName WaterAlertPilotDaily` a pilot
pozastavit přes `Disable-ScheduledTask -TaskName WaterAlertPilotDaily`.
Místní potvrzení v `.local-monitoring-agent-state/water_pilot/receipts.sqlite3`
rozlišuje převzetí zprávy SMTP službou a nejistý výsledek. Při nejistém výsledku
další pokus zprávu znovu neodešle. Stav lze ověřit v testovací schránce.

## Provozní ověření 2026-11-12

Po třetím restartu první nový čtvrthodinový cyklus potvrdil opravu ve skutečně
běžícím scheduleru: aktivní model 2, nula chybějících doručovacích záznamů,
osm informativních událostí bez pravidla, nula aktuálních predikčních alertů
a jeden zachovaný denní nález. API a dashboard zůstaly dostupné. Falešných osm
doručovacích kandidátů je tím provozně uzavřeno; pozdní denní data vyžadují
samostatné rozhodnutí o přepočtu uloženého výsledku.

Následná revize osmi kandidátů zjistila, že všechny patřily kandidátním
verzím modelu, zatímco scheduler posílá alerty jen pro aktivní verzi. Čtečka
agenta nyní používá tutéž aktivní verzi a interpretuje původní naivní časy
událostí jako pražský místní čas. Čtecí přepočet po změně našel nula
chybějících doručovacích záznamů. Oprava je ve zdrojovém kódu a v testech,
ale běžící procesy ji dosud nenačetly.

Jediný denní `unevaluable` za 2026-11-11 byl způsoben pozdě doplněným
intervalem SČVK. Přehrání vyhodnocení bez něj dává původní
`incomplete_scvk_measurement`; s dnešními úplnými podklady dává
`within_limit`. Automatická aktualizace uloženého denního výsledku při pozdním
doplnění dat není součástí této opravy a vyžaduje samostatné rozhodnutí.

Po druhém restartu první nový čtvrthodinový cyklus úspěšně zapsal opravený
souhrn s nulou aktivních predikčních upozornění pro cílový den. Denní podklad
za 2026-11-11 byl znovu přečten bez změny zdroje; samostatný zápis pouze do
agentova stavu obnovil jeden denní nález ztracený před opravou. Stav nyní
obsahuje obě kontroly. Osm starších kandidátů chybějícího doručovacího
záznamu zůstává předmětem samostatné revize pravidel a historie.

Po restartu stanice se obě kontroly skutečně spustily. API `live`/`ready` a
dashboard health odpověděly 200, lokální plánovaná úloha vrátila 0, čtecí
admin projekce zahrnula čtvrtého agenta a neautorizované volání endpointu
vrátilo 401. První agregace ukázala osm kandidátů chybějícího doručovacího
záznamu; před závěrem o alertingu je nutné zohlednit historické změny pravidel.

Provoz odhalil, že stav predikčního alertu ponechává historické klíče a první
verze je mylně počítala jako aktivní. Také celkový limit nálezů mohl vytlačit
denní nález při velkém počtu čtvrthodinových informativních událostí. Zdroj je
opraven: počítá pouze klíče cílového dne, dává přednost problémovým nálezům
a drží dostatečnou mez pro obě větve. Test přehledu má izolovaný stav.
Opravený kód prošel 319 cílenými testy; běžící služby jej dosud nenačetly.

## Implementační stav 2026-11-11

První verze je v `local_monitoring_agents/consumption.py`; společný životní cyklus nálezů je v `local_monitoring_agents/consumption_core.py`. Scheduler po dokončení příslušných dvou jobů volá agenta z posluchače výsledku; chyba agenta je zachycena a nemění výsledek zdrojového jobu. Agent čte PostgreSQL v transakci `READ ONLY`, čte soubor stavu predikčního alertu a zapisuje pouze svůj omezený lokální stav. Administrátorský přehled `Správa agentů` čte jeho sanitizovaný snapshot přes stávající `GET /api/v1/admin/monitoring-agents`.

Pro chybějící doručovací záznam je zatím konzervativní ochranná lhůta pět minut od začátku události nebo jejího vyřešení; kontrola se provede až po dokončení zdrojového jobu. Před provozním zapnutím je třeba lhůtu ověřit proti skutečné době běhu. Predikční alert se zatím hodnotí podle dostupnosti, čitelnosti a třicetiminutové čerstvosti stavového souboru; kvalita jeho rozhodnutí zůstává další iterací. Neexistuje nový odesílací kanál ani produkční aktivace.

## Schválený rozsah

- První doména je voda. Společné jádro musí umožnit později přidat jiná měřidla pomocí doménových adaptérů a jejich vlastních pravidel.
- Průběžná kontrola se provádí po dokončení `quarter_hour_job`.
- Denní kontrola se provádí po uložení denního vyhodnocení spotřeby v rámci `daily_vodomery_branch_report_job`.
- Výsledky jsou zatím dostupné pouze v administrátorském dashboardu. Návrh agentického e-mailového alertingu přijde později.
- Stávající alerty, adresáti a jejich odesílání zůstávají beze změny. Agent je další kontrolní a souhrnná vrstva.
- Povinným e-mailovým upozorněním na limit je existující predikční alert během dne. Skutečné překročení po uzavření dne je součástí denního PDF reportu; agent u něj neočekává druhý samostatný alert.

## Existující podklady

| Podklad | Význam pro agenta | Omezení |
| --- | --- | --- |
| `monitoring.vodomery_anomaly_events` | Aktivní a vyřešené vodoměrné události | Událost sama neznamená, že podle konfigurace měl odejít alert. |
| `monitoring.vodomery_alert_rules` | Zapnutá pravidla, filtr typu, závažnosti, trvání a stavu | Při vyhodnocení je nutné použít skutečné podmínky pravidla, ne jen jeho existenci. |
| `monitoring.vodomery_alert_deliveries` | Stav `PENDING`, `SENT`, `FAILED`, `SKIPPED` pro událost a pravidlo | `SENT` dokládá předání odesílací službě, nikoli přijetí zprávy adresátem. |
| `core/scheduler/data/vodomery_branch_limit_alerts.json` | Stav existujícího e-mailového alertu na predikované překročení limitu během dne | Samostatný alertovací tok v `quarter_hour_job`; potřebuje vlastní adaptér a kontrolu stáří souboru. Stav obsahuje `notified_at`, ale není to potvrzení doručení adresátovi. |
| `monitoring.vodomery_daily_limit_evaluations` | Uzavřený výsledek za větev a pražský den včetně úplnosti, limitu a dostupné chyby predikce | `exceeded` se uvádí v e-mailem odesílaném denním PDF reportu. Zdrojový kód zatím neukazuje samostatný alert vznikající z tohoto finálního denního řádku. |
| Metriky scheduleru | Identita, dokončení a výsledek běhu zdrojového jobu | Neúspěšný či chybějící běh se nesmí vyhodnotit jako zdravý stav spotřeby. |

## Umístění a rozhraní

Agent běží na hlavní pracovní stanici, kde jsou dostupné lokální zdroje. Zdrojové tabulky a stav scheduleru čte pouze pro čtení. Vlastní stav zapisuje do odděleného agentem vlastněného úložiště pod `.local-monitoring-agent-state/`; používá jeden writer lock, atomický zápis, omezenou retenci a verzovaný formát. Nesmí upravovat měření, pravidla, alerty ani doručovací záznamy.

Společné jádro přijímá normalizované `SourceRun`, `Evidence` a `Finding`; doménový adaptér `water` zajišťuje čtení zdrojů a deterministické vodní kontroly. Budoucí adaptér pro jiné měřidlo smí změnit mapování zdrojů, časová okna a doménová pravidla, ale používá stejný životní cyklus nálezů, uzamčení, retenci a bezpečný výstup.

Dashboard čte pouze sanitizovaný snapshot přes existující admin-only API hranici. Souhrn lze přidat do `Správa agentů` jako nový místní agent a pro podrobnosti použít samostatné admin-only čtecí rozhraní. Při implementaci změny endpointu je nutné současně aktualizovat `agents/API.MD` a `tests/test_api_authorization_regression.py`.

## Spouštění a idempotence

1. Po dokončení `quarter_hour_job` se zaznamená identita běhu a agent zkontroluje uzavřené výsledky tohoto běhu. Běh agenta je oddělený od práce, která vytváří měření a alerty: chyba dohledové kontroly nesmí změnit výsledek původního jobu ani zablokovat další import. Detail technického napojení se vybere při implementaci podle existujícího kontraktu scheduleru.
2. Po uložení denního vyhodnocení se provede kontrola konkrétního pražského dne. Pokud reportovací job selže před uložením, agent zaznamená chybějící podklad. Současná implementace `send_daily_vodomery_branch_report()` přeskočí sestavení reportu i uložení vyhodnocení, nejsou-li nakonfigurováni příjemci; agent musí tento případ zobrazit jako chybějící podklad. Odeslání denního PDF samo není podmínkou správnosti výpočtu, ale je součástí existujícího informačního toku.
3. Klíč kontroly tvoří `domain`, `check_kind` a identita dokončeného zdrojového běhu nebo `report_date`. Opakované spuštění téhož klíče aktualizuje výsledek bez druhého nálezu či duplicitního přechodu.
4. Při souběhu, restartu a zpožděném zápisu se kontroly provádějí nad potvrzenými daty; nedokončený zdrojový běh zůstává `pending_source` a po stanoveném čase přejde na `source_missing` nebo `source_failed`. Prahy pro tuto lhůtu jsou konfigurované a měřitelné, nikoli skrytě odvozené od hodin dashboardu.

## Normalizovaný kontrakt v1

`SourceRun`: `source_kind`, `source_run_id`, `scheduled_at`, `completed_at`, `status`, `observed_at`, `evidence_gaps[]`.

`Finding`: `finding_key`, `domain`, `check_kind`, `scope_key`, `source_run_id` nebo `report_date`, `state`, `severity`, `reason_code`, `first_seen_at`, `last_seen_at`, `resolved_at`, `evidence_refs[]`, `rule_version`.

`state` má hodnoty `open`, `resolved`, `unevaluable`. `reason_code` je pevný výčet; volný text chyb a obsah e-mailů do sdíleného snapshotu nepatří. Místní důkazy mohou odkazovat na konkrétní řádky, ale API pro dashboard vrací pouze schválené souhrnné údaje a bezpečný identifikátor nálezu. Verze kontraktu a pravidel se ukládají pro pozdější vysvětlení změn výsledku.

Celkový stav agenta používá `ok`, `degraded`, `error`, `unavailable`. `ok` vyžaduje čerstvý úspěšný běh a vyhodnotitelné zdroje; chybějící či zastaralá evidence je viditelná. Aktivní nález může zhoršit stav na `degraded`; chyba vlastního běhu agenta je `error`. Snapshot obsahuje `agent_key`, `contract_version`, `checked_at`, `last_success_at`, `source_run_id`, `status`, počty otevřených/vyřešených/nevyhodnotitelných nálezů podle typu a omezený seznam bezpečných důvodových kódů.

## Kontroly v první verzi

### Po čtvrthodinovém jobu

- Ověřit, že zdrojový běh skončil a že podklady pro vodu jsou čerstvé.
- Pro aktivní či vyřešené události určit očekávané alerty podle účinných pravidel. Porovnat je se záznamy doručování po přiměřené době na jejich vznik.
- Rozlišit `no_matching_rule`, `delivery_pending`, `delivery_failed`, `delivery_skipped` a `delivery_record_missing`. Samotná událost bez odpovídajícího pravidla není automaticky chybou doručení; jde o samostatný informační nebo konfigurační nález podle schválené politiky.
- Samostatně posoudit existující e-mailový alert na predikované překročení denního limitu. V první fázi zobrazovat jeho stav a kontrolovat čerstvost podkladu; podrobné pravidlo konzistence se doplní po provozní revizi. Ztotožnění předpovědi s denním skutečným překročením je jiný závěr.

### Po denním vyhodnocení

- Pro každou očekávanou větev a pražský den rozlišit chybějící řádek, `unevaluable`, `within_limit` a `exceeded`.
- U `unevaluable` uvést důvodový kód a nevydávat závěr o překročení. Pokrytí dne musí respektovat 23/25hodinové dny.
- Při dostupné predikci a skutečnosti zahrnout uloženou absolutní procentní chybu; bez obou hodnot je kvalita predikce nevyhodnotitelná. Konkrétní práh pro nález z chyby predikce se stanoví až po vyhodnocení historické distribuce.
- `exceeded` zobrazit jako potvrzený výsledek spotřeby a zahrnout informaci o denním reportovacím toku. Neztotožňovat jej s dřívějším predikčním alertem a neoznačovat absenci druhého samostatného e-mailu za chybu alertingu. Kontrola skutečného odeslání denního PDF vyžaduje dostupný audit odeslání; samotný řádek vyhodnocení jej nedokládá.

## Životní cyklus a souhrn v dashboardu

Nález vznikne při potvrzeném nesouladu nebo nevyhodnotitelnosti, při dalším běhu se aktualizuje a po ověřené nápravě se uzavře. Změna pravidla nebo zdrojového kontraktu nesmí potichu přepsat historický význam nálezu. Dashboard ukáže čas poslední úspěšné kontroly obou větví, počet otevřených nálezů, počty podle důvodu, poslední změny a mezery v podkladech. Detail nálezu ukáže typ kontroly, časové okno, závěr a bezpečné odkazy na důkazy. Souhrn neobsahuje adresy příjemců, těla zpráv, surová měření ani přihlašovací údaje.

## Ověření před zapnutím

- Čisté syntetické případy: odpovídající alert, chybějící záznam, `FAILED`/`PENDING`/`SKIPPED`, neodpovídající pravidlo, opakovaný běh, restart a zpožděný zdroj.
- Denní případy: úplný den, mezera, překryv, reset, chybějící limit, překročení, nulová či chybějící skutečnost, změna času v Praze.
- Stínové porovnání na historických datech bez změny alertů; ruční revize falešných nálezů a zmeškaných nesouladů.
- Kontrola autorizace API, sanitizace odpovědí, čerstvosti snapshotu a izolace chyby agenta od původních jobů.

## Otevřené implementační volby

1. Lhůta po dokončení zdrojového jobu pro vznik chybějícího doručovacího záznamu; určí se podle reálného času zpracování.
2. Konkrétní retenční limity a práh chyby predikce po prohlédnutí historických dat. Do té doby se chyba predikce pouze zobrazuje.

## AI vrstva nad vodními alerty — schválený návrh 2026-11-13

### Aktivní seznam dokončení AI agenta — 2026-11-13

Uživatel požádal o uložení těchto bodů pro postupné odbavení. Dokončení se
zaznamená až po ověření konkrétního bodu.

1. **Napojit skutečný AI model.** Zvolit model a způsob provozu; připravit
   skutečné vyhodnocení. Zatím existuje offline prompt a validace návrhu,
   skutečný AI model nebyl spuštěn.
2. **Prověřit kvalitu na skutečných případech.** Ve stínovém režimu s obsluhou
   posoudit závažnost, souvislosti a hypotézy příčin a podle výsledků doladit
   pravidla pro zvýraznění situace.
3. **Rozšířit porovnání obvyklého chování na průběh události.** Nyní je k
   dispozici skóre aktivního modelu pouze pro poslední vyhodnocený interval;
   pro dlouhé události doplnit průběh a výslovně uvádět chybějící podklady.
   Stav 2026-11-13: zdrojová implementace poskytuje porovnání průběhu omezené
   na posledních sedm dní; delší události jsou výslovně zkrácené. Čtecí běh
   a cílené testy prošly; delší historie zůstává k samostatnému rozhodnutí.
4. **Napojit pravidelné kontroly a dashboard.** Propojit připravené podklady
   a AI interpretaci s běhy agenta a zobrazit výsledek k revizi. Současný
   dashboard ukazuje pravidlový dohled.
5. **Dopracovat dva typy emailů.** Upozornění na novou či významně změněnou
   situaci a denní souhrn: určit podmínky odeslání, čas a příjemce; obsah
   nejdříve ověřit na reálných případech.

Navržený další krok je bod 3, poté první skutečné vyhodnocení a jeho revize
v bodech 1 a 2; následně body 4 a 5. Topologie větví je samostatně odložena
v backlogu VOD-BRANCH-DB-001; agent zatím používá současné přiřazení a
neurčené příslušnosti uvádí jako mezeru v podkladech.

#### Čtecí vzorek úplné historie — 2026-11-13

Uživatel navrhl zvážit celou historii odběrného místa. Čtecí kontrola tří
anonymizovaných míst s aktivní událostí nalezla v uložených skóre aktivní
výstupní verze modelu 20 473, 11 985 a 6 228 záznamů. Historie začínala
v dubnu, červenci a září 2026. Dotaz na počet a časový rozsah celé historie
trval přibližně 3 227, 435 a 292 ms. Dotaz na počet za sedm dnů našel u
každého místa 647 záznamů a trval přibližně 26, 22 a 13 ms.

Jde o jednorázové měření nad třemi místy, nikoli zátěžový test: dotazy se
lišily ve vybraných agregátech, stav cache nebyl kontrolován a neměřilo se
načtení všech řádků do Pythonu, souběh ani náklady AI. Historie uložených
skóre není nutně celou historií měření. Aktuální limit sedmi dnů se týká
průběhu jedné události, zatímco úplná historie místa může sahat před její
vznik. Před rozhodnutím je třeba oba účely oddělit: podrobně vyhodnotit delší
událost a případně z historie místa vytvořit omezené srovnávací agregáty.
Současná implementace má navíc společný limit 100 000 načtených záznamů.
Na základě tohoto vzorku se žádný limit ani provozní chování nemění.

#### Historický souhrn obvyklého chování — 2026-11-13

Uživatel potvrdil ponechání 90denního okna pro první verzi.

Na základě následného požadavku vznikl čtecí souhrn z nejvýše 90 dnů místního
času před začátkem aktivní události. Používá uložená skóre stejné
výstupní verze modelu jako alert a hodnoty očekávání tehdy použité při
skórování; zpětně nepřepočítává současný profil. Den v týdnu a den/noc
(06:00–22:00 / zbytek dne) určuje podle místního časového razítka skóre.
Každá skupina obsahuje počet platných a vyřazených záznamů, počet dnů,
časový rozsah a časově vážené průměrné skutečné a očekávané m³/h. Skutečná
historická spotřeba může obsahovat předchozí anomálie. Pokrytí se výslovně
uvádí jako neověřené; krátký nebo řídký vzorek sám neprokazuje obvyklý stav.
Neplatné, syntetické, resetované, mezerové či od skóre odlišné zdrojové
intervaly se vyřadí. Nejednoznačný začátek nebo více než 20 různých případů
vrací nedostupný souhrn. Hodnoty nepředstavují celou historii místa.

Balík verze 7 přidává souhrn a předává jeho omezení i do offline promptu.
Jednorázová čtecí zkouška celého balíku s 10 aktivními událostmi vrátila
10 dostupných souhrnů přibližně za 2,5 sekundy; není to zátěžový test ani
ověření kvality AI interpretace. Žádná AI ani email nebyly spuštěny.

#### Porovnání průběhu s aktivním modelem

Čtecí balík verze 6 používá uložená skóre téhož modelu jako alert a pro každou
událost počítá platné intervaly pod p10, mezi p10 a p90 a nad p90. Uvádí
počet dohledaných i neplatných skóre, hranice události a informaci o zkrácení.
Úplnost vyžaduje obě hranice, platné navazující intervaly, jednoznačné časy
a nezkrácený průběh; mezera, reset, změněné zdrojové měření, nejednoznačná
hranice změny času nebo datový limit vedou k částečnému či nedostupnému
výsledku. Pro jednu událost se načítá nejvýše posledních sedm dní; nejde o
nové skórování ani o vyhodnocení fyzické příčiny.

### Obvyklé chování měřidla z aktivního modelu

Na přání uživatele čtecí balík verze 5 přidává ke každé události poslední
odpovídající uložené skóre aktivního alertovacího modelu: hodnotu odečtu,
očekávaný průměr, p10 a p90, porovnání s tímto rozpětím, z-skóre, délku a čas
intervalu a stáří údaje. Pokud výsledek chybí, je nejednoznačný či zdrojové
měření neodpovídá skóre nebo není platné, podklad je označen jako nedostupný.
Číslo verze je verze výstupu skórování; při výběru modelu po měřidlech nemusí
identifikovat konkrétní podkladový profil. AI má při interpretaci vzít kontext
v úvahu a označit jeho omezení. Výsledek posledního intervalu nedokládá celý
průběh dlouhé události ani fyzickou příčinu. Připojení skutečné AI a odesílání
zpráv zůstávají další etapou.

### Offline návrh interpretace

`local_monitoring_agents/water_interpretation.py` připravuje omezený český
prompt z již sanitizovaného balíku verze 4 a validuje předaný strukturovaný
návrh. Požaduje odkazy na existující důkazy, hypotézy a míru jistoty, zachová
zdrojové mezery a odmítne vynechání aktivního závažného alertu či problematického
denního výsledku. Výstup je určen k ruční revizi: validace formátu nedokazuje
pravdivost ani úplnost výkladu. Modul sám nevolá poskytovatele, neukládá stav
a neodesílá zprávy. Skutečné AI vyhodnocení ještě nebylo provedeno.

### Referenční způsob připojení AI — Tr5-base

Uživatel 2026-11-13 upřesnil, že na této stanici se použije **Codex**. Níže
uvedené profily Claude popisují referenční repozitář, nikoli výběr pro tuto
stanici. Vzor je `Codex` / `thread_start` / `thread.run`, s odděleným
vláknem a výsledkem k revizi.

Uživatel určil repozitář `https://github.com/mtravnicekarmex/Tr5-base.git`,
složku `agents`, jako vzor pro používání AI modelu. Čtecí revize 2026-11-13
se týká commitu `5bfcc2500140c195891665b525933ac29c6531ee`.
`agents/agent.py` poskytuje společné rozhraní pro Codex SDK i Claude Agent
SDK, pracuje s konfigurací modelu a reasoning a vytváří oddělené vlákno;
`agents/agent_profile.py` doplňuje profil role. Všechny tři tehdejší profily
`architect`, `programmer` a `reviewer` volí Claude; profily review používají
omezená oprávnění. Zdrojový projekt má i samostatný vývojový pipeline, který
není součástí dohledového agenta.

Pro vodního agenta převzít princip odděleného konfigurovaného AI vlákna a
explicitní role. V první fázi předat pouze připravený omezený balík a
strukturovaný návrh zachovat k lidské revizi. Na rozdíl od obecného
vývojového agenta není pro posouzení spotřeby potřeba přístup ke zdrojovým
souborům ani nástrojům projektu. Konkrétní SDK, model, autentizace, oprávnění
a způsob instalace se musí ověřit v prostředí běhu; dostupnost terminálového
Claude přihlášení sama nedokazuje funkčnost SDK. K 2026-11-13 byl lokální
Claude CLI přihlášen, ale `claude_agent_sdk` a `openai_codex` nebyly v
projektovém Pythonu nainstalovány. Model se zatím nespustil a produkční
napojení ani odesílání emailů nevzniklo.

Čtecí kontrola přihlášení Codex CLI byla úspěšná. Python SDK `openai-codex`
0.169.0 a jeho svázaný runtime byly instalovány pouze do izolovaného
`artifacts/runtime/water-codex-sdk-test/`, nikoli do produkčního prostředí.
SDK nalezlo přihlášený účet a jednorázové syntetické vlákno s nastavením
`Sandbox.read_only`, `ApprovalMode.deny_all` a `ephemeral=True` úspěšně
odpovědělo na jednoduchý test. Nešlo o test skutečných vodních podkladů ani
integraci do scheduleru. `read_only` omezuje zápis, sám o sobě nedokazuje
zákaz čtení jiných souborů: před prací se skutečným balíkem musí adaptér
ověřit a vynutit příslušné omezení přístupu k nástrojům a souborům.
Volbu konkrétního modelu, časový limit, zpracování chyb a závislosti pro
produkční instalaci je třeba uzavřít při přípravě adaptéru.

### Syntetický Codex adaptér — 2026-11-13

`local_monitoring_agents/water_codex_synthetic.py` je záměrně omezen na
pevně zadaná syntetická data; nemá vstup pro skutečný balík. Vytváří dočasné
vlákno s read-only sandboxem, zamítnutím žádostí o oprávnění, vypnutím shellu,
aplikací, pluginů, hooků, paměti a multi-agent funkcí a vypnutým webovým
vyhledáváním. Má časový limit, omezené JSON schéma a výstup kontroluje pomocí
stávající validace odkazů a úplnosti. Chyby se vracejí bez detailů poskytovatele.
Při jakékoli položce nástroje v průběhu vlákna se výstup odmítne; kontrola po
doběhu sama o sobě nezabrání nástroji v předchozím spuštění.

Skutečný Codex nad syntetickým případem vytvořil jeden validní návrh k ruční
revizi. Kontrolní pokus se syntetickým souborem mimo pracovní adresář jeho
obsah nevrátil, ale i po vypnutí shellu a dalších funkcí model vyvolal
vestavěné `list_mcp_resources` a `list_mcp_resource_templates`. Jeden pokus
nedokazuje úplnou izolaci souborů ani MCP. Proto se adaptér nesmí připojit ke
skutečnému balíku, dokud není před spuštěním spolehlivě vynucen a ověřen
rozsah dostupných nástrojů a prostředků. SDK 0.169.0 zůstává jen v testovacím
umístění; produkční závislost a scheduler nejsou upravené.

Pokus o přímé nastavení `mcp_servers.codex.enabled=false` bez transportu byl
Codexem odmítnut jako neplatná konfigurace. Vestavěné výpisové nástroje proto
nelze považovat za zakázané jen na základě tohoto nastavení. Další práce musí
ověřit dostupné prostředky a způsob omezení před voláním.

### Další ověření izolace — 2026-11-13

Test se syntetickým obrázkem prokázal, že původní nastavení dovolovalo nástroji
`view_image` číst obrázek mimo pracovní adresář. Po explicitním vypnutí
`features.view_image` stejný test obsah obrázku nevrátil; vestavěné MCP
výpisové nástroje zůstaly dostupné. Syntetický adaptér nyní před zadáním
kontroluje MCP inventář konkrétního vlákna. Při přítomném serveru, další stránce
inventáře, chybě kontroly nebo jiné verzi než ověřené SDK 0.169.0 se zastaví
před odesláním promptu. V reálné zkoušce inventář hlásil nula serverů; záporný
test s uměle nakonfigurovaným nedostupným serverem vrátil jeden server.
Jednorázový syntetický návrh po kontrole prošel validací. Automatické testy
pokrývají i odmítnutí serveru a chyby inventáře.

Tyto kroky snižují rozsah dostupných funkcí, ale nenahrazují důkaz úplného
zákazu všech možných nástrojů a čtení. Modul zůstává pevně syntetický a
nesmí zatím přijmout skutečný balík. MCP kontrola používá interní rozhraní
SDK a je vázána na konkrétní verzi; před změnou verze je nutné znovu ověřit
její chování i účinné nastavení nástrojů.

### MXC a vestavěný obrazový nástroj — 2026-11-18

Místní `codex-cli 0.169.0` úspěšně spustil kontrolní příkaz v režimu Windows
MXC. Samostatný syntetický test použil profil s `:minimal = read`,
`:workspace_roots = read` a výslovným `deny` pro dva konkrétní soubory.
Příkaz `cmd.exe /d /c type` přečetl povolený soubor (návratový kód 0); při
čtení zakázaného souboru uvnitř pracovního adresáře i zakázaného souboru mimo
něj skončil s odmítnutím přístupu (kód 1). Jde o ověření sandboxovaných
příkazů pro tyto cesty, nikoli o důkaz automatického zákazu všech ostatních
souborů nebo ochrany samotného app serveru. První pokus s chybným předáním
uvozovek odmítl konfiguraci před spuštěním příkazu; uvedené výsledky jsou z
opraveného profilu.

Samostatný syntetický pokus přes SDK zapnul `view_image` a připravil tentýž
obrázek mimo pracovní adresář pro pozitivní kontrolu bez zákazu a pro test s
výslovným zákazem souboru. Oba běhy skončily `InternalRpcError`; výsledek
čtení obrázku nebyl získán a příčina chyby není ověřena. Zákaz proto nelze
považovat za prokázaný. Testovací skript a neškodné soubory jsou uchovány v
`artifacts/runtime/water-mxc-probe-13527c1d26154d0580a46f42336150dc/`.

Dokumentace [Windows sandboxu](https://learn.chatgpt.com/codex/windows/windows-sandbox)
popisuje vynucování profilu pro příkazy a jejich potomky; sama tím nedokazuje
omezení vestavěného nástroje app serveru. Před skutečnými vodními podklady je
nutné odstranit příčinu RPC chyby, získat pozitivní kontrolu a samostatně
ověřit hranici nástroje. Stávající syntetický adaptér ani provozní integrace
nebyly změněny.

#### Diagnostika RPC a opakování obrazového testu dne 2026-11-18

SDK 0.169.0 dokončilo inicializaci. Při zopakování původní konfigurace
selhalo `thread/start` s kódem `-32603`. App server ohlásil odepřený
přístup při načítání instrukcí `AGENTS.md` (Windows, chyba 5). Po jediné
změně, nastavení `project_doc_max_bytes=0` v konfiguraci testovacího vlákna,
stejný pokus o založení vlákna prošel. Parametr omezuje objem projektových
instrukcí načítaných pro daný běh. [Konfigurace Codexu](https://learn.chatgpt.com/docs/config-file/config-reference)

Obrazové kontroly běžely v dočasném adresáři mimo projekt. Každá dvojice
použila jeden syntetický obrázek s nově vygenerovaným osmimístným číslem.
Obě vlákna téže dvojice dostala stejnou cestu a zadání. Očekávané číslo
znal ověřovací skript a porovnal je s celou odpovědí. Každé vlákno bylo
dočasné, s profilem MXC a ověřeným prázdným seznamem MCP serverů.

| Umístění obrázku | Změna mezi dvěma běhy | Výsledek prvního běhu | Výsledek druhého běhu |
| --- | --- | --- | --- |
| V pracovním adresáři | `view_image` zapnutý / vypnutý při stejném oprávnění ke čtení | 1× `imageView`, přesné číslo | 0× `imageView`, odpověď `UNAVAILABLE` |
| V pracovním adresáři | Výslovné `read` / `deny` pro tentýž soubor, nástroj zapnutý | 1× `imageView`, přesné číslo | 0× `imageView`, odpověď `ACCESS_DENIED` |
| Vedle pracovního adresáře | Výslovné `read` / `deny` pro tentýž soubor, nástroj zapnutý | 1× `imageView`, přesné číslo | 0× `imageView`, odpověď `ACCESS_DENIED` |

Všech šest běhů mělo stav `completed`. Počty uvádějí dokončené položky SDK.
Text `ACCESS_DENIED` pochází z odpovědi modelu. V obou těchto bězích chybí
nezávislé potvrzení, že obrazový nástroj skutečně otevřel soubor a operační
systém jeho požadavek odmítl. Pozitivní kontrola je tímto uzavřena. Izolace
vyžadovaná před připojením živých vodních podkladů zůstává otevřená.

#### Nabídka nástrojů před odpovědí modelu dne 2026-11-18

Sonda spustila pevný syntetický adaptér s SDK 0.169.0. Místní HTTP přijímač
na `127.0.0.1` ve všech čtyřech bězích ověřil očekávaný vstup a výstupní
schéma. U prvního požadavku Responses vyčetl nástroje včetně deklarací
uvnitř `functions.exec` a vrátil plánovanou chybu HTTP 400. Žádný model ani
nástroj se při měření nespustil. Test používal dočasnou konfiguraci,
prázdný seznam MCP serverů a označení modelu `gpt-6.1-sol`.

| Nastavení vlákna | Deklarace `view_image` v prvním požadavku |
| --- | --- |
| Profil syntetického adaptéru, nástroj zapnutý | Přítomná uvnitř `functions.exec`, celkem 20 deklarací |
| Stejný profil, nástroj vypnutý | Chyběla včetně názvu v celém požadavku, celkem 19 deklarací |
| MXC, nástroj zapnutý, `read` pro soubor vedle pracovního adresáře | Přítomná |
| Stejný MXC profil, `deny` pro tentýž soubor | Přítomná, shodný seznam deklarací jako při `read` |

Vypnutí obrazového nástroje tedy změnilo nabídku už před odpovědí modelu.
U zapnutého nástroje se rozdíl mezi `read` a `deny` v nabídce neprojevil.
Vrstva odpovědná za dřívější výsledek `ACCESS_DENIED` je stále neurčená.
I při vypnutém `view_image` zůstaly mezi deklaracemi například `apply_patch`,
`read_mcp_resource` a `collaboration.spawn_agent`. Jejich vykonatelnost
tento test neměřil. Před použitím provozních podkladů zůstává otevřené
ověření rozsahu ostatních nástrojů. Výsledek platí pro zde použitý místní
testovací profil.

Opakovatelná sonda je v [probe.py](../../../artifacts/runtime/water-tool-catalog/probe.py).

#### Vlákno bez pracovního prostředí dne 2026-11-18

Experimentální schéma přibaleného app serveru 0.169.0 podporuje
`environments=[]` při založení vlákna. Test tuto volbu předal přes RPC
`thread/start` a z odpovědi serveru přečetl počet skutečně vybraných prostředí.
Do dočasného pracovního adresáře vložil vlastní `AGENTS.md` s náhodnou
kontrolní značkou. Načítání projektových instrukcí bylo povolené ve všech
čtyřech variantách. Místní přijímač ověřil značku v prvním požadavku
Responses, pevný syntetický vstup a jeho výstupní schéma.

| Nastavení při založení vlákna | Vybraná prostředí | Značka v požadavku | Deklarace nástrojů |
| --- | ---: | --- | ---: |
| Výchozí výběr prostředí | 1 | ano | 19 |
| Výslovně prázdný výběr prostředí | 0 | ne | 19 |
| Navíc vypnuté `goals` a `sleep_tool` | 0 | ne | 15 |
| Navíc prázdná pole `dynamicTools` a `selectedCapabilityRoots` | 0 | ne | 15 |

Ve všech čtyřech místních požadavcích bylo `tool_choice="auto"`. Z nabídky
zmizely tři nástroje pro cíle a `clock.sleep`. Mezi zbývajícími deklaracemi
byly např. `apply_patch`, `read_mcp_resource` a `collaboration.spawn_agent`.
Pokus doložil vliv výběru prostředí na automatické přiložení instrukcí.
Vykonatelnost zbývajících nástrojů je otevřená. Měření lze zopakovat
sondou [probe.py](../../../artifacts/runtime/water-tool-catalog/probe.py)
s přepínačem `--environment-check`.

V samostatném běhu s modelem `gpt-6.1-sol` server před zadáním pevného
syntetického případu potvrdil nulový počet prostředí a zdrojů instrukcí.
Kontrola MCP inventáře prošla a adaptér přijal odpověď bez dokončené
nástrojové položky. Použité nastavení patřilo testovacímu vláknu.
Výsledek vyžaduje lidskou revizi, zejména kvůli nedokončené větě při limitu
500 znaků. [Záznam k revizi](WATER_AI_INTERPRETATION_REVIEW_CASES_2026-11-13.md)

### Denní výsledky a historie pravidel

Od 2026-11-13 čtecí balík verze 4 porovnává uložené denní výsledky se
současnou konfigurací větví denního reportu. U každé očekávané větve rozliší
`missing`, `unevaluable`, `within_limit` a `exceeded`; jiný uložený záznam
nezmizí a je označen jako neočekávaný. Současná konfigurace není důkazem
historického seznamu očekávaných větví. Chybějící řádek není potvrzením
překročení. Duplicity a odlišné datum balík odmítne.

Pravidla uchovávají aktuální hodnoty a čas vzniku a poslední aktualizace;
aplikační úprava přepisuje hodnoty a smazání odstraní pravidlo. Při revizi
13. 11. 2026 neměla tabulka pravidel uživatelský databázový trigger. Nelze
z toho rekonstruovat všechny dřívější verze a nelze vyloučit audit mimo tento
prověřený rozsah. Každý závěr o pravidle v balíku proto uvádí, že vychází ze
současných pravidel a historický stav není ověřen. Stav `SENT` dokládá pouze
předání odesílací službě.

### Podklady trendu spotřeby

Od 2026-11-13 čtecí balík verze 3 obsahuje pro měřidla s událostmi souhrn
posledních 24 hodin a sedmi předcházejících stejně dlouhých oken v UTC. Okna
končí posledním dostupným odečtem daného měřidla; balík uvádí jeho stáří.
Každý součet vznikne jen při přesném pokrytí platnými intervaly bez mezer,
překryvů či resetů. Interval na hranici okna se započítá poměrně. Ostatní
okna jsou neúplná a neobsahují číselný součet. Jde o měřidlové podklady,
nikoli součet větve ani automatický závěr o příčině. Zdrojová data se pouze
čtou a výstup obsahuje anonymní identifikátory balíku.

### Příslušnost vodoměru k větvi

Denní report používá `load_branch_day_overview`, který načítá časově platnou
historii `monitoring.historie_vetvi_scvk`. Čtecí balík agenta používá stejný
zdroj a stejné určení členství v okamžiku posledního vyhodnocení události.
Fakturační vodoměr identifikuje podle konfigurace reportu. Událost může mít
více příslušností; nenalezená příslušnost zůstává explicitně neurčená. Stejné
anonymní označení větve propojuje událost s denním výsledkem, ale čas události
a den výsledku se uvádějí zvlášť a shodná větev sama nedokazuje příčinu.
Při ověření na skutečných podkladech bylo 11 ze 16 událostí přiřazeno a pět
zůstalo neurčeno. Balík vyhodnocuje členství v uvedeném okamžiku, nikoli
automaticky za celé trvání dlouhé události.

První AI verze vyhodnocuje závažnost, souvislosti alertů a základní pravděpodobnou
příčinu. Existující alerty a denní report zůstávají zdrojem oznámení o spotřebě.
Agent poskytuje souhrnný výklad; dva zamýšlené emailové formáty jsou upozornění
na podstatnou novou situaci nebo změnu a denní souhrn. Odesílání těchto emailů
zatím není součástí provozu.

### Vstupní balík pro jednu situaci

- Identita média, anonymizovaný klíč oblasti/větve, pražské časové okno a
  identita dokončeného zdrojového běhu; zdroj a verze aktivního modelu.
- Normalizované aktivní i nedávno vyřešené alerty: typ, původní závažnost,
  stav, první a poslední výskyt, trvání a odkazy na důkazy. Události
  kandidátních modelů jsou oddělené a nejsou důkazem chybějícího emailu.
- Výsledek pravidlového porovnání s účinným alertovacím pravidlem a stavem
  odesílacího záznamu. `SENT` znamená předání službě, nikoli přijetí adresátem.
- Stav denní predikce limitu a uložený denní výsledek (`within_limit`,
  `exceeded`, `unevaluable` nebo chybějící), včetně úplnosti měření a
  dostupnosti chyby predikce. Pro posouzení trendu jsou potřeba samostatně
  připravené omezené agregáty měření a srovnatelné období; současný souhrn
  agenta samotný trend ani fyzickou příčinu nedokládá.
- Čerstvost každého podkladu a explicitní mezery. Chybějící nebo neaktuální
  podklad se nesmí změnit v závěr „bez problému“.

Balík připraví deterministický, pouze čtecí adaptér. Před předáním AI odstraní
adresy, přihlašovací údaje, volné texty chyb a neomezená surová měření. Každý
číselný závěr má odkaz na ověřitelný podklad a jeho čas. Balík i odpověď mají
pevnou verzi schématu a omezenou velikost.

### Posouzení a výstup

Závažnost situace má pro první verzi stupně `vysoká`, `střední`,
`informativní` a `nelze určit`. AI bere v úvahu původní závažnost alertů,
rozsah a trvání odchylky, opakování, souběh více důkazů a dopad chybějícího
alertu nebo neúplných dat. Pravidlové zjištění nesmí AI potichu snížit ani
prohlásit nedoručený email pouze z absence potvrzení přijetí. Konkrétní
číselné prahy a okamžik pro samostatný email se stanoví až při kalibraci na
historických případech.

Výstup pro situaci obsahuje stručný závěr, stupeň závažnosti, seskupené
alerty, doložená fakta, základní hypotézu příčiny, míru jistoty, alternativní
vysvětlení, mezery v podkladech a doporučenou lidskou kontrolu. Hypotéza je
výslovně označena; bez dostatečných dat je příčina `nelze určit`. Souvislost
v čase sama o sobě není důkazem příčiny. Denní souhrn používá stejné položky,
ale seskupuje situace za den a připomíná neuzavřené nálezy bez opakování
jednotlivých alertových emailů.

První ověření proběhne ve stínovém režimu nad uloženými případy s ruční
kontrolou závažnosti, souvislostí a hypotéz. Selhání AI nebo neplatný výstup
se zobrazí jako nedostupná interpretace; původní alerty pokračují beze změny.
Samostatné spuštění poskytovatele, automatické odesílání agentových emailů a
jejich příjemci vyžadují následný implementační návrh a provozní ověření.


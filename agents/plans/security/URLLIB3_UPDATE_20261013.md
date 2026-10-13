# urllib3: čtvrtá samostatná oprava závislosti

Datum: 2026-10-13. Stav: urllib3 2.8.0 nasazen; nezávislé kontroly a první plánovaný běh scheduleru prošly.

## Produkční nasazení a nezávislé ověření

- Uživatel spustil 2026-10-13 v 13:25 Europe/Prague schválený zvýšený příkaz
  `-Apply -Confirm DEPLOY_URLLIB3_2_8_0`. Místní zpráva
  `artifacts/security/urllib3_2_8_0_candidate/deployment_20261013_112528_438.json`
  uvádí `status=verified`, `stopped=true`, `installed=true`,
  `restarted=true` a `rollback_attempted=false`. Nové PID listenerů jsou
  dashboard 27696 a API 18880; Caddy zůstal na PID 5676. Scheduler byl
  obnoven jako očekávaná dvojice procesů Windows venv (PID 15364 a 8900).
- Aktivní produkční lock se přesně shoduje s připraveným kandidátem a obsahuje
  `urllib3==2.8.0`. Metadata instalace potvrzují verzi 2.8.0. V produkčním
  venv prošly `scripts/verify_production_environment.py` a `pip check`.
  Instalovaná verze prošla místním HTTP průchodem přes `urllib3.PoolManager`,
  `requests.Session` a klienta API dashboardu.
- API `/health/live` a dashboard `/_stcore/health` vrátily HTTP 200. Scheduler
  běží s čerstvým heartbeat. Živý audit locku hlásí nula nálezů pro urllib3;
  zbývají čtyři v dalších dvou balíčcích (`anyio`: 2; `soupsieve`: 2). Audit
  instalovaného prostředí má tytéž čtyři a další dva v `pip`. Výstupy auditu
  jsou v `artifacts/security/urllib3_2_8_0_candidate/deployed_audit/`.
- První čtvrthodinová úloha po nasazení začala 2026-10-13 v 13:31:00 a
  skončila úspěšně v 13:31:24 Europe/Prague; počet selhání za 24 hodin je nula.
  Scheduler dál běží a příští běh je naplánován na 13:46.

## Úspěšný zvýšený suchý běh

- Uživatel spustil opravený skript 2026-10-13 v 13:23:54 Europe/Prague.
  Zpráva `artifacts/security/urllib3_2_8_0_candidate/deployment_20261013_112354_333.json`
  má `mode=dry_run`, `status=ready`, `stopped=false`, `installed=false` a
  `restarted=false`. Identifikovala scheduler (2 procesy), API (4), dashboard
  (4) a ponechaný Caddy listener PID 5676. Příští čtvrthodinový job byl
  plánován na 13:31 místního času.
- Nezávislá kontrola po suchém běhu potvrdila nezměněný produkční lock
  `urllib3==2.7.0`, shodu s připravenou zálohou, oba ověřené wheel hashe,
  zdravé API a dashboard a běžící scheduler s čerstvým heartbeat.
- Produkční krok je připraven. Při spuštění `-Apply` skript opakuje všechny
  kontroly nad aktuálním stavem a odmítne zásah, pokud běží nebo brzy začne
  plánovaný job, procesy se změnily nebo některá služba neodpovídá.

## První zvýšený suchý běh

- Uživatel spustil skript 2026-10-13 v 10:11:57 Europe/Prague. Výstup má
  `status=failed`, `mode=dry_run`, `stopped=false`, `installed=false` a
  `restarted=false`. Příčinou bylo odstranění vnitřních uvozovek při předání
  krátkého `python -c` příkazu z PowerShellu; verze se proto neověřila.
- Kontrolu verze jsme upravili tak, aby název balíčku i očekávanou verzi
  předávala jako samostatné argumenty bez vnitřních uvozovek. Přesně tentýž
  příkaz nyní lokálně prochází pro produkční 2.7.0 i izolovanou 2.8.0;
  PowerShell syntaxe skriptu je platná. Zvýšený suchý běh je třeba opakovat.
- Po neúspěšném suchém běhu zůstaly produkční lock i instalace na 2.7.0;
  API a dashboard odpovídají a scheduler běží. K odstavení ani instalaci
  nedošlo.

## Druhý zvýšený suchý běh

- Uživatel spustil opravený skript 2026-10-13 v 10:47:31 Europe/Prague.
  Kontrola verze již prošla, ale bezpečnostní kontrola procesového stromu
  skončila `Unexpected child in scheduler process tree`. Zpráva má opět
  `mode=dry_run`, `status=failed`, `stopped=false` a `installed=false`.
- Bez zvýšených oprávnění zde nevidíme dost procesních údajů, abychom
  rozlišili legitimního potomka od cizího procesu. Ochranu jsme ponechali;
  suchý běh nyní v chybě uvede pouze jméno procesu, PID a PID rodiče, nikdy
  příkazový řádek ani cestu. Podle tohoto výstupu rozhodneme, zda lze
  konkrétní proces bezpečně zahrnout do řízeného restartu.

## Třetí zvýšený suchý běh a oprava identity venv

- Výstup z 2026-10-13 10:55:15 Europe/Prague označil jediného odmítnutého
  potomka scheduleru: `python.exe` PID 4348, rodič PID 4288. I tento běh
  skončil před odstavením nebo instalací.
- Produkční `pyvenv.cfg` ukazuje základní Python 3.14 interpret mimo adresář
  `.venv-production`. Windows venv spouští jeden běh dvojicí procesů:
  spouštěčem venv a základním interpretem. Původní kontrola chybně
  vyžadovala cestu venv u obou. Nová kontrola přijímá jen tyto dvě přesné
  cesty, očekávané příkazy a počty procesů (scheduler 2, API 4, dashboard 4).
- Caddy zůstává běžet a používá vlastní dvojici Python procesů pro rotaci
  logu. Nová kontrola ji identifikuje přes listener 2019, přesnou cestu
  `caddy.exe` a příkaz `--log-name caddy`; teprve potom ji vyjme z kontroly
  ostatních produkčních Python procesů. Žádné obecné povolení cizích
  potomků nebylo přidáno. Zvýšený suchý běh podle této opravy čeká na ověření.

## Důvod a rozsah

- Produkční lock a instalace mají `urllib3==2.7.0`. Živý audit hlásí tři
  nálezy, které mají opravu ve verzi 2.8.0. Oficiální vydání popisuje dvě
  opravy vysoké závažnosti (TLS HTTPS proxy a neomezené načítání délky chunku)
  a jednu střední (smyčka při streamování Deflate):
  https://github.com/urllib3/urllib3/releases/tag/2.8.0
- Projekt používá `requests` nad urllib3 pro klienta dashboardu, načítání
  počasí, SCVK vodoměry a vyhledávání na webu. Přímé použití urllib3 ani
  konfiguraci HTTPS proxy v projektovém Python kódu jsme nenašli. `requests`
  2.34.2 vyžaduje `urllib3>=1.26,<3`; Selenium 4.43.0 vyžaduje
  `urllib3>=2.6.3,<3.0`, takže 2.8.0 vyhovuje oběma deklaracím.
- Kandidát mění jen `urllib3` v `requirements-production.lock.txt` z 2.7.0 na
  2.8.0. Přímý `requirements-production.in` je přesně stejný. Kandidátní audit
  má pro urllib3 nula nálezů; zbývají čtyři nálezy v `anyio` (2) a
  `soupsieve` (2). Produkční prostředí a služby stále používají 2.7.0.

## Připravené ověření a návrat

- `artifacts/security/urllib3_2_8_0_candidate/` obsahuje oddělenou instalaci
  2.8.0, obě kola, kandidátní lock, audit a přesnou kopii starého balíčku,
  dist-info a obou produkčních manifestů. SHA-256 kol: 2.7.0 =
  `9FB4C81EBBB1CE9531CCE37674BBC6F1360472BC18CA9A553EDE278EF7276897`,
  2.8.0 = `0CF3CAE568D36AA9576B28DFB35F11328F1CB974CA7647D9475EBB86C75AC6E3`.
- Původní i izolovaná nová verze prošly lokálním HTTP průchodem přes
  `urllib3.PoolManager`, `requests.Session` a skutečného klienta dashboardu.
  Pod kandidátem prošlo 21 zaměřených testů webového vyhledávání, počasí a
  klientů dashboardu. Externí služby ani produkční data se při testu neměnily.
- `scripts/security/deploy_urllib3_2_8_0.ps1` má výchozí suchý běh a vyžaduje
  zvýšený PowerShell. Kontroluje přesné hashe kol a manifestů, stav startovací
  úlohy, klid a čas příštího běhu scheduleru, úplné identity procesových stromů,
  zdraví API/dashboardu a Caddy listener. S `-Apply -Confirm DEPLOY_URLLIB3_2_8_0`
  zastaví scheduler, dashboard a API, offline vymění jediný balíček a lockfile,
  ověří instalaci a obnoví API, dashboard a scheduler. Při neúspěchu po
  zahájení odstávky zkusí vrátit 2.7.0 a původní lockfile a obnovit služby.
  PowerShell syntaxe skriptu prošla kontrolou; první zvýšený suchý běh se
  zastavil na opravené kontrole verze a musí se opakovat.

## Produkční krok

Nejprve ve zvýšeném PowerShellu spustit bez parametrů
`scripts/security/deploy_urllib3_2_8_0.ps1` a zkontrolovat `status=ready`.
Tento krok nic neodstaví. Teprve po kontrole suchého běhu provést samostatně
odsouhlasenou krátkou odstávku. Následně nezávisle ověřit instalaci/lock,
`pip check`, lokální HTTP průchod, zdraví všech služeb, první další plánovaný
běh scheduleru a živý audit. Další balíčky řešit odděleně.

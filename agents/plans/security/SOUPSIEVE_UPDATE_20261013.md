# Soup Sieve: šestá samostatná oprava závislosti

Datum: 2026-10-13. Stav: Soup Sieve 2.9.1 nasazeno; nezávislé kontroly, živý audit a první plánovaný běh scheduleru prošly.

## Produkční nasazení a nezávislé ověření

- Uživatel spustil 2026-10-13 v 14:06 Europe/Prague zvýšený příkaz
  `-Apply -Confirm DEPLOY_SOUPSIEVE_2_9_1`. Místní zpráva
  `artifacts/security/soupsieve_2_9_1_candidate/deployment_20261013_120609_612.json`
  má `status=verified`, `stopped=true`, `installed=true`, `restarted=true` a
  `rollback_attempted=false`. Nové PID listenerů jsou API 18980 a dashboard
  21412; Caddy zůstal na PID 5676. Scheduler se obnovil jako dvojice procesů
  Windows venv (PID 18080 a 12212).
- Aktivní produkční lock se přesně shoduje s kandidátem a obsahuje
  `soupsieve==2.9.1`; metadata instalace potvrzují 2.9.1. Přímý manifest se
  nezměnil. V produkčním venv prošly ověření celé instalace proti locku,
  `pip check`, průchod Beautiful Soup a ohraničený test parseru. API
  `/health/live` a dashboard `/_stcore/health` vrátily HTTP 200.
- První čtvrthodinová úloha po nasazení začala 2026-10-13 v 14:16:00 a
  skončila úspěšně v 14:16:22 Europe/Prague; počet selhání za 24 hodin je
  nula. Scheduler dál běží a příští běh je naplánován na 14:31.
- Živý audit produkčního locku hlásí nula známých nálezů. Audit instalovaného
  prostředí hlásí dva záznamy pro `pip 26.1.2`, oba se stejným ID
  `PYSEC-2026-3721` (tedy jeden unikátní identifikátor). `pip` není v
  produkčním locku a jeho oprava vyžaduje samostatný krok. Výstupy jsou v
  `artifacts/security/soupsieve_2_9_1_candidate/deployed_audit/`.

## Zvýšený suchý běh

- Uživatel spustil 2026-10-13 v 14:02:51 Europe/Prague skript bez parametrů.
  Zpráva `artifacts/security/soupsieve_2_9_1_candidate/deployment_20261013_120251_567.json`
  má `mode=dry_run`, `status=ready`, `stopped=false`, `installed=false`,
  `restarted=false` a `rollback_attempted=false`. Identifikovala scheduler
  (2 procesy), API (4), dashboard (4) a ponechaný Caddy listener PID 5676.
  Příští čtvrthodinový job je plánován na 14:16 místního času.
- Nezávislá kontrola potvrdila shodu aktivních manifestů s návratovou kopií,
  hashe obou kol, produkční metadata verze 2.8.4, API a dashboard HTTP 200,
  běžící scheduler a poslední čtvrthodinový job `success` bez selhání za
  24 hodin. Produkční Soup Sieve a lock zůstávají na 2.8.4. Při použití
  `-Apply` skript všechny kritické kontroly opakuje nad aktuálním stavem.

## Důvod a rozsah

- Produkční lock a instalace mají `soupsieve==2.8.4`. Živý audit hlásí dva
  nálezy CVE-2026-86000 a CVE-2026-85999, pro které bezpečnostní záznamy
  uvádějí opravu od 2.9.0. Kandidátem je následná verze 2.9.1, která navíc
  opravuje chování některých prázdných atributových selektorů. Podklady:
  https://github.com/advisories/GHSA-gjv8-xp57-g29c,
  https://github.com/advisories/GHSA-j934-xhv5-fg8f a
  https://github.com/facelessuser/soupsieve/releases/tag/2.9.1.
- Soup Sieve je tranzitivní závislost Beautiful Soup. Projekt používá
  Beautiful Soup při zpracování webových výsledků a SmartFuelPass; ve vlastním
  Python kódu nebylo nalezeno volání `.select()` ani `.select_one()` s
  uživatelským selektorem. Beautiful Soup 4.14.3 požaduje `soupsieve>=1.6.1`,
  takže 2.9.1 vyhovuje. Přímý manifest `requirements-production.in` se nemění.
- Kandidátní lock mění jediný řádek `soupsieve==2.8.4` na
  `soupsieve==2.9.1`. Kandidátní audit celého locku má nula známých nálezů.
  Audit instalovaného prostředí bude potřeba až po nasazení; před změnou
  hlásil také dvě položky pro `pip`, který není součástí produkčního locku.

## Izolovaná příprava a ověření

- `artifacts/security/soupsieve_2_9_1_candidate/` obsahuje kandidátní lock,
  nezměněný přímý manifest, izolovanou instalaci, obě přesná kola a návratovou
  kopii původního balíčku, dist-info a obou manifestů. SHA-256 kol:
  2.8.4 = `E7E6B0769C8F51ED59ACAB6E994B00621096CFB1C640A7509295987388FBAF65`;
  2.9.1 = `4F4477399246B7A0C720A88CA2454B11CD6BB9AE4C9D170140786E916776C14C`.
- Staré i nové Soup Sieve prošlo izolovaným výběrem odkazů z HTML přes
  Beautiful Soup, včetně `:nth-child`, a kontrolou shody importu s metadaty
  instalace. S kandidátní verzí prošlo 69 existujících testů webového
  vyhledávání a SmartFuelPass. Dvě upozornění z `openpyxl` testy neovlivnila.
  Produkční venv a běžící služby zůstaly beze změny.
- Omezený místní probe vadného atributového selektoru z CVE-2026-86000
  skončil u délky 2 000 znaků pro 2.8.4 přibližně za 287 ms a pro 2.9.1
  přibližně za 0,7 ms. U délky 1 000 znaků šlo přibližně o 71 ms proti
  2,9 ms. Časy jsou orientační, ale potvrzují, že kandidát odstraňuje
  pozorované kvadratické zpomalení v tomto ohraničeném scénáři. Probe je v
  `artifacts/security/soupsieve_2_9_1_candidate/bounded_selector_probe.py`.
- `scripts/security/deploy_soupsieve_2_9_1.ps1` používá již provozně
  ověřený tříslužbový postup pro AnyIO. Kontroluje hashe kol a manifestů,
  stav boot úlohy, klid a další běh scheduleru, přesnou identitu procesových
  stromů, zdraví API/dashboardu a ponechaný Caddy listener. Bez parametrů
  provádí jen zvýšený suchý běh. `-Apply -Confirm DEPLOY_SOUPSIEVE_2_9_1`
  po opakované kontrole odstaví scheduler, dashboard a API, offline vymění
  jediný balíček a lockfile, ověří instalaci a služby obnoví. Při neúspěchu
  po odstávce se pokusí vrátit 2.8.4 i původní lockfile a služby znovu
  spustit. Syntaxe skriptu i zvýšený suchý běh prošly kontrolou.

## Další postup

1. Ve zvýšeném PowerShellu provést řízené nasazení pomocí
   `scripts/security/deploy_soupsieve_2_9_1.ps1 -Apply -Confirm DEPLOY_SOUPSIEVE_2_9_1`.
   Asistentova relace nemá administrátorská práva. Skript před odstávkou
   kontroluje aktuální stav, takže stará PID ani čas úlohy se nepřebírají.
2. Nezávisle ověřit produkční lock a instalaci, `pip check`, Beautiful Soup
   průchod, zdraví služeb, první další plánovaný běh scheduleru a živý audit.
   Nálezy pro `pip` vyhodnotit samostatně; nelze je uzavřít změnou Soup Sieve.

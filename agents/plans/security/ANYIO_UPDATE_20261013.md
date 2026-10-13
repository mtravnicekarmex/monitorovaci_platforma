# AnyIO: pátá samostatná oprava závislosti

Datum: 2026-10-13. Stav: AnyIO 4.14.2 nasazeno; nezávislé kontroly a první plánovaný běh scheduleru prošly.

## Produkční nasazení a nezávislé ověření

- Uživatel spustil 2026-10-13 v 13:40 Europe/Prague zvýšený příkaz
  `-Apply -Confirm DEPLOY_ANYIO_4_14_2`. Místní zpráva
  `artifacts/security/anyio_4_14_2_candidate/deployment_20261013_114021_958.json`
  má `status=verified`, `stopped=true`, `installed=true`, `restarted=true` a
  `rollback_attempted=false`. Nové PID listenerů jsou API 14760 a dashboard
  16768; Caddy zůstal na PID 5676. Scheduler se obnovil jako očekávaná dvojice
  procesů Windows venv (PID 29652 a 15296).
- Aktivní produkční lock se přesně shoduje s kandidátem a obsahuje
  `anyio==4.14.2`; metadata instalace potvrzují 4.14.2. Přímý manifest se
  nezměnil. V produkčním venv prošly ověření celé instalace proti locku,
  `pip check` a izolovaný průchod přes async/sync FastAPI endpointy, task group
  a `to_thread`. API `/health/live` a dashboard `/_stcore/health` vrátily
  HTTP 200, scheduler běží.
- Živý audit produkčního locku hlásí nula nálezů pro AnyIO; zbývají dva v
  `soupsieve`. Audit instalovaného prostředí má tytéž dva a další dva v
  `pip`. Výstupy jsou v
  `artifacts/security/anyio_4_14_2_candidate/deployed_audit/`.
- První čtvrthodinová úloha po nasazení začala 2026-10-13 v 13:46:00 a
  skončila úspěšně v 13:46:22 Europe/Prague; počet selhání za 24 hodin je
  nula. Scheduler dál běží a příští běh je naplánován na 14:01.

## Zvýšený suchý běh

- Uživatel spustil 2026-10-13 v 13:38:57 Europe/Prague skript bez parametrů.
  Zpráva `artifacts/security/anyio_4_14_2_candidate/deployment_20261013_113857_722.json`
  má `mode=dry_run`, `status=ready`, `stopped=false`, `installed=false`,
  `restarted=false` a `rollback_attempted=false`. Identifikovala scheduler
  (2 procesy), API (4), dashboard (4) a ponechaný Caddy listener PID 5676.
  Příští čtvrthodinový job je plánován na 13:46 místního času.
- Nezávislá kontrola potvrdila shodu aktivních manifestů s návratovou kopií,
  hashe obou kol, API a dashboard HTTP 200, běžící scheduler s čerstvým
  heartbeat a poslední čtvrthodinový job `success` bez selhání za 24 hodin.
  Produkční AnyIO a lock zůstávají na 4.13.0. Při použití `-Apply` skript
  všechny kritické kontroly opakuje nad aktuálním stavem.

## Důvod a rozsah

- Produkční lock a instalace mají `anyio==4.13.0`. Živý audit hlásí dva
  nálezy opravené ve verzi 4.14.2: chybné ověřování TLS certifikátu u
  mezinárodních doménových jmen a možný zásek procesu při zaplnění stderr.
  Podklady: https://github.com/agronholm/anyio/releases/tag/4.14.2 a
  https://github.com/agronholm/anyio/security/advisories/GHSA-82r6-8w77-94w6.
- Projekt AnyIO přímo neimportuje, ale používá jej Starlette/FastAPI. Starlette
  1.3.1 deklaruje `anyio>=3.6.2,<5`; kandidát 4.14.2 tomuto omezení vyhovuje.
  Nové AnyIO vyžaduje Python >=3.10 a `idna>=2.8`, obojí produkční prostředí
  splňuje. Přímý manifest `requirements-production.in` se nemění.
- Kandidátní lock mění pouze `anyio==4.13.0` na `anyio==4.14.2`. Jeho audit
  má nula nálezů pro AnyIO; zbývají dva v `soupsieve` 2.8.4. Samostatný audit
  instalovaného prostředí bude potřeba až po nasazení.

## Izolovaná příprava a ověření

- `artifacts/security/anyio_4_14_2_candidate/` obsahuje kandidátní lock,
  nezměněný přímý manifest, izolovanou instalaci, obě přesná kola a návratovou
  kopii původního balíčku, dist-info a obou manifestů. SHA-256 kol:
  4.13.0 = `08B310F9E24A9594186FD75B4F73F4A4152069E3853F1ED8BFBF58369F4AD708`;
  4.14.2 = `9F505DDA5AC9F0C8309B5E8BD445A8C2BF7246F3CE950121E45EA15BC41D1494`.
- Staré i nové AnyIO prošlo izolovaným testem souběžných synchronních a
  asynchronních FastAPI endpointů, task group a `to_thread`. Test současně
  kontroluje, že import balíčku a metadata verze pocházejí ze stejné instalace.
  S kandidátní verzí prošlo 259 existujících testů autorizace API a systémového
  zdraví. Produkční venv a běžící služby zůstaly beze změny.
- `scripts/security/deploy_anyio_4_14_2.ps1` vychází z již provozně ověřeného
  tříslužbového postupu pro urllib3. Kontroluje přesné hashe kol a manifestů,
  stav boot úlohy, klid a příští běh scheduleru, úplné identity procesových
  stromů, zdraví API/dashboardu a ponechaný Caddy listener. Bez parametrů
  provádí jen zvýšený suchý běh. `-Apply -Confirm DEPLOY_ANYIO_4_14_2`
  po opakované kontrole odstaví scheduler, dashboard a API, offline vymění
  jediné kolo a lockfile, ověří instalaci a služby obnoví. Při neúspěchu po
  odstávce se pokusí vrátit 4.13.0 i původní lockfile a služby opět spustit.
  PowerShell syntaxe i zvýšený suchý běh prošly kontrolou.

## Další postup

1. Ve zvýšeném PowerShellu provést řízenou krátkou odstávku pomocí
   `scripts/security/deploy_anyio_4_14_2.ps1 -Apply -Confirm DEPLOY_ANYIO_4_14_2`.
   Asistentova relace nemá administrátorská práva. Skript před odstávkou
   kontroluje aktuální stav, takže stará PID ani čas úlohy se nepřebírají.
2. Nezávisle ověřit produkční verzi a lock, `pip check`, HTTP/FastAPI průchod,
   zdraví všech služeb, první další plánovaný běh scheduleru a živý audit.
   `soupsieve` řešit jako následující samostatnou položku.

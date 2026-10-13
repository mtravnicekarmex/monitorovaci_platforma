# GitPython: třetí samostatná oprava závislosti

Datum: 2026-10-13. Stav: GitPython 3.1.62 nasazen a nezávisle ověřen.

## Výsledek produkčního nasazení

- Uživatel spustil schválený skript `scripts/security/deploy_gitpython_3_1_62.ps1`
  ve zvýšeném PowerShellu. Zpráva
  `artifacts/security/gitpython_3_1_62_candidate/deployment_20261013_071154_493.json`
  má stav `verified`: dashboard byl krátce zastaven a znovu spuštěn jako PID
  22020; API PID 4332 a Caddy PID 5676 zůstaly zachovány. Rollback nebyl nutný.
- Produkční lockfile se SHA-256 přesně shoduje s připraveným kandidátem.
  Instalované prostředí odpovídá lockfile; `pip check` nehlásí porušené
  závislosti. Produkční GitPython 3.1.62 prošel skutečnou Streamlit cestou
  `GitRepo` pro čtení tohoto lokálního repozitáře.
- API `/health/live` i Streamlit `/_stcore/health` vracejí HTTP 200. Scheduler
  po nasazení dále hlásí běžící stav. První následný čtvrthodinový běh začal
  2026-10-13 v 09:16:00 Europe/Prague a skončil v 09:16:29 se stavem `success`;
  počet selhání za 24 hodin zůstává nula.
- Živý audit produkčního lockfile má pro GitPython nula nálezů a sedm
  zbývajících nálezů ve třech jiných balíčcích: `anyio` 2, `urllib3` 3,
  `soupsieve` 2. Audit nainstalovaného prostředí navíc hlásí dva nálezy
  pro `pip` (celkem devět). Výstupy jsou v
  `artifacts/security/gitpython_3_1_62_candidate/deployed_audit/`.

## Původní stav a rozsah změny

- Před nasazením měl produkční lock `GitPython==3.1.50` a audit hlásil 32 záznamů. V projektu
  není přímé volání GitPython; balíček používá Streamlit pro čtení informací
  o lokálním repozitáři (`streamlit.git_util.GitRepo`).
- Nasazení změnilo pouze pin GitPython v `requirements-production.lock.txt` na
  `3.1.62`. Přímý `requirements-production.in` zůstává přesně stejný.
  Oficiální vydání projektu uvádějí bezpečnostní opravy řady 3.1.5x a další
  úpravu bezpečnosti podmodulů ve 3.1.62:
  https://github.com/gitpython-developers/GitPython/releases
- Přednasazovací audit kandidátního lockfile měl pro GitPython nula nálezů;
  celkově zbývalo sedm nálezů v `anyio` (2), `urllib3` (3) a `soupsieve` (2).

## Ověření a návrat

- `artifacts/security/gitpython_3_1_62_candidate/` obsahuje přesné wheel
  obou verzí, izolovaně nainstalovaný kandidát, kandidátní manifesty, audit
  a kopii aktuálního balíčku `git`, jeho dist-info a produkčních manifestů.
- SHA-256 wheelů: 3.1.50 =
  `D352ABE2908D07355014ABDD21DDF798C2A961469239AFEC4962E9DA884858F9`;
  3.1.62 =
  `7002251225E10E29D2E1F49E6532613FE5D5D9F0B6F1F02997A52B38FE56899E`.
- Staré i izolované nové prostředí prošlo načtením `GitPython` a skutečnou
  Streamlit cestou `GitRepo` nad tímto lokálním repozitářem pouze ke čtení.
- `scripts/security/deploy_gitpython_3_1_62.ps1` před zásahem ověří hashe,
  přesnou změnu lockfile, shodu se zálohou, zdraví služeb, scheduler a
  identitu čtyřprocesového stromu dashboardu. S `-Apply -Confirm
  DEPLOY_GITPYTHON_3_1_62` zastaví jen dashboard, offline nainstaluje jediný
  wheel, aktualizuje jen lockfile, ověří prostředí a Streamlit cestu, spustí
  dashboard a při chybě obnoví 3.1.50 a původní lockfile.

## Původní produkční postup

Skript se spouštěl ve zvýšeném PowerShellu po kontrole, že neběží scheduler job. Skript
obsahuje vlastní čerstvý preflight a při jeho selhání nic nemění. Po výsledku
`verified` byl nezávisle ověřen lock, `pip check`, Streamlit/GitPython průchod,
dashboard/API health a audit aktivního lockfile. Další balíčky řešit odděleně.

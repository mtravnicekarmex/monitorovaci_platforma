# Pillow: samostatná oprava další položky auditu

Datum: 2026-10-13. Stav: produkční nasazení ověřeno.

## Výsledek produkčního kroku

Uživatel spustil `scripts/security/deploy_pillow_12_3_0.ps1` ve zvýšeném
PowerShellu. Záznam
`artifacts/security/pillow_12_3_0_candidate/deployment_20261013_070000_461.json`
má `status=verified`: Pillow 12.3.0 nainstalováno, oba manifesty aktualizovány,
dashboard krátce zastaven a obnoven s PID 22496. API PID 4332 a Caddy PID 5676
zůstaly zachovány; scheduler běží. Návrat nebyl potřeba.

Nezávislá kontrola potvrdila shodu produkčního prostředí s lockfile,
syntetický průchod ReportLab → PDF → pypdfium2 → Pillow PNG → Streamlit,
dashboard HTTP 200 a API `ok`. Audit aktivního lockfile i instalace má pro
Pillow nula nálezů. Zbývá 39 nálezů ve čtyřech jiných balíčcích lockfile;
audit instalace má navíc dva nálezy pro pip, celkem 41 v pěti balíčcích.
Výstupy leží v `artifacts/security/pillow_12_3_0_candidate/deployed_audit/`.
První následující plánovaný `quarter_hour_job` v 09:01 místního času dokončil
úspěšně v 09:01:27; API, dashboard i Caddy měly při kontrole očekávané PID.

## Příprava a předchozí pokusy

Před úspěšným ručním spuštěním skončily opakované pokusy asistenta zrušením
Windows UAC ještě před otevřením zvýšené relace; tehdy neprovedly žádnou
produkční změnu.

Elevated kontrolní běh po doplnění kontroly nativních modulů skončil
`status=ready` v
`artifacts/security/pillow_12_3_0_candidate/deployment_20261013_064528_434.json`.
Zkontroloval čtyři další produkční procesy Pythonu; žádný nedržel nativní
modul Pillow. Dashboard zůstal běžet, API a Caddy mají původní PID.

## Důvod a rozsah

- Původní produkční lock měl `pillow==12.2.0` a audit v něm našel 25 záznamů.
  Pillow vyžadují Streamlit a ReportLab. Dashboard jej využívá mimo jiné při
  zobrazování PNG náhledu revizního PDF v `pages/28_revize.py`.
- Kandidát mění jen `Pillow` v přímém manifestu a `pillow` v lockfile na
  `12.3.0`. Oficiální poznámky k verzi uvádějí bezpečnostní opravy obrazových
  formátů a PDF: https://pillow.readthedocs.io/en/stable/releasenotes/12.3.0.html
- Audit kandidátního lockfile hlásil pro Pillow nula nálezů a celkem 39 nálezů
  ve čtyřech jiných balíčcích.

## Připravené podklady

- `artifacts/security/pillow_12_3_0_candidate/` obsahuje izolovaný balíček,
  oba kandidátní manifesty, audit a kopii současného balíčku, jeho dist-info
  a tehdy aktivních manifestů. Před nasazením se produkční kopie i manifesty
  shodovaly s touto zálohou.
- Windows/Python 3.14 wheel SHA-256: `12.2.0` =
  `4E6C62E9D237E9B65FAC06857D511E90D8461A32ADCC1B9065EA0C0FA3A28150`;
  `12.3.0` =
  `FDAFC9CCE40277E0F7A0FEABCE0EE50DD2FA1800F3B38015E51296B5E814048D`.
- Izolovaný kandidát i původní verze prošly průchodem: PNG, obrázek vložený
  do PDF přes ReportLab, vykreslení PDF stránky přes pypdfium2 do Pillow PNG
  a předání PNG do interního zpracování Streamlit.
- `scripts/security/deploy_pillow_12_3_0.ps1` ověřuje přesnou identitu
  dashboardu, zdraví API/scheduleru, hashe obou wheelů, shodu aktivních
  manifestů se zálohou a nepřítomnost běžícího jobu. S `-Apply -Confirm
  DEPLOY_PILLOW_12_3_0` provede pouze offline instalaci Pillow a dva piny,
  znovu otestuje integraci, restartuje dashboard a při chybě po zastavení
  obnoví původní verzi a manifesty.

## Pravidla produkčního kroku

Po úspěšném elevated dry-run provést krátké odstavení dashboardu jako
samostatně odsouhlasené nasazení. API, scheduler a Caddy ponechat běžet.
Po startu ověřit přesný produkční lock, `pip check`, PDF náhledový průchod,
dashboard/API health, scheduler heartbeat a audit aktivního lockfile.

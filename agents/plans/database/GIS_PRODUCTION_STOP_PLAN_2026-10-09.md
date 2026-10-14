# Postup zastavení pro řízenou GIS obnovu

> NAHRAZENO 2026-10-09: tento stop/gate postup ani stop_gis_application.ps1
> nepoužívat. Zastavit lze pouze scheduler po výslovném souhlasu;
> HOST, API/dashboard a klientská spojení zůstávají běžet. Platí
> [nový plán](GIS_IN_PLACE_RECOVERY_PLAN_2026-10-09.md).
> Původní obsah je zachován jako historie přípravy.

Datum: 2026-10-09. Stav: read-only průzkum a skripty připravené;
žádný proces, task, připojení nebo DB parametr nebyl změněný.

## Zjištěný stav

- Windows startup task API_dashboard_caddy, cesta `\`, stav Ready,
  povolený, jeden BootTrigger, RunLevel Highest, poslední výsledek 0.
  Nastavené tři opakované pokusy po minutě při selhání tasku, ale nynější
  boot launcher již skončil úspěšně. Task nepozastavovat ani nepřeregistrovat:
  potřebujeme jeho původní boot start pro následný restart stanice.
- Jediný nalezený scheduled-task launcher start_api_dashboard.bat;
  žádná Windows služba s projektovým nebo caddy executable nenalezená.
- API port 8000/PID 10552, dashboard 8001/PID 8676,
  Caddy 80/443/2019/PID 11636 v době průzkumu. PID jsou historický snímek,
  nikoli seznam určený k budoucímu kill. Port 443 má také jiný proces,
  který není Caddy projektu a nesmí se zastavit podle portu samotného.
- Scheduler heartbeat čerstvý, bez rozpracovaného jobu.
- PostgreSQL: 11 dalších client backendů, všechny idle, bez otevřené
  transakce; 0 zapisovacích zámků. Mezi klienty jsou QGIS a pgAdmin.
  Idle není zárukou, že klient později nezačne zapisovat.
- Produkce nemá povolenou logical subscription ani prepared transaction;
  původní database connection limit je -1.
- Běžná tool relace i PyCharm terminal nejsou elevated a nepřečtou
  příkazové řádky/executable paths chráněných Python procesů. DB superuser
  toto Windows omezení neřeší. Stop musí používat správcovskou relaci.

Důkazy: artifacts/mereni/gis_shutdown_windows_2026_10_09.json a
gis_shutdown_postgres_2026_10_09.json.

## 1. Nejprve administrativní dry-run bez odstávky

PowerShell otevřený jako správce, v projektovém adresáři:

```powershell
.\scripts\database\stop_gis_application.ps1
```

Default nemá žádné stop/start operace. Ověří boot task, čerstvý scheduler
heartbeat, žádný aktivní job a odstup alespoň 60 s od next_run všech jobů.
Potom identifikuje jeden scheduler/API/dashboard process tree podle
project interpreter path, známého entry pointu/log wrapperu, předků a
potomků. Ověří, že listener 8000 a 8001 patří právě těmto stromům.

Z bezpečnostního důvodu odmítá nečitelný nebo neznámý potomek, jiný
startup trigger, změněný task stav a nejednoznačné stromy. Aktuální PID
znovu odvodí; nepoužívá seznam z tohoto dokumentu. Caddy a jiné agenty
do stop skupin nezařazuje. Syntaxe helperu ověřená; nepovýšená dry-run
relace správně odmítnutá bez změny procesů. Elevovaný dry-run ještě neprošel.

## 2. Příprava před zahájením odstávky

- Dokončit a zkontrolovat finální dump/restore a cutover helpers. Samotné
  připravení stop skriptu není pokyn zahájit servisní okno dříve.
- Zavřít projekty/připojení QGIS do produkční DB a ostatní ruční DB
  klienty. Ukončit i automatická refresh připojení pgAdminu; ponechat jen
  administrativní spojení skutečně použité pro obnovu.
- Neprovádět administrativní SQL do source z dalších relací během okna.
- Domluvit okamžik, kdy není aktivní job a nejbližší plánovaný job je
  dostatečně vzdálený. Podmínky helper kontroluje znovu těsně před stopem.

## 3. Skutečné zastavení (zatím NESPUŠTĚNO)

V téže ověřené správcovské Windows relaci:

```powershell
.\scripts\database\stop_gis_application.ps1 -Stop
```

Pořadí: scheduler, dashboard, API. Zastaví jen již ověřené Python stromy,
včetně venv launcherů/interpreterů a logging wrapperů. Před každým stopem
ověří PID + CreationDate + CommandLine + ExecutablePath proti čerstvému
snímku. Nezastavuje obecně python.exe, cmd.exe, IDE, lokální/remote
monitorovací agenty, Caddy nebo jinou službu. Caddy zůstane běžet, zatímco
API/dashboard během okna nebudou dostupné.

Stop je OS ukončení procesu; neimplementuje aplikací řízený drain.
Podmínka idle scheduleru chrání před ukončením známého rozpracovaného
jobu. Před provedením také kontrolujeme DB provoz a uzavření ručních klientů;
nebudeme prohlašovat, že pouze z heartbeat lze dokázat absenci všech zápisů.

Na závěr ověří zmizení všech zachycených PID, portů 8000/8001 a scheduleru.
Výsledek pod artifacts/mereni/gis_application_stop_<čas>.json.
Helper nikdy nezahájí restart, a to ani při částečném selhání; stav
stopped=false znamená přerušit přípravu dumpu a nejprve vyřešit stav.

## 4. Ochrana produkční databáze (zatím NESPUŠTĚNO)

Privátní připravené SQL:

`%LOCALAPPDATA%/monitorovaci_platforma/recovery/gis_recovery_final_20261009/freeze_production_connections.sql`

Spustit superuserem až po ověřeném stopu a odpojení ručních klientů.
Kontroluje přesný source název, původní connection limit, superusera,
nepřítomnost jiných aktivních klientů/transakcí, subscriptions a prepared
transactions. Nastaví source CONNECTION LIMIT 0 a commit, pak ukončí
zbývající idle client backendy jen této DB mimo vlastní backend.
Ověřit výsledek remaining_clients=0 a trvalou nepřítomnost jiných klientů
před finálním dumpem. Při selhání jedné části zkontrolovat limit a klienty,
nepředpokládat automatický návrat celé dávky.

Connection limit nepodléhá superuser ani background worker. Proto tento
gate není sám o sobě absolutním zámkem: musí být kombinovaný se stopem
aplikace, kontrolou subscriptions/backendů a vyloučením dalších admin
writerů. Nepoužívat default_transaction_read_only jako jedinou ochranu:
neřeší staré relace a privilegovaný klient jej může překonat.

Protože ordinary role v této chvíli nemůže nově vstoupit do source,
finální read-only dump vyžaduje administrativní přístup. Je to nezbytná
výjimka z běžného USER/PASSWORD připojení; superuser se nestává účtem
aplikace a nemění její vlastníky. Po stop/gate teprve zachytit aktuální
data, sekvence, ownership/ACL a properties do finální zálohy.

Zdroj ke connection-limit výjimce:
https://www.postgresql.org/docs/18/sql-createdatabase.html

## 5. Návrat nebo dokončení

Při zrušení okna PŘED přepnutím DB vrátit původní source connection limit
pomocí připraveného restore_production_connection_limit.sql ve stejném
privátním adresáři, ověřit návrat přístupnosti a poté restartovat stanici.
Původní limit uložený v connection_gate_original.json (-1 při přípravě).
Freeze guard odmítá mezitím změněný limit; při takové změně znovu načíst
aktuální vlastnosti a přegenerovat přípravu, nevracet slepě historické -1.

Při úspěšné obnově nejprve ověřit finální kandidát a přepnout na původní
PGDATABASE, obnovit skutečné finální ownership/ACL/connection policy a
zachovat původní DB jako rollback. Teprve potom restart celé stanice.
Po bootu ověřit startup task, jeden logický scheduler, health, pravidelný
import a dashboardové mapy/filtry. Helper nikdy nespouští runtime ručně.

## Odbavení

- [x] Read-only aktuální Windows/PostgreSQL/startup průzkum.
- [x] Inspection a stop helper připravené, syntaxe/odmítnutí bez elevation ověřené.
- [x] Privátní source freeze/revert SQL připravené bez spuštění.
- [ ] Elevovaný dry-run a potvrzení skutečných procesových stromů.
- [ ] Navazující dump/restore/cutover připravené před odstávkou.
- [ ] Stop aplikace a následný DB gate ověřené.

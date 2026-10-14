# Řízená produkční obnova GIS

> NAHRAZENO 2026-10-09: níže uvedenou výměnu DB, stop API/dashboardu,
> connection gate a odpojování klientů neprovádět. Platí
> [obnova přímo v PGDATABASE](GIS_IN_PLACE_RECOVERY_PLAN_2026-10-09.md).
> Původní obsah je zachován jako historie přípravy.

Datum: 2026-10-09. Uživatel schválil zahájení řízené obnovy;
dashboardové mapy a filtry se budou kontrolovat až po produkční obnově.
Aktuální stav: prázdný finální kandidát i správcovský bootstrap dokončené.
Produkční zapisující procesy běží, servisní okno nezačalo.

Upřesnění uživatele 2026-10-09: výsledkem je obnovená DB pod původním
názvem PGDATABASE, se zachovanými napojeními. Aplikace startuje při startu
Windows; po obnově ji spustit restartem celé stanice, nikoli ručními restart
helpers. Předchozí stop procesů byl již v projektu proveden, ale konkrétní
aktuální identity/oprávnění je nutné před dalším stopem ověřit.

Uživatel přidal PGSUPUSER/PGSUPUSERPSW do privátního .env pro nezbytné
správcovské kroky. Běžné app připojení a změny vlastnících objektů mají dál
používat USER/PASSWORD. Superuser údaje nepřepisovat do app konfigurace,
tracked souborů, výpisů nebo command-line argumentů. READ ONLY test nového
admin připojení 2026-10-09 odmítnut password_authentication_failed; žádná
správcovská DB změna nebyla provedena. Oprava přístupu předchází bootstrapu
a servisnímu oknu. Windows oprávnění jsou nezávislá na DB superuserovi.

Následná oprava .env a READ ONLY zkouška přihlášení uspěly. Dne 2026-10-09
proveden pouze schválený bootstrap final candidate a následné ověření
běžným účtem: PostGIS 3.6.1 v postgis, ogr_fdw 1.1 v mssql, všech pět
USAGE/CREATE/INSERT/type-resolution kontrol úspěšných, 0 aplikačních relací.
Produkce, její připojení/procesy a .env při tomto kroku beze změny.
Důkaz: artifacts/mereni/gis_final_bootstrap_20261009_062039.json.

## Pevné cíle a pravidla

- Produkční zdroj: PGDATABASE. Historický GIS zdroj: PGREPAIRDB.
- Ověřený nácvik: gis_rehearsal_20261008; nesmí nahrazovat čerstvou produkci.
- Nový finální kandidát: gis_recovery_final_20261009.
- Předpokládaný návratový název původní DB: gis_rollback_20261009.
- Kořenový .env zůstane beze změny. Přepnutí zachová původní produkční
  název databáze, nikoli přesměrování aplikace na jméno kandidáta.
- Zachovat všechny mezitím vzniklé zápisy a stav produkčních sekvencí,
  včetně 40 oprav z 2026-10-08. Neobnovovat sekvence ze staré PGREPAIRDB.

## Provedená příprava bez odstávky

Read-only preflight: artifacts/mereni/gis_production_recovery_preflight_2026_10_09.json.
Účet není superuser ani člen owner role produkční databáze; má CREATEDB
a nyní vlastní všech 37 evidence a 32 qgis tabulek. Všechny ostatní
aplikační relace a 28 funkcí jsou také jeho, ale mssql/postgis schémata
mají jiného vlastníka. Je nutné zachovat source ownership a ACL, nikoli
použít zjednodušené rehearsal --no-owner/--no-acl.

Scheduler v době preflightu běžel, bez aktivního jobu. Windows CIM
neumožnil čtení příkazových řádků 12 Python procesů. Tyto PID se nesmí
použít k hromadnému stopu: jejich účel a vazba na projekt nejsou prokázané.
Existující restart helpers jsou pro odstávku nevhodné, automaticky znovu
spouštějí procesy. Zastavení vyžaduje správcovskou Windows relaci a aktuální
identifikaci scheduler/API/dashboard process trees.

`scripts/database/prepare_gis_final_database.py` vytvořil prázdnou DB
z template0 se source encoding/locale a efektivním search_path. Dočasně ji
vlastní kopírující účet, PUBLIC CONNECT/TEMPORARY odebrané. Žádný finální
dump zatím neexistuje. Prázdný public z template0 není místo instalace GIS;
před nasazením zkontrolovat jeho nepřítomnost/práva proti source policy.

Soukromé soubory mimo repozitář pod
`%LOCALAPPDATA%/monitorovaci_platforma/recovery/gis_recovery_final_20261009/`:

- bootstrap_final_extensions.sql
- source_database_properties_preliminary.json
- manifest.json

ACL adresáře bez dědičnosti: aktuální Windows účet, SYSTEM, Administrators.
Preliminary properties slouží přípravě; nejsou zmrazeným finálním stavem.

## Dokončený bootstrap: bez odstávky

Po ověření přístupu lze z nové superuser konfigurace provést připravený
bootstrap_final_extensions.sql do gis_recovery_final_20261009 v jednom
spojení; manuální přihlášení správce již není podmínkou, pokud agent má
funkční nezbytný admin přístup. Hlídá přesný název DB
a nepřítomnost aplikačních relací. V jedné transakci připraví PostGIS 3.6.1
v postgis a ogr_fdw 1.1 v mssql, zachová původní vlastníky těchto schémat
a zdrojového PostGIS. Nezakládá foreign server, nepřenáší data, nepřepíná
produkci a neukončuje žádná spojení.

Bootstrap grants CREATE/USAGE mssql, INSERT spatial_ref_sys a wrapper USAGE
jsou explicitní příprava pro restore/migraci. Před nasazením je porovnat
s finální source ACL a případně odebrat jen přidaná dočasná oprávnění.
Ogr_fdw ownership/ACL je nové obnovené vybavení; připravit zvlášť podle
PGREPAIRDB a schváleného aplikačního účtu, neodvozovat z DB ownera po přepnutí.

## Navazující kroky servisního okna

Konkrétní aktuální průzkum a stop/gate postup:
[postup zastavení](GIS_PRODUCTION_STOP_PLAN_2026-10-09.md).
Prepared helpers zatím žádný proces ani source parametr nezměnily.

Následující kroky zatím nebyly spuštěné. Každý vyžaduje konkrétní helper/
správcovský SQL připravený a ověřený před použitím; nejde o pokyn spustit
stávající rehearsal helper na jiném cíli jednoduchým odstraněním guardu.

1. Bootstrap finální DB již ověřený. Připravit stop aplikace a následný
   start restartem stanice, finální dump/
   restore helper, přesnou kontrolu source ownership/ACL/databázových
   nastavení a samostatný final-target guard GIS migrace.
2. Ve správcovské Windows relaci zastavit prokázané procesy scheduleru,
   API a dashboardu, když není aktivní job. Zabránit automatickému restartu
   po dobu obnovy; nepřerušovat monitoring-agenta nebo jiné Python programy
   jen podle názvu exe. Ostatní ruční či externí writery ověřit přes
   privilegovaný PostgreSQL přehled. Idle session sama neprokazuje zastavení.
3. Ověřit neměnný produkční stav. Zajistit DB ochranu proti zápisům po celou
   dobu pořízení finálního dumpu a přepnutí, nejen jednorázovou kontrolu
   pg_stat_activity. Konkrétní blokování nových writerů a správcovská spojení
   navrhnout před krokem stop. Neodebrat možnost pg_dump připojení před dumpem.
4. Zmrazený finální dump pg_dump 18.2 custom/zstd, se source owners, ACL,
   comments a sekvencemi; chráněný soubor, hash a manifest. Znovu zachytit
   source properties/owners/ACL/search_path a přesné sekvenční hodnoty.
5. Restore do finálního kandidáta v jedné transakci exit-on-error. TOC
   vynechá pouze konkrétní objekty připravené bootstrapem; jejich owner/
   ACL/comments obnovit samostatně správcem. Zachovat data spatial_ref_sys.
   Nevynechávat hromadně ownership/ACL celé aplikace.
6. Porovnat kopii se zmrazeným source: všechny běžné tabulky a klíče,
   neprostorové hodnoty, sekvenční last_value/is_called a nastavení,
   vztahy a oprávnění. Teprve potom zopakovat ověřenou GIS obnovu z
   PGREPAIRDB. Ogr_fdw foreign server/table options zůstávají v private SQL.
7. Ověřit 66 sloupců, 4620 původních EWKB hodnot nebo doložit source změnu,
   9 GiST indexů, 4 triggery, 20 pohledů, 29 mapových zdrojů, FK, sekvence,
   source ownership/ACL a čtení pod skutečným aplikačním účtem.
8. Superuser v třetí administrativní databázi provede připravené přepnutí:
   uzavření nových spojení obou cílů, ukončení přesně cílených spojení,
   původní DB přejmenuje na gis_rollback_20261009 a kandidáta na původní
   produkční název. Owner/ACL/nastavení obnovené podle finálního snapshotu;
   původní rollback DB zachovaná, nedropovat. Při částečném selhání druhého
   rename ponechat služby zastavené a okamžitě vrátit první rename.
9. Před otevřením zápisů provést DB read smoke. Potom obnovit původní
   connection policy a použít existující Windows-start mechanismus restartem
   celé stanice; nespouštět jednotlivé runtime procesy ručně. Po startu
   ověřit heartbeat, health a první import.
   Dashboardové mapy/filtry zkontrolovat nyní dle přání uživatele.

## Návrat

Před obnovením produkčních zápisů lze při neúspěšných kontrolách vrátit
původní DB na původní jméno a obnovit její původní connection policy.
Po obnovení zápisů nelze provést slepé přepnutí na starý rollback snapshot:
nejdříve znovu zastavit writery, uchovat nový stav a vyřešit nové změny.
Původní DB, aktuální dump a PGREPAIRDB zůstávají zachované.

## Odbavení

- [x] Uživatel schválil řízenou obnovu a kontrolu dashboardu po přepnutí.
- [x] Aktuální preflight a prázdný izolovaný finální kandidát.
- [x] Správcovský bootstrap final-target rozšíření a běžný účet ověřené.
- [ ] Konkrétní freeze/stop, dump/restore, ACL a cutover helpers ověřené.
- [ ] Zastavení a průběžná ochrana produkčních zápisů.
- [ ] Finální dump, restore, GIS migrace a úplná kontrola kopie.
- [ ] Řízené přepnutí a obnova provozu.
- [ ] Produkční dashboardové mapy/filtry a první následný import.

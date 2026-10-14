# Přerušená obnova GIS – předání 2026-10-09

Stav ve 12:57:54 Europe/Prague: obnova přerušena na výslovný pokyn uživatele.
Obnoveno a po commitu ověřeno 21 z 66 tabulek v původní PGDATABASE.
Zbývá 45 geom sloupců/tabulek a navazující indexy, triggery a pohledy.
Všechny dosavadní dávky byly samostatně schválené; žádný trigger se nevypínal.
Produkční dashboardové mapy dosud nejsou ověřené.

## Dokončené tabulky ve schématu evidence

1. BUDOVY
2. DVEŘE
3. ELEKTRICKÉ KOTLE
4. HASÍCÍ PŘÍSTROJE
5. HRANICE PBŘ
6. HYDRANTY
7. KAMERY
8. KLIMATIZACE
9. MAR CPU a převodníky
10. MAR SKŘÍNĚ
11. MÍSTNOSTI
12. OPTICKÉ VANY
13. PLYNOVÁ ZAŘÍZENÍ
14. RACKY
15. RADIÁTORY
16. ROZVODOVÉ SKŘÍNĚ
17. RYCHLOBĚŽNÉ ROLETY
18. SEKČNÍ VRATA
19. SPALINOVÉ CESTY
20. SWITCHE
21. TLAKOVÉ NÁDOBY

## Provoz a záloha

Uživatel výslovně požádal o spuštění scheduleru. Samostatný elevovaný helper
`scripts/database/start_gis_scheduler.ps1` ověřil nepřítomnost scheduleru,
spustil pouze `start_api_dashboard.bat scheduler` skrytě a potvrdil nový
heartbeat 12:57:53.350905, jeden strom scheduleru a další quarter job 13:01.
API/dashboard/Caddy zůstaly zachované. HOST ani stanice se nerestartovaly.
Evidence: `artifacts/mereni/gis_scheduler_start_20261009_105754_353.json`.

Záloha před první dávkou byla ověřena ve 12:31:52, 337552666 bajtů, úplné
dekódování archivu a shoda SHA-256; vlastníci, ACL a sekvence zachované.
Soukromý manifest:
`%LOCALAPPDATA%/monitorovaci_platforma/recovery/gis_recovery_final_20261009/production_before_gis_20261009_103118.manifest.json`.
Je to historická záloha před 21 dávkami a obnovením provozních zápisů.

## Pokračování příště

Další tabulka je `evidence.VZT`: 1 geometrie MultiPolygon/3857; čtecí preflight
12:55:43 prošel. Existující trigger není potřeba vypínat. Apply není schválený.
Před pokračováním znovu ověřit aktuální DB strukturu, data a závislosti.
Původní schválený JSON plán neměnit bez kontroly; změny dat po návratu
scheduleru mohou způsobit správné odmítnutí dávky a vyžadují nové posouzení.

Získat nový výslovný souhlas se scheduler-only stopem, ověřit jej elevovaně
a vytvořit novou čerstvou zálohu současné PGDATABASE. Starou stop evidence
nepoužívat: scheduler už běží. Potom schvalovat a obnovovat vždy jednu tabulku,
s vysvětlením automatických DDL/DML zámků a kontrolou před/po commitu.
HOST stále běží; žádné explicitní ochranné locky, odpojování klientů,
connection gate ani výměna databáze. Superuser jen nezbytné zásahy.
Čtyři konkrétní triggery na třech citlivých tabulkách mají dřívější souhlas
k dočasnému vypnutí/obnovení; konkrétní apply dávky zůstávají samostatné.

Po všech geom dávkách ověřit všech 66 tabulek proti zdroji, obnovit navazujících
9 GiST indexů, 4 chybějící triggery a 20 pohledů podle aktuální inventury;
ověřit vlastníky/ACL a dashboardové mapy. Každý produkční zásah schvalovat.
Řídicí plán: [GIS_IN_PLACE_RECOVERY_PLAN_2026-10-09.md](GIS_IN_PLACE_RECOVERY_PLAN_2026-10-09.md).

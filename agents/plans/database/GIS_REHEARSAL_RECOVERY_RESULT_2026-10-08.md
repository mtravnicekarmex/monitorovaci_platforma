# Výsledek nácviku GIS obnovy

Datum: 2026-10-08. Pracovní DB: `gis_rehearsal_20261008`.
Stav: databázová obnova dokončená a ověřená; produkční nasazení neprovedené.

## Provedený postup

Reprodukovatelný helper: `scripts/database/rehearse_gis_recovery.py`.
Používá přímo PGREPAIRDB jako read-only zdroj. Zapisuje pouze do pevně
stanovené pracovní DB, kontroluje skutečné identity a odmítá shodu se
zdrojovými konfiguracemi. `.env`, produkce a PGREPAIRDB zůstaly nezměněné.

1. `preflight`: všech 66 dotčených tabulek má shodné PK, neprostorové
   definice a obsah vůči zdroji. Přítomné chybějící objekty odmítá jako
   konflikt; neprovádí DROP ani CREATE OR REPLACE. Prázdná tabulka
   ELEKTRICKÉ KOTLE bez PK vyžaduje jen vrácení sloupce.
2. `rollback`: skutečně provedl celou migraci a kontrolu uvnitř transakce,
   potom rollback a kontrolu původního katalogu a dat. Úspěšné.
3. `apply`: zopakoval migraci v jedné transakci a po úspěšných kontrolách
   commit. Zámky jen na 66 pracovních tabulkách, lock timeout 5 s,
   statement timeout 60 s. Produkční zapisující procesy nebyly zastavené.
4. `verify`: nová spojení, SELECT-only ověření již potvrzeného výsledku.
5. Samostatná kontrola všech 29 mapových zdrojů: neprázdné geometrie
   ST_CurveToLine → ST_Transform(4326) → ST_AsGeoJSON; všechny zdroje prošly.

Helper před naplněním geometrie dočasně vypnul jednotlivé uživatelské
triggery dotčených tabulek a vrátil přesné enabled stavy. Interní FK
triggery a session_replication_role neměnil. Chybějící triggery přidal až
po naplnění geometrie; žádný přepočet topologie nespouštěl.

Geometrie přenesená v paměti jako PK + EWKB, včetně SRID, křivek a
prázdných geometrií. Bez transformace/opravy původních hodnot, bez
exportu provozních řádků nebo geometrie do souborů. Hash neprostorových
projekcí je praktická kontrola obsahu s obvyklým omezením možnosti kolize;
EWKB a PK byly porovnané přímo, nikoli pouze agregovaným otiskem.

Neprostorové projekce vynechávají geometrii již před to_jsonb: převod
celého řádku s CurvePolygon do JSON a následné odstranění geom není
bezpečný způsob výpočtu tohoto otisku. Tento detail nácvik ověřil.

PostGIS objekty v definicích deparsované přes source search_path
pg_catalog,public a v targetu řešené přes pg_catalog,postgis. Explicitní
public reference v obnovovaných pohledech helper odmítá k revizi;
globální nahrazení public neprovádí. Pořadí 20 pohledů určuje závislostní graf.

## Výsledky

| Oblast | Výsledek |
|---|---|
| evidence | 34 geometrických sloupců, 2 702 hodnot geometrie odlišných od NULL; SRID 3857 |
| qgis | 32 geometrických sloupců, 1 918 hodnot geometrie odlišných od NULL; SRID 5514 |
| Geometrie | všech 4 620 EWKB hodnot a klíčů přesně shodných se zálohou |
| Prázdné geometrie | zachovaná 1 v evidence a 8 v qgis |
| Validita | 0 nevalidních geometrií, shoda se zdrojem |
| Neprostorová data | obsah všech dotčených tabulek zachovaný |
| Indexy | 9 původních GiST indexů obnovených, indexy validní |
| Triggery | 4 původní doplněné, stávající definice a stavy zachované |
| Pohledy | 18 evidence + 1 monitoring + 1 revize; všech 20 čitelných |
| Mapové zdroje | všech 29 existuje a úspěšně se převádí do GeoJSON |
| FK a sekvence | stávající omezení a vlastnictví sekvencí zachované |

Počty hodnot zahrnují původní prázdné geometrie. Obnoveny pouze sloupce
doložené zálohou, nikoli geom ve všech tabulkách evidence. qgis je obnovené
pro úplnost nácviku; jeho pozdější odstranění zůstává samostatnou migrací.

## Důkazy

Pod `artifacts/mereni/`:

- `gis_rehearsal_recovery_preflight_20261008_132551.json`
- `gis_rehearsal_recovery_rollback_20261008_132641.json`
- `gis_rehearsal_recovery_apply_20261008_132710.json`
- `gis_rehearsal_recovery_verify_20261008_132725.json`
- `gis_rehearsal_map_geometry_verify_2026_10_08.json`

JSON obsahuje jen metadata a agregáty, žádné klíče/řádky/geom/credentials.

## Zbývající kroky před produkcí

Vizuální kontrola v QGIS dokončená: uživatel dne 2026-10-09 potvrdil,
že se obnovené objekty vykreslují správně. Jde o uživatelský důkaz
vykreslení geometrie; dashboardové mapy a filtry tím ještě nejsou ověřené.

- Uživatel 2026-10-09 přesunul kontrolu dashboardových map/filtrů až po
  produkční obnově. Není podmínkou zahájení řízené obnovy. QGIS kontrola
  prošla; SQL kontrola GeoJSON neprokazuje vykreslení v dashboardu.
- Připravit přesný plán servisního okna, seznam zapisujících služeb,
  čerstvou kopii finálního stavu, produkční ownership/ACL a návratový bod.
- Helper je záměrně uzamčený na rehearsal target. Finální použití vyžaduje
  samostatně zkontrolovaný cíl, oprávnění a provozní postup.
- Po zastavení produkčních zápisů opravit čerstvou kopii, nikoli nasadit
  starý rehearsal snapshot přes mezitím vzniklá produkční data.

Po obnově jsou bezpečné pouze kontroly `verify`. Opakovaný `apply` nebo
`rollback` na již opraveném targetu preflight odmítne; nový plný nácvik
vyžaduje novou kopii a samostatně posouzený target guard.

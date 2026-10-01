# Plan: Přehled větve vodoměrů po čtvrthodinách

Datum: 2026-09-30

Účel: připravit bezpečný postup pro úpravu dashboard stránky `Přehled větve`
tak, aby větevní příslušnost, podružná spotřeba, fakturační SČVK spotřeba a
predikce byly vyhodnocované v jemném časovém rastru a čerpaly historii větví z
`monitoring.historie_vetvi_scvk`.

## Aktuální pipeline

Stránka:

- `moduly/apps/dashboard/pages/8_prehled_vetve.py`
- volá `load_branch_day_overview()` ze
  `moduly/apps/dashboard/vodomery_shared.py`
- Streamlit helper volá FastAPI endpoint
  `GET /api/v1/vodomery/branch-day-overview`
- endpoint je v `services/api/routes/vodomery.py`
- hlavní výpočet je v
  `services/api/services/vodomery.py::load_branch_day_overview`
- odpověď validují schémata v `services/api/schemas/vodomery.py`

Současný výpočet:

- používá `BRANCH_DASHBOARD_CONFIGS` a Python intervaly z
  `moduly/mereni/vodomery/SCVK/historie_vetve.py`
- aktivní vodoměry pro větev bere přes `membership_resolver`
- denní live graf skládá v hodinovém rastru
- pro každou hodinu vybírá aktivní odběrná místa podle středu hodiny
- podružná měření agreguje podle `date.dt.floor("h")`
- fakturační SČVK měření agreguje hodinově se speciálním posunem pro přesný
  konec hodiny
- predikci načítá z `monitoring.prediction_profile_snapshots`, převádí
  `slot * interval_minutes` na čas a následně ji také agreguje do hodin
- graf a donut používají `hourly_rows`, `device_consumption_rows` a
  `device_hourly_rows`

Už existující základ pro DB historii:

- `monitoring.historie_vetvi_scvk`
- `scripts/postgres_historie_vetvi_scvk.sql`
- `scripts/backfill_historie_vetvi_scvk.py`
- `moduly/mereni/vodomery/branch_history.py`
- `agents/plans/vodomery/VODOMERY_BRANCH_HISTORY_DB_PLAN.md`

Fakturační endpoint `load_branch_billing_period()` už počítá přes segmenty
podle změn větve. Live `load_branch_day_overview()` ale zatím zůstává hodinový
a používá Python resolvery.

## Problém, který chceme odstranit

Při přepojení větve v průběhu dne může současný hodinový výpočet přiřadit celou
hodinu podle středu hodiny. Pokud změna proběhne například v 07:40, část
spotřeby a predikce před změnou i po změně může být v grafu přiřazená ke špatné
větvi.

To je problém hlavně pro live porovnání:

- podružné vodoměry mají typicky 15min interval
- fakturační SČVK vodoměry mají typicky 20min interval
- predikce je dostupná po profilech s vlastním `interval_minutes`
- větevní příslušnost se může změnit uvnitř dne
- navazná predikce se musí přenést jen pro časové sloty, kdy dané odběrné místo
  patří do dané větve

Denní přepočet celé větve už proto nestačí. Základní jednotkou live přehledu
má být čtvrthodina, ne den a ne hodina.

## Doporučený cílový model

Rozhodnutí z 2026-09-30: výpočetní mezivrstva bude používat 5min rastr,
protože 15min podružné a 20min fakturační odečty jsou jeho násobky. Grafický
výstup dashboardu se bude agregovat do 15min intervalů.

Branch přepojení z `monitoring.historie_vetvi_scvk` se nesmí zaokrouhlovat na
5 minut. Pokud hranice přepojení neleží na 5min mřížce, přidá se do výpočtu
jako přesná dodatečná atomická hranice. Tím se například 5min úsek dočasně
rozdělí na dvě části, ale finální graf se dál sesype do 15min bodů.

Zavést pro `branch-day-overview` interní atomický rastr:

- základní 5min hranice dne
- přesné hranice branch přepojení uvnitř dne
- případné přesné hranice měřicích/predikčních intervalů, pokud by se někdy
  v datech objevily mimo 5min rastr

Výsledné atomické segmenty pak agregovat do 15min prezentačních slotů:

- `slot_start`
- `slot_end`
- `branch_key`
- aktivní `identifikace` podle DB historie větví pro daný slot
- podružná skutečná spotřeba v daném slotu
- fakturační SČVK spotřeba rozložená nebo přiřazená do stejného slotu
- srovnávací vodoměr, pokud je pro větev definovaný
- predikovaná spotřeba jen pro odběrná místa aktivní v daném slotu
- kumulace nad sloty v pořadí dne

Veřejné API může v první implementaci zachovat názvy `hourly_rows` kvůli
kompatibilitě, ale prakticky bude obsahovat 15min řádky. Lepší cílové řešení je
schéma postupně přejmenovat na intervalové názvy, například
`interval_rows` a `device_interval_rows`, a přechod udělat vědomě v API
dokumentaci a testech.

## DB historie větví

První změna ve výpočtu má být přesun čtení příslušnosti z Python resolverů na
`monitoring.historie_vetvi_scvk`.

Navržené čtení:

- načíst pro den všechny řádky, které překrývají `[day_start, day_end)`
- interval platí, když
  `valid_from < slot_end` a
  `(valid_to_exclusive IS NULL OR valid_to_exclusive > slot_start)`
- pro každý 15min slot určit aktivní měřidla podle překryvu
- řadit podle `position`, potom `identifikace`
- pro přechodové ověření ponechat Python historii jen jako testovací/paritní
  oracle, ne jako live zdroj

Kontrola DB hranic z 2026-09-30 ukázala, že většina branch hranic je na 5min
mřížce, ale existují tři unikátní historické výjimky:

- `2025-12-08 09:52:00` pro `SCVK_HE` a `SCVK_DP`
- `2026-09-24 11:59:59` pro `SCVK_GR`
- `2026-09-24 12:00:59` pro `SCVK_DP`

Proto se branch hranice budou ve výpočtu používat přesně, ne zaokrouhleně.
Pokud bude změna uvnitř 5min nebo 15min slotu, spotřeba i predikce se rozdělí
podle časového překryvu.

## Granularita podružných měření

Podružná měření z `monitoring."Mereni_vodomery_vse"` mají `interval_minutes`,
`delta`, `objem`, `platne` a `reset_detected`.

Doporučený postup:

- dál používat `_prepare_branch_measurements()` pro bezpečný výpočet
  `spotreba`
- pro 15min podružná měření použít interval
  `[date - interval_minutes, date)` nebo ekvivalent podle existující
  timestampové semantiky
- spotřebu přiřadit do 15min slotu podle konce intervalu, pokud interval přesně
  sedí na slot
- při atypickém intervalu spotřebu rozdělit proporcionálně podle překryvu se
  sloty jen tehdy, pokud testy potvrdí, že timestamps skutečně reprezentují
  intervalové konce
- neplatné a resetové řádky dál nulovat

Pro live graf bude jednodušší a přesnější rozdělit podružnou spotřebu nejdřív
do atomických segmentů odvozených z 5min rastru a branch hranic, pak ji
agregovat do 15min slotů podle `slot_start`.

## Granularita fakturačního SČVK měření

Fakturační vodoměry mohou mít 20min interval, takže je nejde čistě nasypat do
15min slotů bez pravidla převzorkování.

Možnosti:

1. Proporcionální rozdělení 20min intervalu do 15min slotů podle časového
   překryvu. Například odečet 07:20-07:40 rozdělí spotřebu mezi 07:15-07:30 a
   07:30-07:45.
2. Přiřazení celého 20min odečtu do slotu podle konce intervalu.
3. Zobrazení fakturační řady v jejím přirozeném 20min rastru vedle 15min
   podružné řady.

Doporučení pro porovnání podružné vs. fakturační live je možnost 1. SCVK 20min
interval se nejdřív rozdělí do atomických segmentů podle překryvu a poté se
agreguje do 15min grafu. Zachová to společnou časovou osu a nejméně zkreslí
kumulace při změně větve. V API je dobré zároveň uvádět metadata, že fakturační
hodnota byla převzorkovaná z 20min odečtů.

## Predikce

Predikce musí cestovat s odběrným místem, ne s celým dnem větve.

Doporučený postup:

- načíst predikční profily pro všechna měřidla, která jsou v daném dni aktivní
  alespoň v jednom slotu
- pro každý predikční záznam vytvořit časový interval podle
  `slot * interval_minutes`
- hodnotu predikce přičíst k větvi jen v těch 15min slotech, ve kterých dané
  měřidlo patří do větve
- pokud se měřidlo přepojí v průběhu dne, jeho predikce před změnou zůstane v
  původní větvi a po změně v nové větvi
- `unavailable_prediction_identifiers` hodnotit pro aktivní měřidla v
  konkrétní větvi/slotu, ne pro celý den bez ohledu na časovou příslušnost

## Dopad na UI

Streamlit stránka bude potřebovat jen menší úpravy, pokud API dál vrátí řádky s
časem a stejnými metrickými poli.

Doporučené UI úpravy:

- popisky změnit z hodinové spotřeby na čtvrthodinovou nebo intervalovou
  spotřebu
- legenda ponechat, ale u fakturační řady doplnit, že je převzorkovaná na
  15min rastr
- stacked area graf kreslit z `device_interval_rows`
- donut nechat jako součet za den nad intervalovými hodnotami
- `last_actual_timestamp`, `last_billing_timestamp` a
  `last_comparison_timestamp` zarovnávat na skutečný timestamp, ne na hodinu

## Navržené implementační kroky

1. Přidat DB čtecí vrstvu pro historii větví.
   - Funkce načte segmenty z `monitoring.historie_vetvi_scvk`.
   - Testy porovnají výsledek s legacy `historie_vetve.py` pro hranice,
     midpoints a aktuální přepojení 2026-09-30 07:40.

2. Přepsat interní segmentaci `load_branch_day_overview()`.
   - Vstupem bude DB historie.
   - Výstupem bude 15min slotový model.
   - Staré hodinové helpery ponechat jen tam, kde je ještě používá jiná část.

3. Přidat převzorkování měření do společného slotového rastru.
   - Podružné 15min intervaly budou přirozený základ.
   - Fakturační 20min intervaly budou rozpočítané podle překryvu.
   - Testy musí pokrýt hranice hodin, přesný konec hodiny, reset, neplatný
     řádek a změnu větve uprostřed dne.

4. Přepočítat predikce po slotech a příslušnosti.
   - Predikce pro měřidlo se přičte jen do větve platné pro daný slot.
   - Testy pokryjí přepojení měřidla z jedné větve do druhé v průběhu dne.

5. Upravit API schémata a Streamlit stránku.
   - Buď zachovat kompatibilní pole a změnit jen jejich granularitu, nebo
     vědomě přidat `interval_rows`.
   - Doplnit metadata o výpočetním 5min rastru, 15min prezentačním rastru a
     převzorkování fakturační řady.
   - Aktualizovat `agents/API.MD`, `services/api/README.md` a autorizační
     regresní test jen pokud se změní endpoint nebo schéma.

6. Ověřit reporty a alerty.
   - `load_branch_limit_projection_alerts()` používá stejný
     `load_branch_day_overview()`, takže změna ovlivní i predikční limitní
     alerty.
   - Denní/tydenní/měsíční reporty větví je potřeba zkontrolovat jako další
     samostatný krok, pokud sdílí stejnou branch logiku.

## Testovací scénáře

Minimální sada:

- DB historie vrací stejnou příslušnost jako `historie_vetve.py` pro známé
  historické intervaly.
- Přepojení 2026-09-30 07:40 změní členství až od příslušných atomických
  segmentů a správně se projeví ve výsledném 15min slotu.
- Historické off-grid branch hranice `2025-12-08 09:52:00`,
  `2026-09-24 11:59:59` a `2026-09-24 12:00:59` se neztratí zaokrouhlením.
- Měřidlo aktivní jen část dne má skutečnost i predikci započtenou jen v této
  části dne.
- 15min podružný interval se objeví ve správném slotu.
- 20min fakturační interval se proporcionálně rozdělí do překrytých 15min
  slotů.
- Kumulace skutečnosti, fakturační řady, srovnávacího vodoměru a predikce
  zůstává monotónní kromě resetů, které už `_prepare_branch_measurements()`
  nulují.
- Neadmin uživatel dál neuvidí větev, pokud nemá oprávnění na požadovaná
  zařízení.
- Existing endpoint `GET /api/v1/vodomery/branch-day-overview` zůstane
  autorizovaný přes `get_current_vodomery_user`.

## Rizika

- Nejasná časová semantika `date` u některých zdrojů může změnit přiřazení
  delta hodnoty ke slotu. Před proporcionálním rozdělováním je potřeba držet
  testy u `time_utc`, `interval_minutes` a `timestamp_position`.
- Fakturační 20min řada po převzorkování nebude surová odečtová řada. UI a API
  by měly tuto skutečnost označit.
- Pokud bude DB historie neaktuální vůči `historie_vetve.py`, přepnutí na DB
  změní čísla. Proto musí první krok obsahovat paritní kontrolu.
- Změna `load_branch_day_overview()` ovlivní i predikční alerty nad denním
  limitem.

## Doporučené pořadí rozhodnutí před kódem

1. Potvrzeno 2026-09-30: výpočetní mezivrstva bude 5min plus přesné branch
   hranice, grafický výstup 15min.
2. Potvrdit proporcionální rozdělení fakturačních 20min odečtů přes atomické
   segmenty do 15min slotů.
3. Rozhodnout, zda API pole přejmenujeme na intervalová hned, nebo zachováme
   kompatibilní názvy pro první krok.
4. Potvrdit, že `monitoring.historie_vetvi_scvk` je pro `Přehled větve`
   primární zdroj a `historie_vetve.py` zůstane jen pro paritní testy během
   přechodu.

## Implementační stav 2026-09-30

- Hotovo: `branch-day-overview` načítá příslušnost větví z `monitoring.historie_vetvi_scvk`.
- Hotovo: servis používá 5min výpočetní atomy doplněné o přesné hranice z historie větví bez zaokrouhlení.
- Hotovo: výstup grafu se agreguje do 15min slotů pod stávajícími kompatibilními poli `hourly_rows` a `device_hourly_rows`.
- Hotovo: podružné 15min a fakturační 20min intervaly se poměrově rozpočítávají podle překryvu s atomickými segmenty.
- Hotovo: predikce se rozpočítává stejným intervalovým mechanismem a započítává se jen v segmentech, kde je měřidlo členem dané větve.
- Ověřeno: regresní testy pokrývají off-grid hranici větve, rozpad 15min a 20min intervalů a přepojení větve uvnitř jednoho 15min grafového slotu.
- Hotovo: dashboardová stránka `Přehled větve` používá 15min zarovnání posledního živého bodu, posouvá fakturační interval na konec 15min slotu a popisky grafů už označují 15min spotřebu místo hodinové.
- Opraveno: oranžová fakturační křivka se po přechodu na 15min payload už v dashboardu neposouvá o dalších 15 minut; používá stejný slotový čas jako ostatní křivky.
- Opraveno: historické dny už neořezávají oranžovou fakturační křivku podle posledního odečtu dne; ořez neuzavřeného fakturačního slotu zůstává jen pro dnešní živý den. Smoke pro 2026-09-29 potvrdil 96 viditelných fakturačních bodů do 23:45 u všech čtyř větví.
- Opraveno: grafy stránky `Přehled větve` mají pevnou denní osu X od 00:00 do následující půlnoci i pro aktuální den; naměřené řady zůstávají vykreslené jen po hranici posledního měření.
- Změněno: `SCVK_save_to_database_all` byl přesunut ze samostatného plánovaného `hourly_job` na začátek `quarter_hour_job`; následný `vodomery_db_import` tak ve stejné čtvrthodinové pipeline konsoliduje čerstvě stažená SČVK data do `monitoring."Mereni_vodomery_vse"`.

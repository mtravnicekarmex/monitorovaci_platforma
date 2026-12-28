# Denní přesnost predikce vodoměrů: migrace

Stav 2026-11-11: zdrojová změna a SQL migrace jsou připravené a schéma živé
PostgreSQL databáze bylo migrováno. Návrh schválil uživatel. Viz DEC-239.

## Význam hodnot

Pro každou `(report_date, branch_key)` se použije predikovaný a skutečný
součet areálových vodoměrů z denního reportu. Report sestavuje příslušnost
vodoměrů k větvi pro konkrétní den, včetně historických přepojení. SČVK
spotřeba zůstává samostatným podkladem pro vyhodnocení limitu.

Nové volitelné sloupce `numeric(12,3)`:

- `predicted_areal_consumption`: predikovaný součet v m³;
- `actual_areal_consumption`: skutečný součet v m³;
- `prediction_absolute_error_percent`: `100 * abs(actual - predicted) / actual`.

Procentní chyba je `NULL`, pokud predikce nebo skutečná hodnota chybí nebo
je skutečná hodnota nula. Všechny dosavadní řádky zůstanou po migraci `NULL`;
historický backfill nesmí domýšlet predikce ze současného modelu ani mazat
hodnoty již zaznamenané denním reportem.

## Pořadí nasazení

1. Ověřit aktuální schéma, počet řádků, primární klíč a existující omezení.
   Potvrdit, že žádný ze tří sloupců ani nové omezení dosud neexistuje.
2. Pořídit čerstvou úplnou zálohu `PGDATABASE` s výsledkem `dual_verified`
   a dvěma ověřenými kopiemi podle stávajícího provozního postupu. Bez tohoto
   výsledku nepokračovat.
3. V transakci zkusit stejný `ALTER TABLE` jako v
   `scripts/database/add_vodomery_daily_prediction_columns.sql`, ale místo
   commitu provést rollback. Ověřit, že schéma i počet řádků zůstaly původní.
4. Aplikovat stejné SQL v krátké servisní chvíli. `ALTER TABLE` vyžaduje
   zámek tabulky; při nečekaném blokování nebo neshodě preflightu skončit
   bez změny.
5. Novým read-only připojením ověřit typy, nullable režim, omezení, původní
   počet řádků a `NULL` ve všech nových sloupcích stávajících řádků.
6. Teprve pak spustit aktualizovaný kód denního reportu. Jednodenním řízeným
   zápisem ověřit předání hodnot reportu, výpočet procenta, nulovou/chybějící
   predikci a soulad větve a data. Nespouštět report jen kvůli ověření, pokud
   by tím odešel neplánovaný e-mail; použít samostatnou kontrolovanou cestu.

## Zdroj a ověření

Změny jsou v ORM modelu, čistém výpočtu, úložišti a volání denního reportu.
Čtecí preflight našel 1 252 původních řádků. Čerstvá úplná záloha měla
`dual_verified`, dvě ověřené kopie a velikost 396 260 210 bajtů; použitý
existující účel `before_evidence_type_change` je pouze štítek zálohovacího
skriptu. Transakční zkouška s rollbackem prošla. Jištěný apply přidal tři
sloupce a omezení; následné nezávislé čtení potvrdilo typy, nullable režim,
omezení, všech 1 252 řádků a samé `NULL` v nových sloupcích. Obecný čtecí
preflight schématu vrátil `already_present`. Cílené lokální testy: 10 prošlo.
Jednodenní řízený zápis predikce zatím neproběhl; běžný denní report by navíc
odeslal e-mail, proto nesloužil jako migrační test.

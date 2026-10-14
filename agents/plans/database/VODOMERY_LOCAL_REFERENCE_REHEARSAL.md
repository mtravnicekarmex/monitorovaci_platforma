# Lokální helpery a izolované ověření reference vodoměrů

Datum: 2026-10-12. Krok 3 VODOMERY-REFERENCE-001.
Kontrakt: [verze 1](VODOMERY_LOCAL_REFERENCE_CONTRACT.md).

Stav: krok 3 lokálních helperů a izolovaných důkazů dokončen 2026-10-12.
Produkční integrace, skutečné granty a apply gates zůstávají kroky 4/5.

## Připravená část

- `moduly/mereni/vodomery/reference_plan.py`: čistá validace klíčů, hashování
  s délkovým rámováním, plán přijetí snapshotu, kontrola revize v paměti,
  ochrana historických klíčů a guard neznámých kandidátů měření.
- `moduly/mereni/vodomery/reference_store.py`: transakční PostgreSQL adaptér
  nad dodaným connection, bez vlastního engine/.env/DDL/delivery. Jeden SQL
  snapshot pro reference a metadata, kontrola revize podmíněným UPDATE,
  savepoint pro atomické klíče+metadata, zachování first_seen_at a samostatný
  zápis bezpečného stavu neúspěšného pokusu. Neprovádí outer commit.
- `scripts/database/vodomery_reference_dry_run.py`: pouze vstupní JSON,
  agregovaný výstup do nového souboru pod artifacts a volitelné SQL kandidáty.
  Nenačítá .env, neotevírá DB, nepoužívá aplikační ensure/import a neposílá
  oznámení. Odmítá existující výstup, cestu mimo artifacts a .env vstupy.
- SQL kandidáty: vytvoření reference/stavu, pět nových FK vedle starých,
  validace, odstranění původních FK, čtecí kontrola a návrat po přepnutí.
  Všechny mají uzavřený RAISE EXCEPTION uvnitř transakce: i klient pokračující
  po chybě zůstává v přerušené transakci. Nejsou hotovým apply runnerem.
- `scripts/database/rehearse_vodomery_reference.py`: uživatelem schválený
  a úspěšně provedený DB rehearsal 2026-10-12. Pevný cíl gis_rehearsal_20261008,
  nový syntetický schema vodomery_reference_test_20261012; odmítá shodu
  s PGDATABASE/PGREPAIRDB a existenci schema. Všechny DDL/DML ve vlastní
  transakci končí ROLLBACK, následně ověří nepřítomnost testovacího schema.
  --confirm REHEARSE_VODOMERY_REFERENCE je nutný před čtením .env/spojením.
  Nemění existující objekty kopie a nenačítá produkční provozní data.

## Lokální důkazy

Finální unit testy: 41 passed,
artifacts/mereni/vodomery_reference_store_final_unit_tests_20261012.xml.
Předchozí 34-testový důkaz zůstává historickým výsledkem čistého planneru.
CLI smoke: syntetický soupis nejprve review_required bez baseline hashe,
potom accepted s přesným hashem; oba výstupy database_changed=false.
Agregované důkazy: vodomery_reference_synthetic_review_20261012.json a
vodomery_reference_synthetic_accepted_20261012.json pod artifacts/mereni.
Finální smoke: artifacts/mereni/vodomery_reference_synthetic_verified_20261012.json.
Šest aktuálních SQL souborů: artifacts/mereni/vodomery_reference_sql_verified_20261012/.
Předchozí candidates adresář zůstává dřívějším lokálním návrhem.

Souborový dry-run nezapisuje synchronizační stav ani měření. DB adaptér je
samostatný a vyžaduje caller-owned transaction; není napojený do aplikace.
Test simulate_commit je pouze paměťová simulace; skutečný souběh je doložen
odděleným PostgreSQL důkazem níže.

## Vstup a výstup dry-run

Vstup uložit v chráněném umístění mimo tracked adresáře, pokud obsahuje
skutečné klíče. Pro syntetické zkoušky lze použít artifacts/mereni.
Vyžaduje source_name = mssql.Zarizeni_vodomery, read_complete boolean,
accepted_at s explicitním offsetem a keys jako seznam přesných textů.
Volitelný state obsahuje revision, last_success_at a references s poli
identifikace, first_seen_at, last_seen_at, source_present. Empty state je
jen před první migrací, nikoli po ztrátě historického registru.

První přijetí vyžaduje `--initial-baseline-sha256` odpovídající přesnému
snapshotu. Bez něj dry-run vrátí review_required a hash k revizi. Tento
argument je vazba na zkontrolovaná data, není povolení k DB zápisu.
Pro zmizení klíčů je removal_approval objekt revision/snapshot_hash/removed_hash;
dry-run vrátí potřebné hashe, ale schválení sám nevytváří ani neprovádí.
Metadata read_complete jsou tvrzení dodavatele vstupu; tento souborový
helper neprokazuje obchodní úplnost skutečného MSSQL exportu.

Příkaz v nastaveném projektovém Python interpreteru:

```text
scripts/database/vodomery_reference_dry_run.py --input <protected-snapshot.json> --output artifacts/mereni/<new-preview.json> --sql-dir artifacts/mereni/<new-sql-directory>
```

Výstup: stav/kód, hash, revize a počty; žádné klíče/raw řádky. Exit 0 je
přijatý simulovaný návrh, exit 2 je review/odmítnutí/chyba, nikdy potvrzení
zápisu. Při opakování použít nové výstupní cesty. Žádný --apply přepínač.

## Co SQL zatím nezajišťuje

Vytvoření neobsahuje naplnění ani role/granty; před prvními FK je nutná
ověřená reference. Skutečná migrace musí nejdřív ověřit původní definice,
vlastnictví, ACL, zálohu, source snapshot a runtime režim. Timeouty 2s/20s
jsou pracovní kandidát a musí být projednané pro konkrétní apply.

Každý SQL soubor je samostatná transakce. Dnešní kandidát přidává/validuje
pět FK v jedné fázi; při potřebě kratších produkčních zámků jej rozdělit
na předem schválené per-table kroky. ADD/VALIDATE/DROP i INSERT/UPDATE mají
automatické zámky; tyto soubory nejsou důkaz lock-free provedení.

Rollback po odstranění starých FK nejdřív přidá a validuje všech pět
původních vazeb do qgis, teprve potom odstraní nové FK ve stejné transakci.
Pokud nové historické/měřené klíče nejsou v qgis, validace selže a návrat
se neprovede. To se musí ověřit před pokusem o rollback. Registry/stav se
nemažou. Pokud staré FK stále existují, tento konkrétní rollback soubor
nepoužívat; přezkoumat návrat podle skutečně dokončené fáze.
Původní CASCADE referenční akce jsou v rollbacku pouze pro obnovu původních
definic, nejde o DROP ... CASCADE ani o nové pravidlo cílové reference.

## Provedené PostgreSQL ověření a zbývající rozsah

Uživatel 2026-10-12 schválil test v gis_rehearsal_20261008, pouze nové
syntetické schema vodomery_reference_test_20261012 s rollbackem celé
transakce. Runner byl proveden a všech 13 kontrol prošlo. Bez zastavení
scheduleru/HOST, zásahu do existujících tabulek kopie nebo produkčního zápisu.

Důkaz: artifacts/mereni/vodomery_reference_pg_rehearsal_20261012.json.
Ověřeno: pět validovaných RESTRICT/RESTRICT FK, neznámý klíč v každé z pěti
tabulek, RESTRICT DELETE/UPDATE, povinný last_seen pro přítomný klíč,
SQL odmítnutí ASCII i Unicode whitespace, historické doplnění při
source_present=false, NULL obecného pravidla a návrat pěti původních FK
před odstraněním nových. Po rollbacku samostatná read-only kontrola
potvrdila nepřítomnost testovacího schema.

Navazující rozšíření runneru provedeno 2026-10-12 ve stejném schématu kopie
a opět rollback celé transakce. Všech 21 kontrol prošlo; důkaz
artifacts/mereni/vodomery_reference_store_pg_rehearsal_20261012.json.
K původním 13 přibylo: počáteční snapshot+metadata, opakování se zachováním
first_seen, odmítnutý úbytek bez změny posledního úspěchu, schválená absence
bez DELETE, návrat stejného klíče, odmítnutí zastaralé revize v DB, výpadek
bez změny reference a atomický rollback klíčů/metadat při postwrite chybě.

Skutečný souběh dvou klientů vyžadoval commitnutý testovací stav. Uživatel
2026-10-12 schválil oddělené odstranění testovací části kopie. Provedeno pouze
v novém schématu vodomery_reference_concurrency_20261012 v témže izolovaném
DB cíli: první klient držel běžný zápisový zámek stavového řádku a druhý
došel ke konkurenčnímu UPDATE. Po commitu prvního byl druhý odmítnut jako
revision_conflict. Ověřen obsah/revize vítěze, bez vložení klíče druhého.
Obě nově vytvořené tabulky a schéma explicitně odstraněny bez CASCADE;
následná read-only kontrola potvrdila úklid. Existující schéma se odmítá
před vytvořením a nikdy není považované za vlastněné tímto testem.
Důkaz: artifacts/mereni/vodomery_reference_concurrency_pg_rehearsal_20261012.json.
Režim --concurrency má samostatnou potvrzovací hodnotu
REHEARSE_VODOMERY_REFERENCE_CONCURRENCY před .env/spojením.

Pokryté scénáře helperů a izolovaného ověření:

1. Naplnění, opakovanou synchronizaci, schválenou absenci a návrat klíče.
2. Všech pět FK při INSERT/DELETE/UPDATE, NULL obecného pravidla, validaci
   dříve nevalidovaných vazeb a nedestruktivní návrat po přepnutí.
3. SQL whitespace CHECK proti Python validátoru, typ/kolaci/časová omezení.
4. Dva skutečné klienty a konflikt revize bez přepsání novějšího stavu.
5. Neznámé měření bez posunu source_recid, celé transakce a žádnou delivery.

Krok 3 je dokončen pro lokální helpery a izolované syntetické důkazy.
Skutečné pořadí kontrol před filtry a source_recid zápisy, kompletní mapa
writerů/ORM, source adapter a oprávnění se ověří při integraci v kroku 4.
Helper není nasazen; SQL kandidáty stále nejsou production apply runner.

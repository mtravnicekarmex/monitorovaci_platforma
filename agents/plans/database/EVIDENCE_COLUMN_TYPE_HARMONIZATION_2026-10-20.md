# Sjednocování typů sloupců schématu evidence

Stav k 2026-10-20: všech 11 běžných tabulek `evidence` s `výrobní_číslo` používá neomezený `varchar`; ostatní společné názvy sloupců čekají na posouzení významu a cílového typu.

## Inventura

Čtecí katalogový přehled běžných tabulek `evidence` našel 18 názvů sloupců, které se opakují v různých tabulkách a mají více deklarovaných typů. Samotný rozdíl není automaticky chyba: například různé podtypy `geom` odpovídají různým geometriím; různé `fid` mohou být historicky odlišné klíče. Před každou změnou je nutné určit význam pole, rozsah hodnot, FK, indexy, view, modely a zápisové cesty.

`výrobní_číslo` je v 11 běžných tabulkách: `ELEKTRICKÉ KOTLE`, `HASÍCÍ PŘÍSTROJE`, `KLIMATIZACE`, `PLYNOVÁ ZAŘÍZENÍ`, `POŽÁRNÍ ROLETY`, `RYCHLOBĚŽNÉ ROLETY`, `SEKČNÍ VRATA`, `TLAKOVÉ NÁDOBY`, `VZT`, `VÝTAHY` a `ZDVIHACÍ PLOŠINY`. Všechny nyní používají neomezený `varchar`. Výrobní číslo je identifikátor, nikoli veličina pro početní operace; může obsahovat písmena a oddělovače. U ostatních 17 opakovaných názvů katalog zaznamenal rozdíly například v délce `varchar`, použití `text` nebo šířce integeru; cílové typy zatím nebyly schváleny.

## První krok: rychloběžné rolety

Před změnou měl `evidence."RYCHLOBĚŽNÉ ROLETY"."výrobní_číslo"` typ `bigint`; v pěti řádcích byly dvě nenulové hodnoty, nejdelší sedm znaků. Přímo na sloupec záviselo `evidence."v_RYCHLOBĚŽNÉ ROLETY"`, na něm pak `revize.v_mapa_terminy_zarizeni`. Jiný katalogový dependent, trigger, externí grant, sloupcový grant, komentář či reloption na těchto view nalezen nebyl. Obě view vlastnil použitý databázový účet.

`scripts/database/migrate_evidence_serial_to_varchar.py` má čtecí preflight, transakční zkoušku s rollbackem a potvrzený apply pro výslovně vybranou tabulku. Ověřuje identitu databáze, původní typ, přesný řetězec view, vlastníka a metadata. V transakci obě view odstraní pomocí `RESTRICT`, převede sloupec přes `::varchar`, znovu vytvoří view z katalogových definic a ověří projekci i profil dat. Žádné `CASCADE` se nepoužívá. Zkouška s rollbackem prošla; před apply vznikla čerstvá dual-verified záloha `before_evidence_type_change_20261020_122801_521486.dump` (357 326 012 bajtů) s nezávisle ověřenými dvěma kopiemi a SHA-256.

Apply proběhl v jediné transakci. Tabulka i první view nyní hlásí `character varying`; obě mají pět řádků, mapové view vrací pět odpovídajících položek. Pět původních řádků a dvě nenulová čísla byly zachovány. Čtecí ORM dotaz potvrdil textový výsledek. SQLAlchemy modely obou typů rolet nyní odpovídají skutečnému `varchar` (požární rolety jej měly již před touto změnou). `agents/inventories/database.md` byl znovu vytvořen z obou aktuálních katalogů.

## Druhý krok: sekční vrata, VZT a výtahy

U všech tří byl před změnou `výrobní_číslo` typu `bigint`; tabulky měly postupně 4, 1 a 2 řádky, z nich 2, 1 a 2 nenulová výrobní čísla. Každý sloupec měl přesně dvě navazující view: vlastní `evidence.v_*` a společné `revize.v_mapa_terminy_zarizeni`. Jiné přímé závislosti sloupce katalog neukázal. Čtecí preflight i samostatná transakční zkouška s rollbackem prošly u všech tří.

Před ostrými změnami byla vytvořena nová záloha `before_evidence_type_change_20261020_124044_167065.dump` (357 340 573 bajtů). Nezávislá kontrola potvrdila stejné manifesty, velikost a SHA-256 v obou cílech. Následně byly tři tabulky zpracovány postupně, každá ve vlastní transakci s `RESTRICT` a opětovným vytvořením obou view. Každá transakce ověřila nezměněný profil řádků a projekce view; nezávislé čtení po potvrzení ověřilo `varchar` v tabulce i jejím view, ORM model a odpovídající řádky ve společném mapovém view. SQLAlchemy modely `EvidenceSekcniVrata`, `EvidenceVzt` a `EvidenceVytahy` nyní používají neomezený `String`. Katalogová mapa PostgreSQL a MSSQL byla obnovena z živých katalogů.

## Třetí krok: zrušení délkových limitů výrobních čísel

U `ELEKTRICKÉ KOTLE`, `HASÍCÍ PŘÍSTROJE`, `PLYNOVÁ ZAŘÍZENÍ`, `TLAKOVÉ NÁDOBY` a `ZDVIHACÍ PLOŠINY` byly původní limity postupně 30, 10, 30, 50 a 50 znaků. Jejich počty řádků před změnou byly 0, 53, 9, 5 a 1; počty vyplněných výrobních čísel 0, 52, 6, 5 a 1. Elektrické kotle neměly závislé view pro tento sloupec; ostatní čtyři tabulky měly vlastní `evidence.v_*` a společné `revize.v_mapa_terminy_zarizeni`.

Každá tabulka prošla čtecím preflightem a vlastní transakční zkouškou s rollbackem. Před ostrými změnami vznikla nová PGDATABASE záloha o 357 385 035 bajtech se stavem `dual_verified` ve dvou cílech. Pět ostrých změn proběhlo samostatně, bez `CASCADE`; transakce ověřily zachování profilu dat a projekce všech závislých view. Pět ORM modelů bylo změněno na neomezený `String`. Nezávislé čtení po změně potvrdilo všech 11 běžných tabulek `evidence` s `výrobní_číslo` jako neomezený `character varying`, pět cílových ORM mapování a funkční čtení čtyř vlastních i společného revizního view. Databázový inventář PostgreSQL a MSSQL byl obnoven z katalogů.

## Další postup

Sjednocení `výrobní_číslo` je hotové. Ostatní opakované názvy je třeba třídit podle významu; původní počet 18 různých názvů s typovými rozdíly není počet potvrzených chyb.

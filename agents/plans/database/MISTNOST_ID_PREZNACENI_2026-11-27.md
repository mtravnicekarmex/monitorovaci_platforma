# Změna označení místností v PostgreSQL

27. 11. 2026 • Formát `budova_místnost` je nasazený v PostgreSQL.

## Výsledek nasazení

- Číselník má 123 položek. Místnost `1.01` v budově `S1` má kód `S1_1.01`. Obě evidovaná venkovní umístění mají zdrojové označení `venku` a kódy `F_venku` a `S1_venku`.
- Z 29 tabulek ukládá 18 generovaný kód (číselník a 17 vrstev s ověřenou fyzickou místností). Dalších 11 vrstev přebírá kód až po spárování s číselníkem. K původním třem přibyly vrstvy uvedené níže ve skupině osmi tabulek bez původního fyzického FK. Zařízení se může zakreslit před místností. Uzly topení přebírají označení přes dvojici zdrojových polí a obsluhovaná místnost VZT má vlastní kaskádovou vazbu. [Migrace](../../../scripts/database/migrate_room_codes.py)
- Nácvik použil vrstvy evidence obnovené z ověřené zálohy v izolované transakci. Prošla výměna čísel, cyklus tří místností, pozdější doplnění místnosti a opakované spuštění. Samostatný nácvik s produkčními triggery skončil rollbackem. Při nasazení proběhlo porovnání podle `fid` a kontrola výsledků 15 pohledů. Nové spojení po commitu potvrdilo výsledek.
- Mapové služby pro evidenci a pronájem vrátily pro filtr budovy `S1` devět položek včetně `S1_1.01`. Přesná shoda kódu v datové službě mapy vrátila jednu místnost. Prošlo 343 cílených testů. Kontrola SQLAlchemy porovnala načtení, generování kódu a cizí klíče u 30 tabulek včetně uzlů topení.
- Databázové pohledy a používání nového formátu v mapových službách jsou ověřené. Samostatný desktopový projekt QGIS nebyl během nasazení k dispozici ke kontrole lokálních výrazů a filtrů.

### První etapa pro postupné zakreslování

Od 27. 11. 2026 se v `RACKY`, `plynovodni_uzly` a `vodovodni_uzly` kontroluje přesná shoda budovy a označení s číselníkem při uložení zařízení i při vložení nebo přejmenování místnosti. Dokud dvojice nemá protějšek, zůstává `mistnost_id` NULL a obě zdrojová pole lze dál editovat v QGIS. Při nalezení shody se převezme aktuální klíč přímo z číselníku. Vrstvy tak fungují i s budoucím podtržítkem. Po nasazení mělo vazbu 6 z 28 racků, 17 ze 73 plynovodních uzlů a 120 z 344 vodovodních uzlů. [Migrace](../../../scripts/database/resolve_pending_room_locations.sql)

## Výsledek pro obsluhu

Místnost se přejmenuje jednou v `evidence."MÍSTNOSTI"`. Při změně čísla z `1.01` na `1.09` v budově `S1` mají číselník, zařízení, sítě, mapa i revize po potvrzení transakce ukazovat `S1_1.09`. Zařízení zůstává ve stejné fyzické místnosti. Pokud vyústka obsluhuje jinou místnost, každá z těchto dvou vazeb sleduje svou vlastní místnost. Pasport může přečíslovat celou budovu najednou. Požadovaný stav obsahuje pouze aktuální označení. [Rozhodnutí DEC-256](../../decisions/DECISIONS.md#dec-256--aktuální-označení-místností)

| Vstup nebo operace | Cílové chování |
| --- | --- |
| Budova `S1`, místnost `1.01` | `mistnost_id = S1_1.01`. Platné kódy se skládají ze zdrojových polí. |
| Budova zadaná, místnost neznámá | Budova zůstane vyplněná. Prázdné označení včetně samotných mezer se převede na SQL NULL a `mistnost_id` bude NULL. Totéž platí pro chybějící budovu. |
| Zdrojové označení přesně `_venku` | Po dohodnuté změně je v poli místnosti `venku`. Pro budovu `S1` dává nový vzorec `S1_venku`. Formát venkovních objektů v QGIS je otevřený. |
| Nové označení obsahuje `_` | Navržené pravidlo vyhrazuje podtržítko pro oddělovač. Formulář i databáze mají vysvětlit chybu před uložením. Zachovat tečky, pomlčky, velikost písmen i vnitřní mezery. Ověřit budoucí kódy z pasportu. |
| Změna čísla nebo výměna čísel | Řádek místnosti si ponechá `fid`. Mění se zdrojové označení, z něj vznikne nový kód a navázané řádky převezmou změnu. |

## Rozsah z živého katalogu a dat

Výchozí čtecí snímek před zavedením párování dne 27. 11. 2026. PostgreSQL měl 29 tabulek s uloženým generovaným `mistnost_id` používajícím `budova || "místnost"`. Kód vystavovalo také 15 pohledů. MSSQL sloupec nemá.

| Skupina | Tabulky ve schématu `evidence` | Dopad |
| --- | --- | --- |
| Číselník | `MÍSTNOSTI` | 123 řádků, primární klíč `fid`, unikátní textový `mistnost_id`. |
| Zařízení a vrstvy s FK na fyzickou místnost (17) | `BOJLERY`, `DVEŘE`, `HASÍCÍ PŘÍSTROJE`, `KLIMATIZACE`, `MAR SKŘÍNĚ`, `PLYNOVÁ ZAŘÍZENÍ`, `POSUVNÉ DVEŘE`, `POŽÁRNÍ ROLETY`, `RADIÁTORY`, `ROZVODOVÉ SKŘÍNĚ`, `RYCHLOBĚŽNÉ ROLETY`, `SEKČNÍ VRATA`, `SPALINOVÉ CESTY`, `TLAKOVÉ NÁDOBY`, `VZT`, `VZT ROZVODY`, `vzt_rozvody_uzly` | Stávající FK jsou na generovaném textu. Nahradit fyzickou vazbou schopnou přenést nové označení do zdrojových polí. |
| Tabulky bez fyzického FK, všechny vyplněné hodnoty nyní spárovatelné (8) | `ELEKTRICKÉ KOTLE`, `HYDRANTY`, `chladivove_potrubi`, `chladivove_uzly`, `plynovod`, `plynovodni_potrubi`, `topeni_potrubi`, `vodovodni_potrubi` | Zahrnout také prázdné tabulky a rozpracované řádky se samotnou budovou. |
| Tabulky bez fyzického FK s nesoulady (3) | `RACKY` (22 řádků), `plynovodni_uzly` (26), `vodovodni_uzly` (54) | 102 řádků, 63 různých současných klíčů mimo číselník. Šest racků má vyplněnou jen budovu a prázdný text místnosti. |
| Obsluhovaná místnost navíc | `vzt_rozvody_uzly.obsluhovana_mistnost_id` | Ručně vybraný textový FK na místnost, dnes bez hodnot. Počítat i s vyústkami zadanými mezi plánem a migrací. |

Před párováním používalo všech 18 FK na číselník `ON UPDATE NO ACTION` a `ON DELETE NO ACTION`. Žádný nebyl odložitelný. Při projekci sjednoceného formátu nad původními vstupy ve 29 tabulkách vyšlo z **1 396 řádků** 910 změněných kódů, 39 stejných kódů po přejmenování `_venku`, šest přechodů na NULL a 441 již existujících NULL. Vzniklo 180 různých nenulových kódů, žádný pro dvě různé dvojice. Mezi zdrojovými částmi obsahovalo podtržítko pouze přesné `_venku`. Jde o výchozí porovnání před opravami chybějících vazeb. [Mapa databáze](../../inventories/database.md)

### Návaznosti bez vlastního sloupce s kódem

- `topeni_uzly` používá `budova, mistnost` bez diakritiky. Všech 237 dvojic odpovídá číselníku, včetně tří s `_venku`. Zahrnout do kaskády po zdrojových polích.
- `ZDVIHACÍ PLOŠINY` již používají `venku`. Jeden řádek má úplnou dvojici bez protějšku v číselníku. Prověřit samostatně vedle 102 řádků výše.
- `MAR CPU a převodníky`, `OPTICKÉ VANY` a `SWITCHE` používají synchronizaci umístění z racku. Zachovat jedinou cestu aktualizace přes rack a vyzkoušet všech šest synchronizačních funkcí. Prověřit i možnost zadání zařízení bez racku a způsob editace jeho umístění.
- Prověřit 15 přímých pohledů včetně `revize.v_mapa_terminy_zarizeni`, další závislé pohledy a vrstvy vracející jen název místnosti. U měřidel určit původ polí. Popisek ze zahraniční tabulky může mít význam ve zdrojovém systému. Pokud má zobrazovat aktuální místnost evidence, použít místní vazbu v PostgreSQL pohledu a ověřit ji na zařízení. MSSQL zůstává vlastníkem svých zdrojových údajů.
- `dashboard."Map_Layers"`, FastAPI a Streamlit používají kód v identifikaci, filtrech a popiscích. Rozlišit konfiguraci obsahující název sloupce od uloženého konkrétního kódu. U každé používané QGIS vrstvy zkontrolovat formuláře, relace, filtry, štítky, výrazy skládající kód a uložené konkrétní hodnoty. Prověřit také používané exporty a offline vrstvy. Nový export se sestaví z aktuálních dat.

## Doporučená konstrukce vazeb

1. V `MÍSTNOSTI` zachovat `fid` a unikátní `mistnost_id`. Přidat unikátní dvojici `(budova, "místnost")`. Stejná normalizace platí při zápisu zdrojových polí v číselníku i ve vrstvách. Při vyplnění obou částí je výsledkem `budova || '_' || "místnost"`, jinak NULL.
2. U vrstev pořizovaných před zaměřením místnosti ponechat zapisovatelné `budova` a `místnost`. `mistnost_id` přebírat z číselníku pouze po přesné shodě obou neprázdných částí. Bez shody uložit NULL a po vytvoření odpovídající místnosti jej automaticky doplnit. Složený FK `(budova, místnost, mistnost_id)` s `MATCH SIMPLE` připouští čekající záznamy a u spárovaných přenáší změnu všech tří hodnot přes `ON UPDATE CASCADE`. Tento postup se týká `RACKY`, `plynovodni_uzly` a `vodovodni_uzly`. Při plošné migraci obdobně pokrýt další vrstvy vyžadující postupný zápis. Pro zbývající vrstvy s povinnou shodou použít FK na zapisovatelnou dvojici podle bodu 1. U `topeni_uzly` se zdrojové pole jmenuje `mistnost`.
3. U vyústky zachovat samostatný, zapisovatelný `obsluhovana_mistnost_id` s FK na unikátní textový kód číselníku a s `ON UPDATE CASCADE`. Nové označení obsluhované místnosti se propíše i tehdy, když je vyústka fyzicky jinde. Při prvním převodu použít explicitní mapování přes `fid` cílové místnosti.
4. Při běžné editaci v QGIS se přejmenuje řádek číselníku se stejným `fid`. Při editaci umístění zařízení lze dál vybrat jinou platnou místnost. Pro úplný nový pasport připravit jednorázové mapování `fid → nové označení`; rozdělení a slučování místností vyžaduje přidělit zařízení konkrétním cílovým místnostem. Dočasná převodní data skončí s migrací.

PostgreSQL sestavuje generovaný sloupec z polí téhož řádku. Kaskáda na dvojici zdrojových polí tak řeší i čitelné popisky, které klient odebírá ze sloupce `místnost`. [Generované sloupce PostgreSQL 18](https://www.postgresql.org/docs/18/ddl-generated-columns.html) · [Referenční akce PostgreSQL 18](https://www.postgresql.org/docs/18/ddl-constraints.html#DDL-CONSTRAINTS-FK)

## Pořadí migrace

1. **Obnovit inventuru a ověřit čekající umístění.** V čtecím snímku připravit převod podle zdrojové dvojice a `fid` existující místnosti. Ve třech vrstvách s automatickým párováním má každá nespárovaná dvojice NULL ve vazbě. Původní označení a budova jsou podkladem pro pozdější spárování. Existující čekající záznamy jsou platným stavem a umožňují pokračovat v migraci. U zdvihací plošiny prověřit význam textového venkovního umístění.
2. **Připravit společnou změnu.** Sepsat vlastníky, definice, pořadí sloupců, granty, indexy, omezení, triggery a přímé i nepřímé závislosti pohledů. Upravit mapování SQLAlchemy v modulech evidence a rolet, budoucí instalační postupy a spotřebitele skládající starý kód. Zachovat názvy a datové typy veřejných sloupců. Prověřit filtrování přes API. Změnu chování dotčených endpointů zaznamenat podle kontraktu v `agents/API.MD` a autorizačních testech.
3. **Nacvičit konverzi na obnovené kopii.** Vyhodnotit kolize cílových dvojic a kódů, délky polí a konflikt s již existujícím `venku`. V jedné transakci uložit převodní mapu včetně obsluhovaných místností a podle potřeby dočasně rozebrat přesně známé závislosti. Nahradit původní fyzické FK, upravit zbývající generované výrazy a vazby u sloupců spravovaných triggery a převést odsouhlasené vstupy v závislých tabulkách i v číselníku. Pořadí přepisu `_venku` dohodnout s obsluhou QGIS. Pokud již přejmenování proběhlo, zachytit oba stavy podle konkrétní místnosti. Přenést vyplněné odkazy přes mapu a znovu vyhodnotit čekající dvojice, obnovit pohledy a práva v pořadí závislostí a validovat nové FK. Přepis výrazu sám o sobě nezajistí přepis uložených odkazů. Změřit dobu zámků a náklady síťových triggerů.
4. **Ověřit přeznačení celého pasportu.** Pro výměny a cykly sestavit úplnou mapu podle `fid` a předem odmítnout duplicitní cíle i obsazený cíl mimo dávku. V jediné transakci převést dotčené místnosti nejprve na unikátní volná dočasná označení, následně na konečná. Mezihodnoty musí splnit limity a kontroly všech závislých tabulek. Po obou krocích proběhnou kaskády; ostatní klienti uvidí až potvrzený výsledek. Odmítnout zastaralý pasport, pokud se od přípravy změnilo výchozí označení některého `fid`.
5. **Nasadit po nácviku.** Před produkčním zápisem pořídit čerstvou zálohu se dvěma ověřenými kopiemi. V krátkém servisním okně sladit klienty, zabránit souběžným editacím dotčených vrstev a po získání zámků zopakovat kontrolu výchozího stavu. Použít přezkoušenou transakci s časovým limitem na zámek. Nesoulad vede k rollbacku. Opakované spuštění musí rozpoznat původní či plně převedený stav a odhalit smíšené schéma. [Postup zálohování](PGDATABASE_BACKUP_PLAN_2026-10-14.md)
6. **Potvrdit výsledek z nového spojení.** Porovnat seznamy řádků podle PK, jejich původní a cílovou příslušnost, počty NULL, validitu všech FK a výsledky pohledů. Zkontrolovat síťové výpočty, QGIS, mapové filtry a načtení zařízení přes ORM. Teprve potom uvolnit editace, obnovit databázovou mapu a zapsat výsledek nasazení. Pro selhání po commitu nacvičit cílenou obnovu z předmigrační zálohy mimo produkci. Při pozdějším návratu zohlednit mezitím uložené změny. Záloha slouží k obnově, aplikace nepotřebuje historii přečíslování.

## Přejímací zkoušky

| Scénář | Co ověřit po potvrzení i při rollbacku |
| --- | --- |
| Jedna místnost a dvě budovy se stejným číslem | Při přejmenování v `S1` se u všech jejích zařízení změní označení i kód. Stejné číslo v jiné budově se zachová. Smazání používané místnosti zablokuje FK. |
| Výměna dvou čísel a cyklus tří čísel | Na každém zařízení zůstane původní fyzická místnost ověřená přes její `fid`. Nezůstanou dočasná označení. Při chybě uprostřed se obnoví celý původní stav. |
| Fyzická a obsluhovaná místnost vyústky | Přejmenovat postupně každou z obou místností. Aktualizuje se pouze odpovídající role. |
| Venkovní a neúplné údaje | U `S1_venku` zůstane shodný výsledný text a vstup bude `venku`. Částečná umístění zachovají známé údaje. Počty proti výchozí projekci vysvětlí schválené opravy. |
| Nepřímé vazby | Přejmenování místnosti racku se propíše do připojených zařízení. Ověřit uzly topení, výsledky topných a dalších dotčených síťových přepočtů i pohled revizí. Porovnat PK, geometrie a ostatní provozní atributy. |
| Klienti, souběh a opakování | Vyzkoušet výběr místnosti v QGIS, hledání nového kódu, sdílený filtr dvou mapových vrstev, revize a detail zařízení. Při souběžné editaci se žádná vazba nepřiřadí k jiné místnosti. Zopakování dokončené dávky nezmění data. |

Pro dodatečnou kontrolu desktopového projektu QGIS otevřít místnost přes kód `S1_1.01` a projít uložené výrazy obsahující staré kódy. Čekající umístění v 11 vrstvách mohou zůstat nevyplněná po celou dobu přípravy pasportu.

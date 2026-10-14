# Plán: stabilní identita měřidel a evidence výměn

Datum: 2026-10-06

Pracovní položka: `METER-REPLACEMENT-001`.

Stav: audit kroku 1 probíhá; databázový a zdrojový průzkum je zaznamenaný
v [auditní poznámce](METER_IDENTITY_AUDIT_2026-10-06.md).
Implementace a databázové migrace nezačaly. Otevřené jsou historické
identity, mapování míst a rozdíly mezi registry/skutečným schématem a ORM.

Od 2026-10-07 je náprava schémat také samostatná celoprojektová položka
`SCHEMA-CONSISTENCY-001`: [audit a postup odbavení](../database/PROJECT_SCHEMA_AUDIT_2026-10-07.md).
Převod registrů měřidel koordinovat s tímto postupem; odstranění `qgis`
vyžaduje posouzení všech jeho tabulek, nejen měřidel.

## Cíl a dohodnutý směr

### Upřesnění identity odběrného místa — 2026-10-12

Uživatel potvrdil, že `identifikace` se postupně stane označením odběrného
místa a konkrétní fyzická zařízení se k němu budou přiřazovat v čase.
Při výměně tedy automaticky nepřejmenovávat označení místa. Níže uvedený
původní návrh přípon `identifikace` starého zařízení z 2026-10-06 je tímto
upřesněním překonaný pro identifikaci místa; historická zařízení a jejich
označení se navrhnou odděleně, bez tichého přepisu starého rozhodnutí.
`node_id` ani aktuální MSSQL `fid` samy neprokazují historickou identitu místa.

První dílčí krok je [lokální PostgreSQL reference identifikací vodoměrů](../database/VODOMERY_LOCAL_REFERENCE_PLAN.md),
která umožní zachovat pět FK při vyřazování qgis. Neimplementuje ještě
časové instalace/výměny ani nepřiřazuje historická měření dnešním zařízením.
Směr a uložení tohoto dílčího plánu jsou schválené; produkční migrace ne.

- Zavést neměnné `meridlo_id` pro fyzické vodoměry, plynoměry, elektroměry
  a kalorimetry. Cílově nahradí `identifikace` jako PK zařízení.
- Zachovat existující měření a ověřit jejich návaznosti při postupné migraci.
- Použít jednu společnou PostgreSQL tabulku `monitoring.vymeny_meridel`
  s rozlišením média a jednotným auditem.
- V dalším návrhu využít již existující MSSQL `fid` jako kandidáta zdrojové
  identity (uživatelem schváleno 2026-10-06); globální mapování a životní
  cyklus klíče ještě ověřit. PostgreSQL evidenční zdroje mají být v `evidence`.
- Oddělit historii konkrétního zařízení od souvislé historie spotřeby
  měřicího místa přes několik postupně instalovaných zařízení.
- Připravit společnou pipeline výměny s adaptéry pro jednotlivá média.

Tento dokument je pracovní plán, nikoli hotové DDL nebo povolení k provedení
produkčních migrací. Konkrétní schéma, převod dat a nasazení se připraví
v následujících krocích k samostatnému přezkoumání.

## Výchozí stav

Čtyři areálové modely zařízení používají `identifikace` jako primární klíč
a mají nullable `node_id`. Databázový audit zjistil, že všechny čtyři MSSQL
registry již obsahují unikátní `fid BIGINT IDENTITY`, které ORM zatím
nemapuje. Před přidáním nového ID posoudit využití tohoto zdrojového klíče;
jeho historická neměnnost zatím není prokázaná.
Registry jsou podle modelů v MSSQL; plánovaná
evidence výměn je v PostgreSQL. Vodoměry mají navíc samostatnou SČVK cestu,
jejíž identitu a zapojení je nutné zahrnout do auditu.

Zdrojové modely:

- `moduly/mereni/vodomery/database/models.py`
- `moduly/mereni/plynomery/database/models.py`
- `moduly/mereni/elektromery/database/models.py`
- `moduly/mereni/kalorimetry/database/models.py`

`identifikace` se při plánované výměně přejmenuje. Sériové číslo může být
prázdné; `node_id` přechází na nové měřidlo. Žádný z těchto údajů sám
nenahrazuje neměnnou identitu fyzického zařízení.

## Význam identit

| Údaj | Význam | Chování při výměně |
|---|---|---|
| `meridlo_id` | Konkrétní fyzické zařízení | Staré ID zůstává, nové zařízení má jiné ID |
| `node_id` | Měřicí místo | Aktuální vazba se převede; minulou vazbu uchová historie |
| `identifikace` | Uživatelské označení | Může se změnit; původní hodnota zůstane v auditu |
| ID výměny | Konkrétní událost | Spojuje místo, staré a nové zařízení a čas účinnosti |

Audit musí potvrdit skutečnou jednoznačnost `node_id`, včetně vztahu k médiu.
Volba typu `meridlo_id`, rozsahu jeho unikátnosti a případného společného
registru identit zatím není uzavřená. Jedna tabulka výměn vyžaduje
jednoznačné odkazy na zařízení napříč zdroji i médii.

## Postup a podmínky dokončení

### 1. Audit závislostí na identifikaci

- [x] Zmapovat skutečná PK, FK, unikátní omezení a indexy dotčených tabulek
  v kontrolovaných MSSQL/PostgreSQL připojeních (2026-10-06, auditní poznámka).
- [x] Zmapovat importy, joiny, API, oprávnění k zařízením, dashboard,
  reporty, predikce, anomálie, alerty a další uložené odkazy na `identifikace`.
  První zdrojová mapa je v auditní poznámce z 2026-10-06; externí volající
  DB procedur a pohledů zůstávají otevření před odstraněním kompatibility.
- [ ] Prověřit SČVK identitu a návaznost na areálovou evidenci vodoměrů.
  PK/sériové vazby a shoda označení měření jsou ověřené; definitivní
  propojení fyzických zařízení mezi registry je stále otevřené.
- [ ] Ověřit historické přejmenování a opakované použití označení;
  označit nejednoznačné vazby bez automatického přiřazení.
  Uživatel potvrdil postup případ od případu pro historické serialy.
- [ ] Ověřit význam označení v `historie_vetve.py` a jejich mapování na místa.
  Existence současných označení byla ověřena; historický význam a časově
  platná vazba na místo zatím nejsou doložené.

Výstup: přehled závislostí a datových nejasností po médiích, který určí
rozsah migrace. Kontrola produkčních dat má být nejprve pouze pro čtení.

### 2. Uzavření návrhu identit a tabulek

- [ ] Zvolit typ a rozsah unikátnosti `meridlo_id`, způsob jeho přidělení
  a propojení MSSQL zařízení s PostgreSQL evidencí.
  Zahrnout existující MSSQL `fid` jako kandidáta zdrojové identity; nepřidávat
  další surrogate klíč bez rozhodnutí o jeho vztahu k `fid`.
- [ ] Odbavit nesoulad PG evidenčního schématu podle
  [provozního auditu a migračního návrhu](POSTGRES_EVIDENCE_DEPENDENCY_AUDIT_2026-10-06.md):
  cílové FK/runtime helpery, prostorová část, evidenční pohledy a shoda ORM.
- [ ] Navrhnout historii instalací na měřicím místě s časovou platností,
  aby odebrání aktuálního `node_id` neztratilo historickou vazbu.
- [ ] Navrhnout `monitoring.vymeny_meridel`: médium, místo, staré a nové
  zařízení, přesný čas účinnosti, snapshot označení a sériových čísel,
  autor, čas zaznamenání, stav potvrzení a audit oprav/storna.
- [ ] Navrhnout odečty včetně jednotek a více registrů; dle potřeby použít
  společnou podřízenou tabulku `monitoring.vymeny_meridel_odecty`.
- [ ] Určit časovou zónu, intervalové hranice, práci s chybějícím odečtem
  a validace duplicitních či konfliktních výměn.
- [ ] Určit zacházení s přejmenováním `identifikace`, kolizemi názvů
  a existujícími poznámkami tak, aby se neztratily původní údaje.

Výstup: přezkoumané schéma, invarianty a migrační návrh; následně připravit DDL.

### 3. Doplnění stabilních ID do zařízení

- [ ] Připravit opakovatelnou migraci, která přidá a vyplní `meridlo_id`
  jako unikátní klíč vedle dosavadního PK.
- [ ] Zajistit přidělení ID nově objeveným a ručně založeným zařízením.
- [ ] Ověřit úplnost, unikátnost a stabilitu ID při opakování migrace.

Výstup: všechna zařízení v dohodnutém rozsahu mají stabilní ID;
dosavadní aplikace zůstává během přechodu funkční.

### 4. Migrace vazeb měření a ostatních závislostí

- [ ] Doplnit odkazy na `meridlo_id` do tabulek určených auditem.
- [ ] Historické záznamy přiřadit pouze při jednoznačném určení zařízení;
  sporné záznamy vyřešit před přepnutím.
- [ ] Připravit souběžnou kompatibilitu starých a nových vazeb,
  včetně nových záznamů vznikajících během migrace.
- [ ] Ověřit počty řádků, nepřiřazené a osiřelé vazby a shodu spotřeb.

Výstup: ověřené vazby na fyzická zařízení bez ztráty nebo domyšlení historie.

### 5. Přepnutí aplikace a primárních klíčů

- [ ] Přepnout importy, čtení a zápisy postupně na stabilní ID.
- [ ] Zachovat uživatelské označení a funkční oprávnění v dashboardu/API.
- [ ] Ověřit shodu grafů, reportů, predikcí a dalších dotčených výpočtů.
- [ ] Teprve po ověření změnit PK zařízení a odpovídající FK.
- [ ] Připravit návratový postup pro jednotlivé fáze a nasazení procesů
  tak, aby stará verze nezapisovala nekompatibilní data.

Výstup: přejmenování zařízení již neporušuje jeho datové vazby.

### 6. Implementace pipeline výměny

- [ ] Připravit společnou službu a adaptéry pro registry jednotlivých médií.
- [ ] Dashboard umožní vybrat místo, staré a nové zařízení, účinný čas
  a odečty; před potvrzením zobrazí konkrétní změny.
- [ ] Ověřit existenci a příslušnost zařízení, aktivní instalaci,
  časové konflikty a opakovaný požadavek.
- [ ] Navrhnout bezpečné pořadí operací mezi MSSQL a PostgreSQL,
  idempotenci, souběh s importy a obnovu po částečném selhání.
  Nepředpokládat jednu společnou transakci přes obě databáze.
- [ ] Starému zařízení odebrat aktuální `node_id`, doplnit poznámku
  `platnost do dd.mm.yyyy` a příponu ` - do dd.mm.yyyy`.
- [ ] Novému zařízení přiřadit původní `node_id` a poznámku
  `výměna dd.mm.yyyy`; uchovat historickou instalaci starého zařízení.
- [ ] Zajistit auditovanou opravu či storno bez tichého přepsání historie.

Výstup: potvrzená výměna má konzistentní audit i registry; opakování
požadavku nebo obnova po selhání nevytvoří druhou výměnu.

### 7. Zapojení do výpočtů a historie místa

- [ ] Zapojit potvrzené výměny do zpracování odečtů po jednotlivých médiích.
- [ ] Nepočítat prostý rozdíl kumulativních stavů přes dvě fyzická měřidla.
  Zohlednit konečný a počáteční odečet a přiznat chybějící pokrytí.
- [ ] Nulový či záporný stav sám nesmí potvrdit výměnu/reset;
  `expected_zero` zůstává seznamem očekávané nuly, nikoli důkazem výměny.
- [ ] Grafy a reporty místa propojí postupně instalovaná měřidla,
  zatímco historie zařízení zůstane oddělená.
- [ ] Pokud audit potvrdí, že historie větví reprezentuje měřicí místa,
  navázat ji na místo a časovou platnost. Samotná výměna na stejném místě
  nezmění příslušnost k větvi.

Výstup: správné výsledky před výměnou, na její hranici i po ní.

### 8. Ověření a řízené nasazení

- [ ] Ověřit běžnou výměnu, více výměn na jednom místě, historické zadání,
  přejmenování, chybějící odečet a více registrů elektroměru.
- [ ] Ověřit konflikt, souběžné požadavky, opakování a selhání mezi DB kroky.
- [ ] Projít paritní kontroly historie a výpočtů před/po migraci.
- [ ] Aktualizovat `agents/API.MD` a autorizační regresní testy při změnách API.
- [ ] Připravit nasazovací postup, zálohu, ověřovací dotazy a obnovu.
- [ ] Zaznamenat skutečně provedené migrace a provozní ověření.

Výstup: ověřená pipeline a doložený stav nasazení pro každé médium.

## Pravidla odbavování

- Kroky odbavovat v uvedeném pořadí; případné výjimky zdůvodnit v tomto plánu.
- Checkbox označit až po splnění a připojit datum, výsledek a odkaz na důkaz.
- Rozlišovat hotový návrh, lokální implementaci a skutečné nasazení.
- Produkční data neupravovat při auditu; nejasné vazby nikdy neodhadovat.
- Historická rozhodnutí neměnit potichu; změnu směru zaznamenat výslovně.

## Související dokumenty

- [Backlog](../../work/BACKLOG.md): `METER-REPLACEMENT-001`.
- [Session notes](../../history/SESSION_NOTES.md): původní požadavek 2026-09-22.
- [Plán DB historie větví](../vodomery/VODOMERY_BRANCH_HISTORY_DB_PLAN.md).
- [Čtvrthodinový přehled větve](../vodomery/plánu.md).
- [Python historie větví](../../../moduly/mereni/vodomery/SCVK/historie_vetve.py).

## Záznam postupu

- 2026-10-06: zapsán odsouhlasený směr a postupný plán. Žádný implementační
  krok ani produkční migrace zatím nebyly v rámci tohoto plánu provedeny.
- 2026-10-06: provedena první zdrojová mapa a read-only audit obou databází;
  výsledky v `METER_IDENTITY_AUDIT_2026-10-06.md`. Nalezen existující unikátní
  `fid`, rozdíly skutečného schématu proti ORM a nejednoznačné historické
  serialy. Krok 1 zůstává otevřený v uvedených datových otázkách.
- 2026-10-06: uživatel schválil směr využití `fid`, potvrdil `evidence` jako
  požadované PG evidenční schéma a vědomý přechodový stav neúplných `node_id`.
  Rozpor schémat byl prověřen přímo přes katalog a původ konfigurace;
  viz `METER_EVIDENCE_SCHEMA_REVIEW_2026-10-06.md`. Historické serialy
  se budou vyjasňovat jednotlivě, bez automatických přiřazení.
- 2026-10-06: uživatelem potvrzená provozní DB byla důkladně prověřena
  přímo z přiloženého `.env`. Podklad v
  `POSTGRES_EVIDENCE_DEPENDENCY_AUDIT_2026-10-06.md` identifikuje přesných
  pět FK, kandidáty SET SCHEMA, chybějící prostorovou vrstvu a nutnost
  sladit helpery, které by po přesunu začaly FK odstraňovat. Bez DB změn.

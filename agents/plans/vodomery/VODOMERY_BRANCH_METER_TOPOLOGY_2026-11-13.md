# Příslušnost, topologie a započtení vodoměrů

Datum: 2026-11-13  
Stav: odloženo na samostatnou budoucí úpravu; evidence v backlogu VOD-BRANCH-DB-001

## Revize 2026-12-29 – dvě vrstvy historie

Návrh pro budoucí fázi 3. Provozní deník musí zachytit i zásahy, při
kterých se nezmění příslušnost žádného vodoměru. Z historie členství
nelze zpětně spolehlivě odvodit polohy šoupat.

### 1. Provozní historie šoupat pro hledání úniků a nesrovnalostí

- Vycházet z časově určeného výchozího stavu šoupat.
  Pro každé šoupě vést posloupnost událostí podle stabilního `node_id`.
  Společné ID operace propojí jednotlivé zásahy při jednom přepojení.
- Uložit ID události, druh zásahu, původní a výslednou fyzickou polohu
  (včetně částečné a neznámé), čas účinnosti, čas zápisu, autora,
  zdroj a poznámku. Časy ukládat jako okamžiky v UTC
  s místním kontextem Europe/Prague. Opravu navázat na původní záznam.
- Změny `otevřeno` zachytit triggerem nad `evidence.vodovodni_uzly`.
  Pro dotažení nebo kontrolu bez změny příznaku umožnit výslovný zápis
  z QGIS do téhož deníku. Rozlišit doplnění kresby, zjištění skutečné
  polohy a fyzickou manipulaci. Neznámý počátek netěsnosti nedatovat
  zpětně podle okamžiku zjištění.
- Pro diagnostiku sledovat polohy šoupat v čase a porovnávat
  odečty a tlaky před a po zásahu. Označit intervaly protínající zásah.
  Událost zachovat i při nejednoznačném výsledku přepočtu.

### 2. Odvozená historie příslušnosti vodoměrů pro fakturaci

- Po dokončení operace vyhodnotit síť podle aktuální mapy a poloh
  šoupat. Porovnat výsledek pro každý vodoměr s posledním potvrzeným
  stavem. Jedna operace může změnit příslušnost nula až mnoha vodoměrů.
- Pouze při skutečné změně ukončit dosavadní interval a otevřít nový
  s platností `[od, do)` podle času účinnosti. Uchovat vazbu na operaci.
  Zajistit nepřekrývání intervalů a opakovatelný přepočet
  bez duplicit. Rozlišit potvrzené odpojení od chybějícího napojení.
- Více zdrojů nebo neúplnou mapu předat ke kontrole. Nevytvářet
  fakturační přiřazení odhadem. Při pozdní opravě přepočítat dotčené
  období a vyčíslit rozdíly před změnou uzavřené fakturace.
- Fakturace použije potvrzené intervaly a dobově platná pravidla započtení.
  Zachovat kompatibilitu s `monitoring.historie_vetvi_scvk`, kde členství
  dnes zároveň určuje součet. Kontrolní měřidla nesmějí zdvojit spotřebu.

### Ověřovací případy z 29. 12. 2026 (Europe/Prague)

| Čas | Provozní deník | Očekávaný dopad na členství |
| --- | --- | --- |
| 08:40 | Zavřít 63, otevřít 95 a 89. | E_V1 přechází z DP na HE, F_V1 se po odpojení připojuje k HE. |
| 11:30 | Dotažení nedovřeného 97 na slepé odbočce, v GIS již zavřeno. | Žádná změna intervalů. Zásah je dohledatelný při analýze úniku. |
| 11:40 | Zavřít 390 a otevřít 63 jako jednu operaci. Doplnění 390 do mapy evidovat zvlášť. | E_V1 a F_V1 přecházejí z HE na DP. Odbočka k 97 zůstává na HE. |

Po posledním přepojení odpovídalo všech 39 bilančních vodoměrů
průchodnosti GIS i evidenci větví (HE 14, DP 2, DV 13, GR 10).
Tato kontrola potvrzuje aktuální stav. Dřívější polohy z ní nelze odvodit.

## Návrh SQLAlchemy 2.0 pro budoucí implementaci (2026-12-29)

Rozsah zahrnuje dvě nové tabulky v PostgreSQL a rozšíření jedné existující.
Historii topologie nevedeme. Používáme aktuální uzly a potrubí v GIS.
Po změně kresby nemusí simulace dřívějších poloh odpovídat tehdejšímu
zapojení. Potvrzené historické intervaly proto nepřepisujeme podle dnešní mapy.

### 1. Vazby mezi tabulkami

- `evidence.vodovodni_uzly` drží aktuální stav. Šoupě identifikuje unikátní
  `node_id`, nikoliv `fid`. Při zápisu ověřit typ uzlu `šoupě`.
- `monitoring.vodovodni_operace` sdružuje zásahy s jednou účinností.
- `monitoring.vodovodni_historie_soupat` obsahuje jednotlivé zásahy.
  Jedna dokončená operace má jeden nebo více záznamů.
- `monitoring.historie_vetvi_scvk` eviduje intervaly členství. Jedna
  operace může otevřít či uzavřít libovolný počet intervalů včetně nuly.

### 2. Společná operace

Následující návrh používá stávající základ modelů monitoringu.
Při migraci ověřit vazbu mezi oddělenými metadaty evidence a monitoringu.

```python
from __future__ import annotations

from datetime import datetime

from sqlalchemy import (
    BigInteger, Boolean, CheckConstraint, DateTime, ForeignKey,
    Identity, Index, Integer, String, Text, UniqueConstraint, text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from moduly.evidence.catalog.database.models import EvidenceVodovodniUzly
from moduly.mereni.operations.database.models import Base


class MonitoringVodovodniOperace(Base):
    __tablename__ = "vodovodni_operace"
    __table_args__ = (
        CheckConstraint(
            "stav IN ('rozpracovano', 'dokonceno', "
            "'vyzaduje_kontrolu', 'stornovano')",
            name="ck_vodovodni_operace_stav",
        ),
        Index("ix_vodovodni_operace_cas", "cas_ucinnosti"),
        {"schema": "monitoring"},
    )

    id: Mapped[int] = mapped_column(BigInteger, Identity(), primary_key=True)
    cas_ucinnosti: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    cas_zapisu: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=text("clock_timestamp()")
    )
    nazev: Mapped[str] = mapped_column(String(250))
    duvod: Mapped[str | None] = mapped_column(Text)
    stav: Mapped[str] = mapped_column(
        String(30), server_default=text("'rozpracovano'")
    )
    provedl: Mapped[str | None] = mapped_column(String(150))
    zapsal: Mapped[str] = mapped_column(
        String(150), server_default=text("CURRENT_USER")
    )
    zdroj: Mapped[str] = mapped_column(String(50))
    poznamka: Mapped[str | None] = mapped_column(Text)

    manipulace: Mapped[list[MonitoringHistorieSoupat]] = relationship(
        back_populates="operace"
    )
```

`provedl` označuje pracovníka v terénu, `zapsal` autora evidence.
Při sdíleném účtu PostgreSQL odlišit přihlášeného uživatele aplikace
od databázové role. Zdroj může být QGIS, API, ruční zápis nebo migrace.
Důvod může být hledání úniku, havárie či údržba.

### 3. Jednotlivé manipulace

```python
class MonitoringHistorieSoupat(Base):
    __tablename__ = "vodovodni_historie_soupat"
    __table_args__ = (
        CheckConstraint(
            "stav_pred IN ('otevreno', 'zavreno', "
            "'castecne_otevreno', 'nezjisteno')",
            name="ck_soupata_stav_pred",
        ),
        CheckConstraint(
            "stav_po IN ('otevreno', 'zavreno', "
            "'castecne_otevreno', 'nezjisteno')",
            name="ck_soupata_stav_po",
        ),
        CheckConstraint(
            "typ_udalosti IN ('otevreni', 'uzavreni', 'dotazeni', "
            "'kontrola', 'oprava_evidence', 'vychozi_stav', 'regulace')",
            name="ck_soupata_typ_udalosti",
        ),
        UniqueConstraint("operace_id", "poradi", name="uq_soupata_operace_poradi"),
        Index("ix_soupata_node_cas", "node_id", "cas_zmeny"),
        Index("ix_soupata_cas_zapisu", "cas_zapisu"),
        {"schema": "monitoring"},
    )

    id: Mapped[int] = mapped_column(BigInteger, Identity(), primary_key=True)
    operace_id: Mapped[int] = mapped_column(
        ForeignKey("monitoring.vodovodni_operace.id", ondelete="RESTRICT")
    )
    node_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey(EvidenceVodovodniUzly.node_id, ondelete="RESTRICT")
    )
    poradi: Mapped[int] = mapped_column(Integer)
    typ_udalosti: Mapped[str] = mapped_column(String(30))
    stav_pred: Mapped[str] = mapped_column(String(30))
    stav_po: Mapped[str] = mapped_column(String(30))
    gis_otevreno_pred: Mapped[bool | None] = mapped_column(Boolean)
    gis_otevreno_po: Mapped[bool | None] = mapped_column(Boolean)
    cas_zmeny: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    cas_zapisu: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=text("clock_timestamp()")
    )
    zapsal: Mapped[str] = mapped_column(
        String(150), server_default=text("CURRENT_USER")
    )
    opravuje_id: Mapped[int | None] = mapped_column(
        ForeignKey("monitoring.vodovodni_historie_soupat.id", ondelete="RESTRICT")
    )
    poznamka: Mapped[str | None] = mapped_column(Text)

    operace: Mapped[MonitoringVodovodniOperace] = relationship(
        back_populates="manipulace"
    )
```

Fyzická poloha a příznak GIS jsou samostatné údaje. Kontrola může mít
shodné hodnoty před i po zásahu. U nově dokresleného uzlu může hodnota
GIS před zápisem chybět. Oprava odkazuje na původní řádek přes
`opravuje_id`. Původní záznam zachovat, při výpočtu nezapočítat oba.

### 4. Rozšíření existujícího modelu MonitoringHistorieVetviScvk

Doplnit do třídy v `moduly/mereni/operations/database/models.py`.
Zachovat stávající sloupce včetně původu, pořadí a otisku záznamu.

```python
    operace_od_id: Mapped[int | None] = mapped_column(
        ForeignKey("monitoring.vodovodni_operace.id", ondelete="RESTRICT"),
        index=True,
    )
    operace_do_id: Mapped[int | None] = mapped_column(
        ForeignKey("monitoring.vodovodni_operace.id", ondelete="RESTRICT"),
        index=True,
    )
    uzavreno_v_db: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    uzavrel: Mapped[str | None] = mapped_column(String(150))
    role_vodomeru: Mapped[str | None] = mapped_column(String(30))
    zahrnout_do_souctu: Mapped[bool] = mapped_column(
        Boolean, server_default=text("true")
    )
    nadrazeny_vodomer: Mapped[str | None] = mapped_column(String(250))
```

Vazby na otevírající a uzavírající operaci jsou u nedoložených starších
intervalů NULL. Výchozí hodnotu `true` použít pro migraci dosavadních
bilančních řádků. Pro nové zápisy vyžadovat explicitní rozhodnutí
o započtení a po migraci výchozí hodnotu odstranit. Kontrolní měřidla
zahrnout do evidence až po úpravě čtenářů součtů.

Po kontrole starších překryvů navrhnout pro jednoznačné členství omezení
`EXCLUDE USING gist` nad identifikací a časovým rozsahem `[od, do)`.
Pro rovnost textu ověřit dostupnost `btree_gist`. U dnešních místních
časů použít `tsrange`, po případné migraci na časové okamžiky `tstzrange`.
Ověřit souběh zápisů, opožděné opravy a opakované dokončení stejné operace.

### 5. Skutečný čas a čas zápisu

| Údaj | Význam |
| --- | --- |
| `cas_zmeny` | Fyzický zásah na jednom šoupěti |
| `cas_ucinnosti` | Začátek platnosti výsledného přepojení |
| `cas_zapisu` | Okamžik vložení každého záznamu operace i manipulace do DB |
| `valid_from`, `valid_to_exclusive` | Začátek včetně a konec bez krajního okamžiku |
| `created_at` | Vytvoření řádku členství v DB |
| `uzavreno_v_db`, `uzavrel` | Čas a autor uzavření řádku v DB |

Příklad opožděné evidence. Zásah i účinnost v 08:40, vložení v 09:17,
zpoždění 37 minut. Pro členství použít 08:40. U jednotlivých šoupat
zachovat i rozdílné časy fyzických úkonů. Je-li mezistav samostatně
účinný, založit další operaci.

Nové časy ukládat jako `TIMESTAMPTZ`, zobrazovat v Europe/Prague.
U stávajících `valid_from` a `valid_to_exclusive` bez časového pásma
řízeně převádět na pražský čas. Otestovat obě změny letního času a
nejednoznačné časy předat k ověření. Případná migrace je samostatný krok.
DB má pro čas vložení vynutit `clock_timestamp()` triggerem a chránit jej
před přepsáním. Výchozí hodnota sama dovoluje explicitní vstup. Jde o čas
vložení řádku, který se může lišit od začátku i potvrzení transakce.

### 6. Příklad vazeb z 29. 12. 2026

Ilustrační ID operací 1, 2 a 3 odpovídají výše uvedeným časům 08:40,
11:30 a 11:40. V deníku vznikne šest manipulací. U 97 uložit
`dotazeni`, fyzicky `castecne_otevreno` → `zavreno`, v GIS False → False.
Časy zápisu doplní databáze při skutečném vložení.

| Vodoměr | Větev | Od | Do | Operace od | Operace do |
| --- | --- | --- | --- | --- | --- |
| E_V1 | DP | dříve | 08:40 | neznámá | 1 |
| E_V1 | HE | 08:40 | 11:40 | 1 | 3 |
| F_V1 | HE | 08:40 | 11:40 | 1 | 3 |
| E_V1 | DP | 11:40 | otevřený interval | 3 | NULL |
| F_V1 | DP | 11:40 | otevřený interval | 3 | NULL |

Operace 2 zůstává pouze v provozní evidenci. V čase 11:40 již pro E a F
platí DP. Opakování výpočtu nesmí založit další intervaly.

### 7. Varianta B – automatické založení operace při uložení v QGIS

Preferovaný postup od 29. 12. 2026 pro budoucí implementaci. Obsluha
nemusí před editací zakládat operaci ani ručně zadávat její ID.

1. **Upravit šoupata v mapě.** V běžném editačním režimu vrstvy
   `evidence.vodovodni_uzly` změnit `otevřeno` a zvolit uložení.
   Doplněk porovná původní a výsledné hodnoty u šoupat. Změny popisu,
   geometrie, potrubí, jiných typů uzlů a automatické změny `větev`
   samy formulář nevyvolají. U nového šoupěte rozlišit doplnění
   evidence a skutečný zásah. Vrácenou editaci nepočítat jako manipulaci.
2. **Potvrdit souhrn.** Doplněk nabídne společný formulář před zápisem.
   Například 390 zavřeno a 63 otevřeno tvoří jednu skupinu s účinností
   29. 12. 2026 11:40. Umožnit rozdělit nesouvisející zásahy. Po potvrzení
   PostgreSQL automaticky přidělí každé skupině vlastní ID operace.
   Dotažení 97 v 11:30 je samostatný zásah i při nezměněném příznaku.
3. **Zapsat deník.** Předat explicitní ID operace v rámci zápisu změny
   šoupěte. Trigger zachytí změnu `otevřeno`. Při nezměněném příznaku
   použít explicitní záznam formuláře. Zabránit dvojímu zápisu. Neseskupovat
   podle poslední otevřené operace, uživatele ani časové blízkosti.
4. **Přepočítat síť.** Navázat na `evidence.recompute_network()`. Během
   editace mohou vzniknout dočasná přiřazení a NULL. Pro vyhodnocení
   počkat na dokončení všech změn dané operace.
5. **Dokončit operaci.** Po potvrzení celé skupiny porovnat konečný výsledek
   s posledním potvrzeným členstvím. Při dodatečném zadání do minulosti
   ověřit následné operace a dotčené období před změnou fakturace.
6. **Uložit potvrzené změny.** Atomicky uzavřít a otevřít jen dotčené
   intervaly a navázat je na operaci. Když se členství nezmění, ponechat
   pouze provozní záznamy. Nezapisovat přechodné stavy z pořadí editací.
7. **Vyřešit výjimky.** Při více zdrojích, odpojení či nejasném napojení
   zachovat deník, označit operaci `vyzaduje_kontrolu` a nepromítnout
   neověřený výsledek do fakturace. Po potvrzení zpracování bezpečně opakovat.

### 8. Návrh lokálního doplňku PyQGIS „Vodovodní síť“

**Formulář uložení** zobrazí pro každý řádek ID šoupěte, popis, původní
a nový stav. Nabídne upravitelný místní čas účinnosti, společný čas zásahů
s možností změny jednotlivých časů, název, druh operace, důvod, pracovníka
a poznámku. Druh operace lze zachytit v názvu, druh manipulace v
`typ_udalosti`. Čas vložení vyplní výhradně DB. Při zrušení formuláře
ponechat úpravy k další editaci bez potvrzeného zápisu.

**Nástrojová lišta** má v první etapě dvě akce.

- **Uložit manipulace** zajistí řízené uložení, pokud nelze bezpečně
  obsloužit standardní uložení. Použije stejný souhrnný formulář.
- **Zaznamenat zásah** otevře pro vybrané šoupě formulář s ID, popisem,
  větví, stavem GIS, druhem zásahu, fyzickou polohou před a po, skutečným
  časem a poznámkou. Umožní dotažení, kontrolu a opravu evidence bez
  přepnutí příznaku. Ověřit na případu 97.

Později lze doplnit **Historii šoupěte** a **Kontrolu sítě** pro vyhledání
odpojených uzlů a nejednoznačného napájení.

**Technické ověření před implementací**

- Zjistit verzi QGIS, poskytovatele vrstvy a režim transakcí projektu.
  V běžném režimu prověřit `editingStarted`, `attributeValueChanged`,
  `editBuffer().changedAttributeValues()`, `beforeCommitChanges`,
  `afterCommitChanges` a `afterRollBack`. Při databázové transakční
  skupině mohou změny odcházet přímo poskytovateli. Ověřit dostupnost
  původních hodnot a předání kontextu operace před spuštěním triggerů.
- Signál před uložením sám nezaručuje možnost zápis zrušit.
  [QgsVectorLayer](https://api.qgis.org/api/classQgsVectorLayer.html)
  neuvádí `setAllowCommit()` jako dostupné v Pythonu. Pokud nelze
  zajistit zrušení a společnou transakci, použít řízené uložení
  a na straně DB zabránit obcházení deníku přímou změnou polohy.
- Zajistit jednu [databázovou transakci](https://api.qgis.org/api/classQgsTransaction.html)
  pro změny poloh, operaci, deník a potvrzené intervaly. Samostatný zápis
  historie jiným spojením po uložení mapy tuto podmínku nesplní. Při
  technické chybě vrátit celý zápis. Při věcné nejasnosti použít krok 7.
  Po úspěchu obnovit vrstvu. Při zahození editací vyčistit připravené údaje.
- Otestovat standardní uložení i uložení při ukončení editace, nesouvisející
  změny ve stejné dávce, zrušení, opakování, dvě souběžné obsluhy,
  nedostupnost doplňku a selhání DB. Při ověřování nepřepisovat živou síť.

**Distribuce** jako lokální doplněk pro pracovní stanice. Navržený adresář
`moduly/gis/qgis_plugins/vodovodni_sit/` bude obsahovat `__init__.py`,
`metadata.txt`, `plugin.py`, `database.py`, `manipulace.py`, formuláře
`dialogs/manipulace.ui` a `dialogs/zasah.ui`, `icons/` a později `historie.py`.
Použít stávající autorizované připojení QGIS bez ukládání hesel v doplňku.
Přepočet sítě, čas zápisu, kontrola integrity a historie zůstávají v PostgreSQL.

## Revize 2026-12-28 – přepojení v QGIS a role měřidel

Stav zůstává odložený podle DEC-245. Tato revize upřesňuje fázi 3
[plánu historie větví](VODOMERY_BRANCH_HISTORY_DB_PLAN.md). Do dokončení
a ověření mapy zachovat dosavadní ruční historii a její přenos do
`monitoring.historie_vetvi_scvk`.

### Co už v databázi je

- Pohled `evidence."v_VODOMĚRY"` spojuje uzly s
  `mssql."Zarizeni_vodomery"` přes `node_id`. K 2026-12-28 má tabulka
  64 řádků, 64 různých uzlů a 64 různých identifikací. Před nasazením
  ověřit vazbu i pro výměny měřidel a změny mapy.
- Textové pole `podruzny` směšuje roli a rodiče. Sedm měřidel SCVK má
  hodnotu `Fakturační`, B1_V1 a L_V1 mají `kontrolni`. A_V2 uvádí A_V1,
  A_V1 uvádí B0_V2, B0_V1 uvádí SCVK_GR a B0_V2 uvádí SCVK_DP. Statický
  rodič nedokládá skutečnou cestu vody po přepojení.
- Navrhnout samostatný číselníkový údaj `role_vodomeru` v evidenci měřidel
  a zpřístupnit ho v pohledu. Zahrnout `fakturacni`, `kontrolni`,
  `podruzny` a `nezjisteno`. Před volbou úložiště ověřit vlastníka
  a synchronizaci zdrojové tabulky. Původní pole zachovat do kontroly
  všech čtenářů. Role, časově platný rodič, napájecí větev a pravidlo
  `zahrnout_do_souctu` se vyhodnocují odděleně. Změny nesmějí zpětně
  měnit historické bilance.

### Od manipulace šoupatem k historii

1. Na `evidence.vodovodni_uzly` již existuje `trg_recompute_network`.
   Po změně `otevřeno` volá `evidence.recompute_network()`, která mimo jiné
   vynuluje a znovu přiřadí `větev` uzlům mimo zdroje. Přepočet současného
   stavu sám neukládá historii členství SCVK.
2. V budoucnu evidovat manipulaci z QGIS včetně ID operace, uzlu,
   původní a nové polohy, skutečného času účinnosti, času zápisu a autora.
   Související změny šoupat se stejnou účinností zpracovat společně.
   Zachovat skutečné mezistavy s odlišnou účinností.
   Rozlišit opravu kresby od provozní změny.
3. Automatický zápis navázat na dokončený přepočet celé operace. Porovnat
   poslední potvrzené přiřazení s výsledkem. Řádkový trigger nad každou
   změnou `větev` by zachytil i dočasné NULL. Pro skutečné změny uzavřít
   a otevřít intervaly [od, do) ve stejném okamžiku. Opakování bez změny
   nesmí vytvořit duplicity. Uchovat UTC i místní čas Europe/Prague.
4. Odvodit dosažitelnost z každého zdroje přes průchozí potrubí a otevřená
   šoupata pro měřidla, manometry, hydranty i úseky. Odpojení, více zdrojů
   a neúplnou kresbu hlásit samostatně. Při nejasnosti nepřepsat ověřenou
   historii odhadem. Ověřit i přepočet po změnách hran a vazeb měřidel.

### Regresní scénář z prosince 2026

Časy jsou místní. Hranice 27, 33 a 95 byly modelované podle přepojení.
Před použitím jako historie armatur potvrdit skutečné polohy a časy.

| Účinnost | Očekávaný výsledek |
| --- | --- |
| 23. 12. 11:00, hranice 27 | A, B, Bk a CS_V2 přecházejí z DP na HE. |
| 25. 12. 10:30, hranice 33 | L2–L3 mizí z DP. HE je eviduje až od 26. 12. 20:15. Mezeru prověřit. |
| 27. 12. 12:15, hranice 95 | L4 a L7 přecházejí na HE. V součtu DP zůstávají E_V1 a F_V1. |
| 28. 12. 11:40, 26 zavřeno, 300 otevřeno | Provozní rozvody A, B a Bk přecházejí z HE na GR přes B0_V1. CS_V2 a požární rozvod B s B_M1 zůstávají na HE. |

Podle provozovatele je za hlavním uzávěrem v B T-kus. Požární odbočka
s B_M1 zůstala otevřená. Na druhé odbočce je uzávěr před B0_V2 zavřený.
Záložní přívod B0_V1 napájí provozní rozvod. Propoj z něj do požárního
rozvodu je zavřený. A_V1 má přívod výhradně přes B0_V1 nebo B0_V2.
Dokreslit rozdělení včetně armatur a B_M1. Tlak B_M1 po změně vypovídá
o HE, nelze ho použít pro GR ani přímo pro DP.

Pro součet převedené skupiny použít A_V1, B_V1 až B_V5 a Bk_V1 až Bk_V2
právě jednou. B0_V1 a B0_V2 porovnávat samostatně jako meziměření.
Zachovat starší intervaly, kdy byl B0_V1 ve stávající historii členem GR.
Při kontrole malých průtoků zohlednit rozlišení, zpoždění odečtů, montážní
polohu a rozsah měřidel. Rozdíl meziměření sám nedokazuje únik.

### Navazující diagnostika

Porovnávat DP, DV, HE a GR ve shodných hodinách před změnou a po ní
s dobově platnými součty. Ověřit dostupnost a polohu manometrů, tlakové
rozdíly, neproměřené požární odbočky a možné přetoky. Rozlišit přesun
rozdílu mezi větvemi od změny jejich společné bilance. Na mapě zvýraznit
podezřelé úseky i nejistotu. Umožnit simulaci poloh bez zápisu do živé
sítě, včetně odpojených objektů a propojení zdrojů. Samotná dosažitelnost
neověřuje tlak ani kapacitu požárního rozvodu.

## Zjištění

- Denní report přebírá členy větví z `monitoring.historie_vetvi_scvk` přes
  `load_branch_day_overview`. V současnosti je členství zároveň pokynem pro
  zahrnutí měřidla do výpočtu spotřeby; tabulka nemá roli ani vztah k rodiči.
- K 2026-11-13 má A_V1 otevřené členství ve větvi SCVK_DP od 2026-10-06
  14:10 pražského času. Podle provozní informace uživatele je A_V1 hlavní
  měřidlo objektu A a A_V2, A_V3 a další jsou za ním. Jejich současné
  nezahrnutí do výpočtu brání dvojímu započtení.
- B1_V1 podle uživatele nepatří k žádné větvi. SCVK_S1 je nový páteřní zdroj
  pro jeden objekt, bez podružných vodoměrů. Jeho evidence a případný report
  potřebují vlastní konfiguraci; nevytvářet vazbu na stávající čtyři větve.
- `scripts/backfill_historie_vetvi_scvk.py` maže a znovu vytváří řádky se
  zdrojem `historie_vetve_migration`. Žádné ručně doplněné údaje se nesmějí
  spoléhat na zachování těchto konkrétních řádků při obnově.

## Navržený význam údajů

Příslušnost k větvi, fyzická role a započtení do součtu jsou nezávislé údaje
s časovou platností. Fyzická role může být `hlavni_objektovy`, `podruzny`,
`koncovy`, `kontrolni` nebo `nezjisteno`; jejich přesný slovník se ověří při
implementaci. Vazba na nadřazený vodoměr je volitelná a časově vymezena.
Samostatný explicitní příznak `zahrnout_do_souctu` určuje výpočet reportu.
Ze samotné role nesmí výpočet tento příznak odvozovat.

Příklad pro období potvrzené provozovatelem:

| Vodoměr | Vztah | Zahrnout do součtu větve |
| --- | --- | --- |
| A_V1 | hlavní vodoměr objektu A | ano |
| A_V2, A_V3 a další potvrzené podružné | za A_V1 | ne |

Účelem je, aby agent viděl všechny doložené souvislosti, zatímco denní report
započítá buď hlavní měřidlo, nebo souhrn jeho podružných měřidel, pokud je
takové řešení výslovně zavedeno. Chybějící data podružného měřidla sama o
sobě nesmí vyvolat přechod na jiné pravidlo součtu. Výpočty fakturačního
měřidla větve jsou samostatné.

## Migrační postup před nasazením

1. Ověřit všechny čtenáře a zapisovače historie, zejména obnovovací skript,
   denní a periodické reporty, dashboard a predikční alert. Při obnově
   zachovat intervaly, jejich vazby na operace i pravidla započtení.
2. Připravit aditivní migraci a její zpětné ověření. Stávající historická
   členství musí zůstat v součtu přesně jako před změnou. Neznámou fyzickou
   roli neodvozovat automaticky. Nová členství musí mít explicitní schválené
   pravidlo započtení a historii platnosti.
3. Upravit všechny výpočtové čtenáře tak, aby filtrovali pouze členy určené
   pro součet; agent čte celou topologii. Prohlédnout i související pravidla
   oprávnění a výstupy API. Před zapsáním nezapočítávaných řádků do současné
   historie musí být nasazené a ověřené všechny výpočtové čtečky.
4. Ověřit překryvy časů, jednoznačnost pravidla součtu, chybějícího rodiče,
   cykly ve vztazích, překryv započítaného rodiče a potomka, přepojení a
   hranice platnosti. Chybné či neznámé stavy zobrazit; nevymýšlet topologii
   podle názvů měřidel.
5. Provést stínové porovnání starých a nových součtů pro reprezentativní dny,
   včetně přepojení, a ověřit zálohu a návratový postup před migrací.

## Údaje k doplnění

- Platnost a úplný ověřený seznam podružných měřidel za A_V1; včetně období,
  kdy docházelo ke změnám. Zatím je od uživatele potvrzen vztah A_V2 a A_V3,
  nikoli historické datum začátku ani úplný seznam.
- Způsob evidence SCVK_S1 a toho, zda má být samostatnou větví s vlastním
  limitem/reportem; B1_V1 zatím ponechat bez přiřazení.
- Potvrzení výpočtových čtenářů a toho, zda evidence nadřazeného měřidla má
  zůstat nezávislá na pravidle reportu i v případě změn během dne.

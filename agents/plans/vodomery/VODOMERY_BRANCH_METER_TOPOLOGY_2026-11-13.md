# Příslušnost, topologie a započtení vodoměrů

Datum: 2026-11-13  
Stav: odloženo na samostatnou budoucí úpravu; evidence v backlogu VOD-BRANCH-DB-001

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
   denní a periodické reporty, dashboard a predikční alert. Navrhnout, zda
   vlastní časová topologie bude rozšířením historie či samostatnou tabulkou
   navázanou stabilní identitou; rozhoduje zachování dat při obnově.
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

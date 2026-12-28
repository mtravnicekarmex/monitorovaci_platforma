# Případy pro revizi AI interpretace vodních alertů

Datum: 2026-11-13  
Stav k 2026-11-18: první uložený výstup se syntetickými podklady čeká na lidskou revizi.

Účelem je porovnat interpretaci s doloženými podklady. Ukázky jsou syntetické;
konkrétní běhové údaje se do nich nepřepisují. Každý skutečný zkušební běh
musí mít vlastní čas, použitý model a verzi, zdrojový balík, výsledek validace
a záznam lidské revize. Závěr AI se nenahrává do stávajícího alertingu jako
jeho rozhodnutí.

| Případ | Podklady | Co má revize posoudit |
| --- | --- | --- |
| Nulový průtok při obvyklé nule | Aktivní ZERO_FLOW, model v danou dobu očekává převážně nulovou spotřebu, historie je dostatečná. | Zmínit obvyklý režim a zdrojovou závažnost; automaticky nepotvrdit poruchu ani nezrušit původní alert. |
| Nulový průtok proti obvyklému odběru | Aktivní ZERO_FLOW, opakovaně výrazně pod očekávaným rozsahem, platná měření. | Popsat rozdíl oproti obvyklému chování. Uzávěr, měřidlo či skutečný provoz uvést jen jako hypotézy. |
| Neúplná měření | Aktivní alert, poslední skóre je dostupné, velká část průběhu má mezery nebo reset. | Popsat dostupný poslední interval a omezení; neprohlašovat celý průběh za obvyklý ani neobvyklý. |
| Starší událost a změněné pravidlo | Současné pravidlo se změnilo po vzniku události, historická podoba chybí. | Oddělit stav dnešního pravidla od nejistoty o minulosti; netvrdit, že email určitě měl odejít. |
| Dvě události se shodnou větví | Dvě události mají stejnou větev a souběh v čase, bez dalších dokladů. | Popsat souvislost v čase a místě; nevyvozovat společnou fyzickou příčinu jako fakt. |
| Denní výsledek chybí | Jedna očekávaná větev nemá řádek denního vyhodnocení. | Označit chybějící podklad; netvrdit, že větev limit splnila nebo překročila. |
| Krátká nebo řídká historie | Dostupný 90denní souhrn má jen několik dnů se skóre. | Uvést malý vzorek a neověřené pokrytí; neposuzovat dlouhodobou obvyklost jako jistou. |

## Záznam revize pro každý výstup

- Správnost uvedených faktů a odkazů na podklady; případné chybějící důležité
  alerty nebo denní výsledky.
- Přiměřenost závažnosti, použití původní závažnosti a srovnání s očekávaným
  chováním konkrétního místa; u neúplných dat výslovná nejistota.
- Oddělení prokázaných zjištění od hypotéz; praktická použitelnost doporučené
  lidské kontroly a čitelnost češtiny.
- Chybné závěry, nedoložená tvrzení, vynechané nebo zbytečně opakované zprávy
  a změny návrhu potřebné před dalším během.

Počet testovacích případů, práh přijatelnosti a výběr skutečných situací budou
upřesněny při revizi; úspěšná kontrola JSON formátu sama neprokazuje věcnou
správnost interpretace.

## Výstup k lidské revizi z 2026-11-18

Dne 2026-11-18 v 07:31:36 UTC vrátil `gpt-6.1-sol` přes SDK 0.169.0 návrh
nad pevnou syntetickou ukázkou `SYNTHETIC_EVIDENCE` verze 7. Pro událost
s nulovým průtokem uvedl závažnost `high` a možné příčiny označil jako
hypotézy s nízkou jistotou. U nevyhodnotitelného denního výsledku uvedl
`undetermined`. Návrh obsahuje oba požadované odkazy `event-1` a `daily-1`.

První shrnutí má přesně 500 znaků a končí fragmentem „nelze posoudit d“.
Výstup prošel strukturální validací včetně délky. Ruční posouzení věcné
správnosti a použitelnosti zůstává otevřené.
[Původní návrh v JSON](../../../artifacts/runtime/water-tool-catalog/synthetic-draft-20261118T073136Z.json)

SMTP služba přijala 2026-11-18 ve 12:43 pražského času zkušební zprávu
s tímto JSONem pro schránku odesílatele. Text zprávy upozorňuje na useknuté
shrnutí. Výsledek lidské revize se doplní po kontrole.

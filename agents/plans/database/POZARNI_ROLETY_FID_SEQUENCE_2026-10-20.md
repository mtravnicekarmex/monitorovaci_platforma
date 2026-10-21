# Sekvence pro fid požárních rolet

Stav: provedeno 2026-10-20 v `PGDATABASE`.

## Výchozí stav a vzor

Čtecí kontrola 36 běžných tabulek `evidence` se sloupcem `fid` našla 32 tabulek s výchozím `nextval` a čtyři bez něj. Bez defaultu byly `POŽÁRNÍ ROLETY` a tři externě převzaté prostorové tabulky `plynovod`, `plynovod GASNET` a `vodovod SČVK`. Sekvence ostatních tabulek nejsou všechny stejně svázány přes `OWNED BY`; tato změna se týká pouze požárních rolet.

`evidence."POŽÁRNÍ ROLETY".fid` měl `bigint NOT NULL` a fyzický PK, ale žádný default, identitu ani sekvenci. Tabulka měla jeden řádek s nejvyšším `fid = 1`. Nejbližší provozní vzor `evidence."RYCHLOBĚŽNÉ ROLETY"` používá `bigint` sekvenci `rychlobezne_rolety_fid_seq` s krokem 1, minimem 1, maximem `bigint`, cache 1, bez cyklování, bez samostatných grantů a bez vazby `OWNED BY`.

## Provedení

`scripts/database/add_pozarni_rolety_fid_sequence.py` ověřuje identitu databáze, vlastnictví a definici tabulky, fyzický PK, nepřítomnost původního defaultu a kolize názvu sekvence i vlastnosti vzorové sekvence. Při zkoušce a nasazení zamkne tabulku, znovu zjistí nejvyšší `fid`, vytvoří `evidence.pozarni_rolety_fid_seq` se startem `max(fid)+1` a nastaví `nextval` default. Nikdy nemění stávající `fid` ani PK. Má čtecí `preflight` a `verify`, transakční `rehearse` s rollbackem a potvrzený `apply`.

Preflight, transakční zkouška i následný preflight potvrzující rollback prošly. Před ostrým zápisem vznikla čerstvá PGDATABASE záloha se dvěma ověřenými kopiemi (`dual_verified`, 357 403 482 bajtů; existující štítek účelu `before_evidence_type_change`). Apply a nezávislé nové čtení potvrdily jednu zachovanou položku, default odkazující na novou sekvenci, start sekvence na 2 a dosud nevyužitou sekvenci. SQLAlchemy model `PozarniRolety` byl sladěn, databázová mapa obnovena z katalogů. API live/ready a dashboard health prošly.

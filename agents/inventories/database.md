# Mapa databáze PostgreSQL

Databáze: `ARMEX`. Stav katalogu: `2026-11-27T11:44:26.664577+00:00` (UTC). PostgreSQL: `18.2`.

Tento dokument je čtecí inventář databázových objektů v jednom konzistentním snímku (`REPEATABLE READ`, `READ ONLY`). Zahrnuje aplikační schémata i objekty instalovaných rozšíření; systémové katalogy `pg_catalog`, `information_schema`, dočasná a TOAST schémata jsou mimo rozsah. Není to záloha ani důkaz obsahu dat či úplnosti práv.

Pro ochranu provozních údajů nejsou uvedena těla funkcí, SQL pohledů, výrazy výchozích hodnot, podmínky CHECK/policy/indexů, možnosti zahraničních serverů ani hodnoty z `.env`. SQL definice mají zkrácený SHA-256 otisk; u funkcí jde o otisk katalogových polí zdroje/entrypointu, nikoli celé DDL. Úplné DDL a data patří do ověřované zálohy PGDATABASE.

Zdroj: přímý PostgreSQL katalog přes `scripts/database/export_pgdatabase_map.py`; žádné aplikací vytvářené objekty, migrace ani zápisy do databáze se nespouštěly.
Část PostgreSQL obnoví `python scripts/database/export_pgdatabase_map.py --replace`. Část MSSQL obnoví `python scripts/database/export_mssqldatabase_map.py --replace-section`.

## Souhrn

| Objekt | Počet |
| --- | --- |
| schémata | 8 |
| běžné tabulky | 125 |
| partitioned tabulky | 0 |
| foreign tables | 5 |
| views | 34 |
| materialized views | 0 |
| sekvence | 114 |
| sloupce | 2210 |
| constraints | 1163 |
| indexy | 351 |
| triggery (uživatelské / interní) | 98 / 432 |
| funkce/procedury/agregáty | 826 |
| typy/enum/domény | 7 |
| RLS policies | 0 |
| custom rules | 3 |
| event triggers | 0 |
| rozšíření | 3 |
| foreign servers | 1 |
| publikace | 0 |

### Schémata

| Schéma | Vlastník | Tabulky | Foreign | Views | Matviews | Sekvence | Funkce |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `dashboard` | `tra` | 2 | 0 | 0 | 0 | 0 | 0 |
| `dbo` | `tra` | 6 | 0 | 2 | 0 | 3 | 0 |
| `evidence` | `tra` | 49 | 0 | 24 | 0 | 55 | 46 |
| `monitoring` | `tra` | 63 | 0 | 4 | 0 | 52 | 0 |
| `mssql` | `postadmin` | 0 | 5 | 0 | 0 | 0 | 4 |
| `postgis` | `postadmin` | 1 | 0 | 2 | 0 | 0 | 776 |
| `revize` | `tra` | 2 | 0 | 2 | 0 | 2 | 0 |
| `web_search` | `tra` | 2 | 0 | 0 | 0 | 2 | 0 |

### Vazby mezi schématy

| Druh | Ze schématu | Do schématu | Počet |
| --- | --- | --- | --- |
| `FK` | `monitoring` | `evidence` | 5 |
| `view` | `evidence` | `monitoring` | 4 |
| `view` | `evidence` | `mssql` | 4 |
| `view` | `evidence` | `revize` | 15 |
| `view` | `monitoring` | `mssql` | 1 |
| `view` | `revize` | `evidence` | 18 |

### Rozšíření

| Rozšíření | Verze | Schéma |
| --- | --- | --- |
| `ogr_fdw` | `1.1` | `mssql` |
| `plpgsql` | `1.0` | `pg_catalog` |
| `postgis` | `3.6.1` | `postgis` |

### Foreign servers

| Server | FDW | Vlastník |
| --- | --- | --- |
| `mssql_server` | `ogr_fdw` | `postadmin` |

### Přehled pohledů

| Pohled | Závislé relace | SQL SHA-256 |
| --- | --- | --- |
| `dbo.posledni_mereni_scvk` | `dbo.Mereni_vodomery_SCVK` | `0769a53b41cefe92` |
| `dbo.posledni_stavy_mesic` | `dbo.Mereni_vodomery_SCVK` | `71f38c23eea0d00b` |
| `evidence.v_DVEŘE` | `evidence.DVEŘE`, `revize.v_aktualni_revize` | `98743a800b284b98` |
| `evidence.v_HASÍCÍ PŘÍSTROJE` | `evidence.HASÍCÍ PŘÍSTROJE`, `revize.v_aktualni_revize` | `bcce39121e71fd3b` |
| `evidence.v_HROMOSVODY` | `evidence.HROMOSVODY`, `revize.v_aktualni_revize` | `4423c20186d4f113` |
| `evidence.v_HYDRANTY` | `evidence.HYDRANTY`, `revize.v_aktualni_revize` | `0312cce79774ad16` |
| `evidence.v_KALORIMETRY` | `evidence.topeni_uzly`, `monitoring.posledni_mereni_kalorimetry`, `mssql.Zarizeni_kalorimetry` | `8df5c235e2d3feff` |
| `evidence.v_KLIMATIZACE` | `evidence.KLIMATIZACE`, `revize.v_aktualni_revize` | `90b152b20426dbbf` |
| `evidence.v_MANOMETRY` | `evidence.vodovodni_uzly`, `monitoring.posledni_mereni_manometry`, `mssql.Zarizeni_manometry` | `e11176ba3ad65669` |
| `evidence.v_PATRA_GEOMETRY` | `evidence.MÍSTNOSTI`, `evidence.PATRA` | `59b0ac81346e49e4` |
| `evidence.v_PLYNOMĚRY` | `evidence.plynovodni_uzly`, `monitoring.posledni_mereni_plynomery`, `mssql.Zarizeni_plynomery` | `e23e20a85e170080` |
| `evidence.v_PLYNOVÁ ZAŘÍZENÍ` | `evidence.PLYNOVÁ ZAŘÍZENÍ`, `revize.v_aktualni_revize` | `0f0e7575f23a0f72` |
| `evidence.v_POŽÁRNÍ ROLETY` | `evidence.POŽÁRNÍ ROLETY`, `revize.v_aktualni_revize` | `1f3f997a887b91a1` |
| `evidence.v_RYCHLOBĚŽNÉ ROLETY` | `evidence.RYCHLOBĚŽNÉ ROLETY`, `revize.v_aktualni_revize` | `f9539b773adcb751` |
| `evidence.v_SEKČNÍ VRATA` | `evidence.SEKČNÍ VRATA`, `revize.v_aktualni_revize` | `f8f45312ad4b0dce` |
| `evidence.v_SPALINOVÉ CESTY` | `evidence.SPALINOVÉ CESTY`, `revize.v_aktualni_revize` | `5313aa65d54b534f` |
| `evidence.v_TLAKOVÉ NÁDOBY` | `evidence.TLAKOVÉ NÁDOBY`, `revize.v_aktualni_revize` | `6b964ed02b99da6f` |
| `evidence.v_VODOMĚRY` | `evidence.vodovodni_uzly`, `monitoring.posledni_mereni_vodomery`, `mssql.Zarizeni_vodomery` | `cdfceb88ed012040` |
| `evidence.v_VZT` | `evidence.VZT`, `revize.v_aktualni_revize` | `80131087e645937d` |
| `evidence.v_VÝTAHY` | `evidence.VÝTAHY`, `revize.v_aktualni_revize` | `49937d8145a529d9` |
| `evidence.v_ZDVIHACÍ PLOŠINY` | `evidence.ZDVIHACÍ PLOŠINY`, `revize.v_aktualni_revize` | `d2a3d766e18ffcc3` |
| `evidence.v_ZÁVORY` | `evidence.ZÁVORY`, `revize.v_aktualni_revize` | `e2ba66585df500f6` |
| `evidence.v_bojlery_s_privodem_vody` | `evidence.BOJLERY`, `evidence.vodovodni_potrubi`, `evidence.vodovodni_uzly` | `a5fe1872aea1102d` |
| `evidence.v_hrany_vodovodni_site` | `evidence.v_bojlery_s_privodem_vody`, `evidence.vodovodni_potrubi` | `1b29fd15826a4a9b` |
| `evidence.v_kontrola_topeni_potrubi` | `evidence.topeni_potrubi`, `evidence.topeni_uzly` | `cb48e42af82c05ef` |
| `evidence.v_pripojeni_vzt_a_bojleru` | `evidence.BOJLERY`, `evidence.VZT`, `evidence.topeni_uzly` | `5abc3e387a571578` |
| `monitoring.posledni_mereni_kalorimetry` | `monitoring.Mereni_kalorimetry_vse` | `b0c616d79a5bb1a1` |
| `monitoring.posledni_mereni_manometry` | `monitoring.Mereni_manometry_vse`, `mssql.Zarizeni_manometry` | `06d854a2efc2e8ad` |
| `monitoring.posledni_mereni_plynomery` | `monitoring.Mereni_plynomery_vse` | `49b5e769a9ec090e` |
| `monitoring.posledni_mereni_vodomery` | `monitoring.Mereni_vodomery_vse` | `d79dd00605ba5954` |
| `postgis.geography_columns` | — | `ed8cb0641edebc89` |
| `postgis.geometry_columns` | — | `eeaa81cb3f4447f1` |
| `revize.v_aktualni_revize` | `revize.revize`, `revize.revize_zarizeni` | `ed795491f43eb1ac` |
| `revize.v_mapa_terminy_zarizeni` | `evidence.v_DVEŘE`, `evidence.v_HASÍCÍ PŘÍSTROJE`, `evidence.v_HROMOSVODY`, `evidence.v_HYDRANTY`, `evidence.v_KALORIMETRY`, `evidence.v_KLIMATIZACE`, `evidence.v_PLYNOMĚRY`, `evidence.v_PLYNOVÁ ZAŘÍZENÍ`, `evidence.v_POŽÁRNÍ ROLETY`, `evidence.v_RYCHLOBĚŽNÉ ROLETY`, `evidence.v_SEKČNÍ VRATA`, `evidence.v_SPALINOVÉ CESTY`, `evidence.v_TLAKOVÉ NÁDOBY`, `evidence.v_VODOMĚRY`, `evidence.v_VZT`, `evidence.v_VÝTAHY`, `evidence.v_ZDVIHACÍ PLOŠINY`, `evidence.v_ZÁVORY` | `6ed7ca13d692d988` |

### Aplikační funkce bez správy rozšíření

| Signatura | Druh | Jazyk | SECURITY DEFINER |
| --- | --- | --- | --- |
| `evidence.check_vodomer_node_typ()` | function | `plpgsql` | False |
| `evidence.check_zdroje_tepla_zarizeni()` | function | `plpgsql` | False |
| `evidence.chladivo_konce(p evidence.chladivove_potrubi)` | function | `sql` | False |
| `evidence.chladivo_vysledky(okruh text)` | function | `sql` | False |
| `evidence.kod_mistnosti(b text, r text)` | function | `sql` | False |
| `evidence.prepocet_chladiva(okruh text)` | function | `plpgsql` | False |
| `evidence.propagate_racky_location_to_mar_cpu_prevodniky()` | function | `plpgsql` | False |
| `evidence.propagate_racky_location_to_opticke_vany()` | function | `plpgsql` | False |
| `evidence.propagate_racky_location_to_switche()` | function | `plpgsql` | False |
| `evidence.recompute_hydranty()` | function | `plpgsql` | False |
| `evidence.recompute_network()` | function | `plpgsql` | False |
| `evidence.recompute_network_plyn()` | function | `plpgsql` | False |
| `evidence.recompute_plynova_zarizeni_bez_plynu()` | function | `plpgsql` | False |
| `evidence.recompute_topeni_network()` | function | `plpgsql` | False |
| `evidence.refresh_hydranty_bez_vody()` | function | `plpgsql` | False |
| `evidence.refresh_stav_tuv()` | function | `plpgsql` | False |
| `evidence.set_nodes_plynovodni_potrubi()` | function | `plpgsql` | False |
| `evidence.set_nodes_vodovodni_potrubi()` | function | `plpgsql` | False |
| `evidence.sync_mar_cpu_prevodniky_location_from_rack()` | function | `plpgsql` | False |
| `evidence.sync_opticke_vany_location_from_rack()` | function | `plpgsql` | False |
| `evidence.sync_switche_location_from_rack()` | function | `plpgsql` | False |
| `evidence.sync_vodomer_geom_from_node()` | function | `plpgsql` | False |
| `evidence.trg_check_hydrant_node()` | function | `plpgsql` | False |
| `evidence.trg_chladivo_odvozene()` | function | `plpgsql` | False |
| `evidence.trg_chladivo_prepocet()` | function | `plpgsql` | False |
| `evidence.trg_dopln_mistnost_id()` | function | `plpgsql` | False |
| `evidence.trg_fill_bojler()` | function | `plpgsql` | False |
| `evidence.trg_fill_radiatory()` | function | `plpgsql` | False |
| `evidence.trg_fill_topeni_potrubi()` | function | `plpgsql` | False |
| `evidence.trg_fill_vzt()` | function | `plpgsql` | False |
| `evidence.trg_prazdne_umisteni_na_null()` | function | `plpgsql` | False |
| `evidence.trg_prejmenuj_mistnost_plosiny()` | function | `plpgsql` | False |
| `evidence.trg_prirad_cekajici_umisteni()` | function | `plpgsql` | False |
| `evidence.trg_recompute_network()` | function | `plpgsql` | False |
| `evidence.trg_recompute_network_plyn()` | function | `plpgsql` | False |
| `evidence.trg_recompute_plynova_zarizeni_from_uzly()` | function | `plpgsql` | False |
| `evidence.trg_recompute_plynova_zarizeni_from_zarizeni()` | function | `plpgsql` | False |
| `evidence.trg_recompute_topeni_from_bojlery()` | function | `plpgsql` | False |
| `evidence.trg_recompute_topeni_network()` | function | `plpgsql` | False |
| `evidence.trg_refresh_topeni_potrubi_from_uzly()` | function | `plpgsql` | False |
| `evidence.trg_update_topeni_potrubi_otevreno_from_uzly()` | function | `plpgsql` | False |
| `evidence.trg_validate_hydrant_node_type()` | function | `plpgsql` | False |
| `evidence.trg_voda_bojlery()` | function | `plpgsql` | False |
| `evidence.trg_vzt_over_pripojky_vzduchu()` | function | `plpgsql` | False |
| `evidence.trg_vzt_over_zmenu_typu_uzlu()` | function | `plpgsql` | False |
| `evidence.trg_zamkni_parovani_mistnosti()` | function | `plpgsql` | False |

### Uživatelské triggery

| Relace | Trigger | Funkce | Režim |
| --- | --- | --- | --- |
| `evidence.BOJLERY` | `prazdne_umisteni_na_null` | `evidence.trg_prazdne_umisteni_na_null` | `O` |
| `evidence.BOJLERY` | `trg_bojlery_delete` | `evidence.trg_recompute_topeni_from_bojlery` | `O` |
| `evidence.BOJLERY` | `trg_bojlery_insert` | `evidence.trg_recompute_topeni_from_bojlery` | `O` |
| `evidence.BOJLERY` | `trg_bojlery_update` | `evidence.trg_recompute_topeni_from_bojlery` | `O` |
| `evidence.BOJLERY` | `trg_fill_bojler` | `evidence.trg_fill_bojler` | `O` |
| `evidence.BOJLERY` | `trg_voda_bojlery_delete` | `evidence.trg_voda_bojlery` | `O` |
| `evidence.BOJLERY` | `trg_voda_bojlery_insert` | `evidence.trg_voda_bojlery` | `O` |
| `evidence.BOJLERY` | `trg_voda_bojlery_update` | `evidence.trg_voda_bojlery` | `O` |
| `evidence.CHLADIVOVE_OKRUHY` | `chladivo_odvozene` | `evidence.trg_chladivo_odvozene` | `O` |
| `evidence.DVEŘE` | `prazdne_umisteni_na_null` | `evidence.trg_prazdne_umisteni_na_null` | `O` |
| `evidence.ELEKTRICKÉ KOTLE` | `trg_recompute_topeni_from_elektricke_kotle` | `evidence.trg_recompute_topeni_network` | `O` |
| `evidence.ELEKTRICKÉ KOTLE` | `umisteni_dopln_mistnost_id` | `evidence.trg_dopln_mistnost_id` | `O` |
| `evidence.ELEKTRICKÉ KOTLE` | `umisteni_zamkni_parovani` | `evidence.trg_zamkni_parovani_mistnosti` | `O` |
| `evidence.HASÍCÍ PŘÍSTROJE` | `prazdne_umisteni_na_null` | `evidence.trg_prazdne_umisteni_na_null` | `O` |
| `evidence.HYDRANTY` | `trg_check_hydrant_node` | `evidence.trg_check_hydrant_node` | `O` |
| `evidence.HYDRANTY` | `umisteni_dopln_mistnost_id` | `evidence.trg_dopln_mistnost_id` | `O` |
| `evidence.HYDRANTY` | `umisteni_zamkni_parovani` | `evidence.trg_zamkni_parovani_mistnosti` | `O` |
| `evidence.KLIMATIZACE` | `chladivo_delete` | `evidence.trg_chladivo_prepocet` | `O` |
| `evidence.KLIMATIZACE` | `chladivo_insert` | `evidence.trg_chladivo_prepocet` | `O` |
| `evidence.KLIMATIZACE` | `chladivo_odvozene` | `evidence.trg_chladivo_odvozene` | `O` |
| `evidence.KLIMATIZACE` | `chladivo_update` | `evidence.trg_chladivo_prepocet` | `O` |
| `evidence.KLIMATIZACE` | `prazdne_umisteni_na_null` | `evidence.trg_prazdne_umisteni_na_null` | `O` |
| `evidence.MAR CPU a převodníky` | `trg_mar_cpu_prevodniky_sync_location_from_rack` | `evidence.sync_mar_cpu_prevodniky_location_from_rack` | `O` |
| `evidence.MAR SKŘÍNĚ` | `prazdne_umisteni_na_null` | `evidence.trg_prazdne_umisteni_na_null` | `O` |
| `evidence.MÍSTNOSTI` | `mistnosti_prirad_cekajici` | `evidence.trg_prirad_cekajici_umisteni` | `O` |
| `evidence.MÍSTNOSTI` | `mistnosti_zamkni_parovani` | `evidence.trg_zamkni_parovani_mistnosti` | `O` |
| `evidence.MÍSTNOSTI` | `prazdne_umisteni_na_null` | `evidence.trg_prazdne_umisteni_na_null` | `O` |
| `evidence.MÍSTNOSTI` | `prejmenuj_mistnost_plosiny` | `evidence.trg_prejmenuj_mistnost_plosiny` | `O` |
| `evidence.OPTICKÉ VANY` | `trg_opticke_vany_sync_location_from_rack` | `evidence.sync_opticke_vany_location_from_rack` | `O` |
| `evidence.PLYNOVÁ ZAŘÍZENÍ` | `prazdne_umisteni_na_null` | `evidence.trg_prazdne_umisteni_na_null` | `O` |
| `evidence.PLYNOVÁ ZAŘÍZENÍ` | `trg_recompute_plynova_zarizeni_from_zarizeni` | `evidence.trg_recompute_plynova_zarizeni_from_zarizeni` | `O` |
| `evidence.PLYNOVÁ ZAŘÍZENÍ` | `trg_recompute_topeni_from_plynova_zarizeni` | `evidence.trg_recompute_topeni_network` | `O` |
| `evidence.POSUVNÉ DVEŘE` | `prazdne_umisteni_na_null` | `evidence.trg_prazdne_umisteni_na_null` | `O` |
| `evidence.POŽÁRNÍ ROLETY` | `prazdne_umisteni_na_null` | `evidence.trg_prazdne_umisteni_na_null` | `O` |
| `evidence.RACKY` | `trg_racky_propagate_mar_cpu_prevodniky_location` | `evidence.propagate_racky_location_to_mar_cpu_prevodniky` | `O` |
| `evidence.RACKY` | `trg_racky_propagate_opticke_vany_location` | `evidence.propagate_racky_location_to_opticke_vany` | `O` |
| `evidence.RACKY` | `trg_racky_propagate_switche_location` | `evidence.propagate_racky_location_to_switche` | `O` |
| `evidence.RACKY` | `umisteni_dopln_mistnost_id` | `evidence.trg_dopln_mistnost_id` | `O` |
| `evidence.RACKY` | `umisteni_zamkni_parovani` | `evidence.trg_zamkni_parovani_mistnosti` | `O` |
| `evidence.RADIÁTORY` | `prazdne_umisteni_na_null` | `evidence.trg_prazdne_umisteni_na_null` | `O` |
| `evidence.RADIÁTORY` | `trg_fill_radiatory` | `evidence.trg_fill_radiatory` | `O` |
| `evidence.RADIÁTORY` | `trg_recompute_topeni_from_radiatory` | `evidence.trg_recompute_topeni_network` | `O` |
| `evidence.ROZVODOVÉ SKŘÍNĚ` | `prazdne_umisteni_na_null` | `evidence.trg_prazdne_umisteni_na_null` | `O` |
| `evidence.RYCHLOBĚŽNÉ ROLETY` | `prazdne_umisteni_na_null` | `evidence.trg_prazdne_umisteni_na_null` | `O` |
| `evidence.SEKČNÍ VRATA` | `prazdne_umisteni_na_null` | `evidence.trg_prazdne_umisteni_na_null` | `O` |
| `evidence.SPALINOVÉ CESTY` | `prazdne_umisteni_na_null` | `evidence.trg_prazdne_umisteni_na_null` | `O` |
| `evidence.SWITCHE` | `trg_switche_sync_location_from_rack` | `evidence.sync_switche_location_from_rack` | `O` |
| `evidence.TLAKOVÉ NÁDOBY` | `prazdne_umisteni_na_null` | `evidence.trg_prazdne_umisteni_na_null` | `O` |
| `evidence.TOPNE_OKRUHY` | `trg_recompute_topeni_from_topne_okruhy` | `evidence.trg_recompute_topeni_network` | `O` |
| `evidence.VZT` | `chladivo_delete` | `evidence.trg_chladivo_prepocet` | `O` |
| `evidence.VZT` | `chladivo_insert` | `evidence.trg_chladivo_prepocet` | `O` |
| `evidence.VZT` | `chladivo_odvozene` | `evidence.trg_chladivo_odvozene` | `O` |
| `evidence.VZT` | `chladivo_update` | `evidence.trg_chladivo_prepocet` | `O` |
| `evidence.VZT` | `prazdne_umisteni_na_null` | `evidence.trg_prazdne_umisteni_na_null` | `O` |
| `evidence.VZT` | `trg_fill_vzt` | `evidence.trg_fill_vzt` | `O` |
| `evidence.VZT` | `trg_vzt_delete` | `evidence.trg_recompute_topeni_from_bojlery` | `O` |
| `evidence.VZT` | `trg_vzt_insert` | `evidence.trg_recompute_topeni_from_bojlery` | `O` |
| `evidence.VZT` | `trg_vzt_update` | `evidence.trg_recompute_topeni_from_bojlery` | `O` |
| `evidence.VZT` | `vzt_over_pripojky_vzduchu` | `evidence.trg_vzt_over_pripojky_vzduchu` | `O` |
| `evidence.VZT ROZVODY` | `prazdne_umisteni_na_null` | `evidence.trg_prazdne_umisteni_na_null` | `O` |
| `evidence.ZDROJE_TEPLA` | `trg_recompute_topeni_from_zdroje_tepla` | `evidence.trg_recompute_topeni_network` | `O` |
| `evidence.chladivove_potrubi` | `chladivo_delete` | `evidence.trg_chladivo_prepocet` | `O` |
| `evidence.chladivove_potrubi` | `chladivo_insert` | `evidence.trg_chladivo_prepocet` | `O` |
| `evidence.chladivove_potrubi` | `chladivo_odvozene` | `evidence.trg_chladivo_odvozene` | `O` |
| `evidence.chladivove_potrubi` | `chladivo_update` | `evidence.trg_chladivo_prepocet` | `O` |
| `evidence.chladivove_potrubi` | `umisteni_dopln_mistnost_id` | `evidence.trg_dopln_mistnost_id` | `O` |
| `evidence.chladivove_potrubi` | `umisteni_zamkni_parovani` | `evidence.trg_zamkni_parovani_mistnosti` | `O` |
| `evidence.chladivove_uzly` | `chladivo_delete` | `evidence.trg_chladivo_prepocet` | `O` |
| `evidence.chladivove_uzly` | `chladivo_insert` | `evidence.trg_chladivo_prepocet` | `O` |
| `evidence.chladivove_uzly` | `chladivo_update` | `evidence.trg_chladivo_prepocet` | `O` |
| `evidence.chladivove_uzly` | `umisteni_dopln_mistnost_id` | `evidence.trg_dopln_mistnost_id` | `O` |
| `evidence.chladivove_uzly` | `umisteni_zamkni_parovani` | `evidence.trg_zamkni_parovani_mistnosti` | `O` |
| `evidence.plynovod` | `umisteni_dopln_mistnost_id` | `evidence.trg_dopln_mistnost_id` | `O` |
| `evidence.plynovod` | `umisteni_zamkni_parovani` | `evidence.trg_zamkni_parovani_mistnosti` | `O` |
| `evidence.plynovodni_potrubi` | `set_nodes_plynovodni_potrubi_trg` | `evidence.set_nodes_plynovodni_potrubi` | `O` |
| `evidence.plynovodni_potrubi` | `trg_recompute_network_plyn_potrubi` | `evidence.trg_recompute_network_plyn` | `O` |
| `evidence.plynovodni_potrubi` | `umisteni_dopln_mistnost_id` | `evidence.trg_dopln_mistnost_id` | `O` |
| `evidence.plynovodni_potrubi` | `umisteni_zamkni_parovani` | `evidence.trg_zamkni_parovani_mistnosti` | `O` |
| `evidence.plynovodni_uzly` | `trg_recompute_network_plyn_uzly` | `evidence.trg_recompute_network_plyn` | `O` |
| `evidence.plynovodni_uzly` | `trg_recompute_plynova_zarizeni_from_uzly` | `evidence.trg_recompute_plynova_zarizeni_from_uzly` | `O` |
| `evidence.plynovodni_uzly` | `umisteni_dopln_mistnost_id` | `evidence.trg_dopln_mistnost_id` | `O` |
| `evidence.plynovodni_uzly` | `umisteni_zamkni_parovani` | `evidence.trg_zamkni_parovani_mistnosti` | `O` |
| `evidence.topeni_potrubi` | `trg_fill_topeni_potrubi` | `evidence.trg_fill_topeni_potrubi` | `O` |
| `evidence.topeni_potrubi` | `trg_recompute_topeni_from_topeni_potrubi` | `evidence.trg_recompute_topeni_network` | `O` |
| `evidence.topeni_potrubi` | `umisteni_dopln_mistnost_id` | `evidence.trg_dopln_mistnost_id` | `O` |
| `evidence.topeni_potrubi` | `umisteni_zamkni_parovani` | `evidence.trg_zamkni_parovani_mistnosti` | `O` |
| `evidence.topeni_uzly` | `prazdne_umisteni_na_null` | `evidence.trg_prazdne_umisteni_na_null` | `O` |
| `evidence.topeni_uzly` | `trg_recompute_topeni_from_topeni_uzly` | `evidence.trg_refresh_topeni_potrubi_from_uzly` | `O` |
| `evidence.vodovodni_potrubi` | `trg_recompute_network_potrubi` | `evidence.trg_recompute_network` | `O` |
| `evidence.vodovodni_potrubi` | `trg_set_nodes` | `evidence.set_nodes_vodovodni_potrubi` | `O` |
| `evidence.vodovodni_potrubi` | `umisteni_dopln_mistnost_id` | `evidence.trg_dopln_mistnost_id` | `O` |
| `evidence.vodovodni_potrubi` | `umisteni_zamkni_parovani` | `evidence.trg_zamkni_parovani_mistnosti` | `O` |
| `evidence.vodovodni_uzly` | `trg_recompute_network` | `evidence.trg_recompute_network` | `O` |
| `evidence.vodovodni_uzly` | `trg_validate_hydrant_node_type` | `evidence.trg_validate_hydrant_node_type` | `O` |
| `evidence.vodovodni_uzly` | `umisteni_dopln_mistnost_id` | `evidence.trg_dopln_mistnost_id` | `O` |
| `evidence.vodovodni_uzly` | `umisteni_zamkni_parovani` | `evidence.trg_zamkni_parovani_mistnosti` | `O` |
| `evidence.vzt_rozvody_uzly` | `prazdne_umisteni_na_null` | `evidence.trg_prazdne_umisteni_na_null` | `O` |
| `evidence.vzt_rozvody_uzly` | `vzt_over_zmenu_typu_uzlu` | `evidence.trg_vzt_over_zmenu_typu_uzlu` | `O` |

### Publikace a event triggery

| Publikace | Všechny tabulky | INSERT | UPDATE | DELETE | TRUNCATE |
| --- | --- | --- | --- | --- | --- |
| — | — | — | — | — | — |

| Event trigger | Událost | Režim | Funkce |
| --- | --- | --- | --- |
| — | — | — | — |

## Schéma `dashboard`

### `dashboard.Map_Layers`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `layer_id` | `character varying(100)` | True | — | — | — |
| `title` | `character varying(250)` | True | — | — | — |
| `layer_kind` | `character varying(50)` | True | — | — | `b090403354aa699e` |
| `source_schema` | `character varying(100)` | True | — | — | — |
| `source_table` | `character varying(250)` | True | — | — | — |
| `geometry_column` | `character varying(100)` | True | — | — | `da5c9108389c6d68` |
| `identifier_column` | `character varying(100)` | True | — | — | — |
| `source_srid` | `integer` | True | — | — | `e3aa235a10ec0805` |
| `target_srid` | `integer` | True | — | — | `cd2ed2d000e7d0e9` |
| `property_columns` | `text` | True | — | — | `b31654538091179c` |
| `property_aliases` | `text` | True | — | — | `e283a93999da5fe4` |
| `filter_columns` | `text` | True | — | — | `b31654538091179c` |
| `popup_columns` | `text` | True | — | — | `b31654538091179c` |
| `style` | `text` | True | — | — | `e283a93999da5fe4` |
| `device_section_key` | `character varying(100)` | False | — | — | — |
| `restrict_to_allowed_devices` | `boolean` | True | — | — | `fcbcf165908dd18a` |
| `map_enabled` | `boolean` | True | — | — | `b5bea41b6c623f7c` |
| `default_visible` | `boolean` | True | — | — | `b5bea41b6c623f7c` |
| `is_active` | `boolean` | True | — | — | `b5bea41b6c623f7c` |
| `draw_order` | `integer` | True | — | — | `ad57366865126e55` |
| `created_at` | `timestamp without time zone` | True | — | — | `28a4dae0461e17af` |
| `updated_at` | `timestamp without time zone` | True | — | — | `28a4dae0461e17af` |
| `show_photo` | `boolean` | True | — | — | `fcbcf165908dd18a` |
| `map_label_columns` | `text` | True | — | — | `b31654538091179c` |
| `property_labels` | `text` | True | — | — | `e283a93999da5fe4` |
| `map_context` | `character varying(50)` | True | — | — | `f9f691d21b82e465` |
| `map_labels_default_visible` | `boolean` | True | — | — | `b5bea41b6c623f7c` |
| `document_columns` | `text` | True | — | — | `e283a93999da5fe4` |
| `sync_mistnosti_filters` | `boolean` | True | — | — | `fcbcf165908dd18a` |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `Map_Layers_created_at_not_null` | NOT NULL | `created_at` | — | True | — | `2af743a020ee4a60` |
| `Map_Layers_default_visible_not_null` | NOT NULL | `default_visible` | — | True | — | `634101a54ab41f3c` |
| `Map_Layers_document_columns_not_null` | NOT NULL | `document_columns` | — | True | — | `ca274405bf4da4c3` |
| `Map_Layers_draw_order_not_null` | NOT NULL | `draw_order` | — | True | — | `8f9fcbff2aed6110` |
| `Map_Layers_filter_columns_not_null` | NOT NULL | `filter_columns` | — | True | — | `1b7fcfbfcbdfd964` |
| `Map_Layers_geometry_column_not_null` | NOT NULL | `geometry_column` | — | True | — | `91c293606ff8b4a0` |
| `Map_Layers_identifier_column_not_null` | NOT NULL | `identifier_column` | — | True | — | `c632750543b1c149` |
| `Map_Layers_is_active_not_null` | NOT NULL | `is_active` | — | True | — | `807261921966d6a8` |
| `Map_Layers_layer_id_not_null` | NOT NULL | `layer_id` | — | True | — | `83ba38448d1f9072` |
| `Map_Layers_layer_kind_not_null` | NOT NULL | `layer_kind` | — | True | — | `25fa835340c46af9` |
| `Map_Layers_map_context_not_null` | NOT NULL | `map_context` | — | True | — | `f697e60d83eb5849` |
| `Map_Layers_map_enabled_not_null` | NOT NULL | `map_enabled` | — | True | — | `c96b615ac6e19d33` |
| `Map_Layers_map_label_columns_not_null` | NOT NULL | `map_label_columns` | — | True | — | `a06ef2c45a1a61ba` |
| `Map_Layers_map_labels_default_visible_not_null` | NOT NULL | `map_labels_default_visible` | — | True | — | `6d38c3200939234e` |
| `Map_Layers_pkey` | PK | `layer_id` | — | True | — | `1d575bf9d58f8a4e` |
| `Map_Layers_popup_columns_not_null` | NOT NULL | `popup_columns` | — | True | — | `1da6898b91be6322` |
| `Map_Layers_property_aliases_not_null` | NOT NULL | `property_aliases` | — | True | — | `4f4eda7d0fb8ce79` |
| `Map_Layers_property_columns_not_null` | NOT NULL | `property_columns` | — | True | — | `378df739950b8473` |
| `Map_Layers_property_labels_not_null` | NOT NULL | `property_labels` | — | True | — | `9a67874d081630ea` |
| `Map_Layers_restrict_to_allowed_devices_not_null` | NOT NULL | `restrict_to_allowed_devices` | — | True | — | `044fc0915ebbf3a9` |
| `Map_Layers_show_photo_not_null` | NOT NULL | `show_photo` | — | True | — | `7537d8246b25bbba` |
| `Map_Layers_source_schema_not_null` | NOT NULL | `source_schema` | — | True | — | `1902ba60905a0700` |
| `Map_Layers_source_srid_not_null` | NOT NULL | `source_srid` | — | True | — | `98dea5432d5a8d16` |
| `Map_Layers_source_table_not_null` | NOT NULL | `source_table` | — | True | — | `c0a57412180cb61a` |
| `Map_Layers_style_not_null` | NOT NULL | `style` | — | True | — | `73695311c844710c` |
| `Map_Layers_sync_mistnosti_filters_not_null` | NOT NULL | `sync_mistnosti_filters` | — | True | — | `913856bc3229f28c` |
| `Map_Layers_target_srid_not_null` | NOT NULL | `target_srid` | — | True | — | `1bfe0d6b875233f1` |
| `Map_Layers_title_not_null` | NOT NULL | `title` | — | True | — | `3b2515ee9ed81e84` |
| `Map_Layers_updated_at_not_null` | NOT NULL | `updated_at` | — | True | — | `85acee4d0e8f8bc3` |
| `map_layers_map_context_check` | CHECK | `map_context` | — | True | — | `ece1496e2a91be47` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `Map_Layers_pkey` | `btree` | `layer_id` | True | True | True | — |

### `dashboard.Streamlit_Users`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `uzivatel` | `character varying(100)` | True | — | — | — |
| `email` | `character varying(250)` | False | — | — | — |
| `heslo` | `character varying(255)` | True | — | — | — |
| `seznam_zarizeni` | `text` | True | — | — | — |
| `is_active` | `boolean` | True | — | — | `b5bea41b6c623f7c` |
| `is_admin` | `boolean` | True | — | — | `fcbcf165908dd18a` |
| `created_at` | `timestamp without time zone` | True | — | — | `28a4dae0461e17af` |
| `updated_at` | `timestamp without time zone` | True | — | — | `28a4dae0461e17af` |
| `last_login_at` | `timestamp without time zone` | False | — | — | — |
| `dostupne_sekce` | `text` | False | — | — | — |
| `dostupne_stranky` | `text` | False | — | — | — |
| `token_version` | `integer` | True | — | — | `5feceb66ffc86f38` |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `Streamlit_Users_created_at_not_null` | NOT NULL | `created_at` | — | True | — | `2af743a020ee4a60` |
| `Streamlit_Users_heslo_not_null` | NOT NULL | `heslo` | — | True | — | `fdce010ce4a2d051` |
| `Streamlit_Users_is_active_not_null` | NOT NULL | `is_active` | — | True | — | `807261921966d6a8` |
| `Streamlit_Users_is_admin_not_null` | NOT NULL | `is_admin` | — | True | — | `9e6eef06fcf1a9c9` |
| `Streamlit_Users_pkey` | PK | `uzivatel` | — | True | — | `c3b2d36d293e822b` |
| `Streamlit_Users_seznam_zarizeni_not_null` | NOT NULL | `seznam_zarizeni` | — | True | — | `be3e41a1cb5b3d7b` |
| `Streamlit_Users_token_version_not_null` | NOT NULL | `token_version` | — | True | — | `6fedeb82bd52d4c4` |
| `Streamlit_Users_updated_at_not_null` | NOT NULL | `updated_at` | — | True | — | `85acee4d0e8f8bc3` |
| `Streamlit_Users_uzivatel_not_null` | NOT NULL | `uzivatel` | — | True | — | `1000442e53fad7a3` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `Streamlit_Users_pkey` | `btree` | `uzivatel` | True | True | True | — |

### Typy, enumy a domény

| Název | Druh | Základní typ | Enum hodnoty | Rozšíření |
| --- | --- | --- | --- | --- |
| — | — | — | — | — |

### Funkce, procedury a agregáty

| Signatura | Druh | Vrací | Jazyk | Volatilita | SECURITY DEFINER | Vlastník | Rozšíření | Zdroj SHA-256 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| — | — | — | — | — | — | — | — | — |

## Schéma `dbo`

### `dbo.Alarmy_vodomery_SCVK`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `recid` | `character varying(36)` | True | — | — | — |
| `odberne_misto` | `character varying` | True | — | — | — |
| `seriove_cislo` | `character varying` | True | — | — | — |
| `active` | `boolean` | True | — | — | — |
| `alarm_start` | `timestamp without time zone` | False | — | — | — |
| `alarm_stop` | `timestamp without time zone` | False | — | — | — |
| `type` | `character varying(50)` | False | — | — | — |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `Alarmy_vodomery_SCVK_active_not_null` | NOT NULL | `active` | — | True | — | `cba255f7a1b4249d` |
| `Alarmy_vodomery_SCVK_odberne_misto_not_null` | NOT NULL | `odberne_misto` | — | True | — | `b69e8578ac7eb467` |
| `Alarmy_vodomery_SCVK_pkey` | PK | `recid` | — | True | — | `74d2489920b7b3b9` |
| `Alarmy_vodomery_SCVK_recid_not_null` | NOT NULL | `recid` | — | True | — | `16955ebef6eea53d` |
| `Alarmy_vodomery_SCVK_seriove_cislo_fkey` | FK | `seriove_cislo` | `dbo.Zarizeni_vodomery_SCVK(seriove_cislo)` | True | DELETE NO ACTION; UPDATE NO ACTION | `d3078f00f1a8182b` |
| `Alarmy_vodomery_SCVK_seriove_cislo_not_null` | NOT NULL | `seriove_cislo` | — | True | — | `7ccc8ed73663d4e5` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `Alarmy_vodomery_SCVK_pkey` | `btree` | `recid` | True | True | True | — |

Triggery včetně interních FK triggerů:

| Název | Čas | Událost | Úroveň | Režim | Interní | Funkce | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `RI_ConstraintTrigger_c_17697` | AFTER | INSERT | ROW | `O` | True | `pg_catalog.RI_FKey_check_ins()` | `d57a524e2c460ba0` |
| `RI_ConstraintTrigger_c_17698` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_check_upd()` | `4b5e542e0ccb31d3` |

### `dbo.Mereni_elektromery_BINARY`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `recid` | `bigint` | True | — | — | `d62ded3afd352730` |
| `source_key` | `character varying(100)` | True | — | — | — |
| `sample_index` | `bigint` | True | — | — | — |
| `identifikace` | `character varying(250)` | True | — | — | — |
| `seriove_cislo` | `bigint` | False | — | — | — |
| `date` | `timestamp without time zone` | True | — | — | — |
| `delta` | `double precision` | True | — | — | — |
| `source_file` | `character varying(255)` | True | — | — | — |
| `source_byte_size` | `bigint` | True | — | — | — |
| `source_mtime` | `timestamp without time zone` | False | — | — | — |
| `imported_at` | `timestamp without time zone` | True | — | — | `28a4dae0461e17af` |
| `source_date` | `timestamp without time zone` | False | — | — | — |
| `time_utc` | `timestamp with time zone` | False | — | — | — |
| `time_basis` | `character varying(40)` | False | — | — | — |
| `source_timezone` | `character varying(64)` | False | — | — | — |
| `source_utc_offset_minutes` | `integer` | False | — | — | — |
| `time_fold` | `integer` | False | — | — | — |
| `timestamp_position` | `character varying(20)` | False | — | — | — |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `Mereni_elektromery_BINARY_date_not_null` | NOT NULL | `date` | — | True | — | `4bf4db2f2298b301` |
| `Mereni_elektromery_BINARY_delta_not_null` | NOT NULL | `delta` | — | True | — | `0243166cfd726d66` |
| `Mereni_elektromery_BINARY_identifikace_not_null` | NOT NULL | `identifikace` | — | True | — | `9790c65f6a970a78` |
| `Mereni_elektromery_BINARY_imported_at_not_null` | NOT NULL | `imported_at` | — | True | — | `1bab188d8e893e2d` |
| `Mereni_elektromery_BINARY_pkey` | PK | `recid` | — | True | — | `74d2489920b7b3b9` |
| `Mereni_elektromery_BINARY_recid_not_null` | NOT NULL | `recid` | — | True | — | `16955ebef6eea53d` |
| `Mereni_elektromery_BINARY_sample_index_not_null` | NOT NULL | `sample_index` | — | True | — | `7644604e98cc1786` |
| `Mereni_elektromery_BINARY_source_byte_size_not_null` | NOT NULL | `source_byte_size` | — | True | — | `82626e05660f2e13` |
| `Mereni_elektromery_BINARY_source_file_not_null` | NOT NULL | `source_file` | — | True | — | `d815bd0d6be82ee7` |
| `Mereni_elektromery_BINARY_source_key_not_null` | NOT NULL | `source_key` | — | True | — | `c7ee1ceb38df5bae` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `Mereni_elektromery_BINARY_pkey` | `btree` | `recid` | True | True | True | — |
| `ix_ele_binary_ident_date` | `btree` | `identifikace, date` | False | False | True | — |
| `ix_ele_binary_time_utc` | `btree` | `time_utc` | False | False | True | — |
| `uq_ele_binary_source_date` | `btree` | `source_key, date` | True | False | True | — |
| `uq_ele_binary_source_sample` | `btree` | `source_key, sample_index` | True | False | True | — |

### `dbo.Mereni_vodomery_SCVK`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `recid` | `integer` | True | — | — | `74fcf317285038bd` |
| `odberne_misto` | `character varying` | True | — | — | — |
| `seriove_cislo` | `character varying` | True | — | — | — |
| `objem` | `double precision` | True | — | — | — |
| `platne` | `boolean` | True | — | — | — |
| `date` | `timestamp without time zone` | True | — | — | — |
| `temp` | `double precision` | False | — | — | — |
| `identifikace` | `character varying` | False | — | — | — |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `Mereni_vodomery_SCVK_date_not_null` | NOT NULL | `date` | — | True | — | `4bf4db2f2298b301` |
| `Mereni_vodomery_SCVK_objem_not_null` | NOT NULL | `objem` | — | True | — | `c3a6dee0184ef298` |
| `Mereni_vodomery_SCVK_odberne_misto_not_null` | NOT NULL | `odberne_misto` | — | True | — | `b69e8578ac7eb467` |
| `Mereni_vodomery_SCVK_pkey` | PK | `recid` | — | True | — | `74d2489920b7b3b9` |
| `Mereni_vodomery_SCVK_platne_not_null` | NOT NULL | `platne` | — | True | — | `226013e289b3d4f2` |
| `Mereni_vodomery_SCVK_recid_not_null` | NOT NULL | `recid` | — | True | — | `16955ebef6eea53d` |
| `Mereni_vodomery_SCVK_seriove_cislo_fkey` | FK | `seriove_cislo` | `dbo.Zarizeni_vodomery_SCVK(seriove_cislo)` | True | DELETE NO ACTION; UPDATE NO ACTION | `d3078f00f1a8182b` |
| `Mereni_vodomery_SCVK_seriove_cislo_not_null` | NOT NULL | `seriove_cislo` | — | True | — | `7ccc8ed73663d4e5` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `Mereni_vodomery_SCVK_pkey` | `btree` | `recid` | True | True | True | — |

Triggery včetně interních FK triggerů:

| Název | Čas | Událost | Úroveň | Režim | Interní | Funkce | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `RI_ConstraintTrigger_c_17702` | AFTER | INSERT | ROW | `O` | True | `pg_catalog.RI_FKey_check_ins()` | `2b2b8297236df1b8` |
| `RI_ConstraintTrigger_c_17703` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_check_upd()` | `d104fdea7db9c2f6` |

### `dbo.Zarizeni_vodomery_SCVK`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `id` | `integer` | True | — | — | `2279f6241aa8b090` |
| `odberne_misto` | `character varying` | True | — | — | — |
| `seriove_cislo` | `character varying` | True | — | — | — |
| `MBUS` | `character varying(20)` | True | — | — | — |
| `mm_id` | `character varying(20)` | False | — | — | — |
| `identifikace` | `character varying(250)` | False | — | — | — |
| `instalovano` | `timestamp without time zone` | True | — | — | — |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `Zarizeni_vodomery_SCVK_MBUS_not_null` | NOT NULL | `MBUS` | — | True | — | `ac9e8e601fbde41a` |
| `Zarizeni_vodomery_SCVK_id_not_null` | NOT NULL | `id` | — | True | — | `6d7506d8233cbea9` |
| `Zarizeni_vodomery_SCVK_instalovano_not_null` | NOT NULL | `instalovano` | — | True | — | `e6aaeb4a626fae8e` |
| `Zarizeni_vodomery_SCVK_odberne_misto_not_null` | NOT NULL | `odberne_misto` | — | True | — | `b69e8578ac7eb467` |
| `Zarizeni_vodomery_SCVK_pkey` | PK | `id` | — | True | — | `8c8464f42472e42e` |
| `Zarizeni_vodomery_SCVK_seriove_cislo_key` | UNIQUE | `seriove_cislo` | — | True | — | `e0d2c91ecabded16` |
| `Zarizeni_vodomery_SCVK_seriove_cislo_not_null` | NOT NULL | `seriove_cislo` | — | True | — | `7ccc8ed73663d4e5` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `Zarizeni_vodomery_SCVK_pkey` | `btree` | `id` | True | True | True | — |
| `Zarizeni_vodomery_SCVK_seriove_cislo_key` | `btree` | `seriove_cislo` | True | False | True | — |

Triggery včetně interních FK triggerů:

| Název | Čas | Událost | Úroveň | Režim | Interní | Funkce | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `RI_ConstraintTrigger_a_17695` | AFTER | DELETE | ROW | `O` | True | `pg_catalog.RI_FKey_noaction_del()` | `196ce83ba9b9b46d` |
| `RI_ConstraintTrigger_a_17696` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_noaction_upd()` | `3e71b3bd22f44a6c` |
| `RI_ConstraintTrigger_a_17700` | AFTER | DELETE | ROW | `O` | True | `pg_catalog.RI_FKey_noaction_del()` | `1d901157d9a776a6` |
| `RI_ConstraintTrigger_a_17701` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_noaction_upd()` | `00e0ac74d68ed14f` |

### `dbo.elektromery_binary_import_state`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `source_key` | `character varying(100)` | True | — | — | — |
| `last_sample_index` | `bigint` | True | — | — | `5c0270e54470038f` |
| `last_byte_size` | `bigint` | False | — | — | — |
| `last_mtime` | `timestamp without time zone` | False | — | — | — |
| `last_imported_at` | `timestamp without time zone` | False | — | — | — |
| `last_status` | `character varying(20)` | False | — | — | — |
| `last_error` | `text` | False | — | — | — |
| `updated_at` | `timestamp without time zone` | True | — | — | `28a4dae0461e17af` |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `elektromery_binary_import_state_last_sample_index_not_null` | NOT NULL | `last_sample_index` | — | True | — | `709a0ebad59a5481` |
| `elektromery_binary_import_state_pkey` | PK | `source_key` | — | True | — | `877344715e112879` |
| `elektromery_binary_import_state_source_key_not_null` | NOT NULL | `source_key` | — | True | — | `c7ee1ceb38df5bae` |
| `elektromery_binary_import_state_updated_at_not_null` | NOT NULL | `updated_at` | — | True | — | `85acee4d0e8f8bc3` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `elektromery_binary_import_state_pkey` | `btree` | `source_key` | True | True | True | — |

### `dbo.elektromery_binary_source_configs`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `source_key` | `character varying(100)` | True | — | — | — |
| `file_name` | `character varying(255)` | True | — | — | — |
| `identifikace` | `character varying(250)` | True | — | — | — |
| `seriove_cislo` | `bigint` | False | — | — | — |
| `first_timestamp` | `timestamp without time zone` | True | — | — | — |
| `timestamp_offset_minutes` | `integer` | True | — | — | `5feceb66ffc86f38` |
| `interval_minutes` | `integer` | True | — | — | — |
| `source_name` | `character varying(20)` | True | — | — | — |
| `double_format` | `character varying(10)` | True | — | — | `e16281ec9d42ded3` |
| `enabled` | `boolean` | True | — | — | `b5bea41b6c623f7c` |
| `created_at` | `timestamp without time zone` | True | — | — | `28a4dae0461e17af` |
| `updated_at` | `timestamp without time zone` | True | — | — | `28a4dae0461e17af` |
| `time_basis` | `character varying(40)` | True | — | — | `25679314d69cf077` |
| `source_timezone` | `character varying(64)` | True | — | — | `7e515467e483fb18` |
| `source_utc_offset_minutes` | `integer` | False | — | — | — |
| `timestamp_position` | `character varying(20)` | True | — | — | `7a0bba0af18bb8c2` |
| `time_fold` | `integer` | False | — | — | — |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `elektromery_binary_source_con_timestamp_offset_minutes_not_null` | NOT NULL | `timestamp_offset_minutes` | — | True | — | `961ab24e4cf4680e` |
| `elektromery_binary_source_configs_created_at_not_null` | NOT NULL | `created_at` | — | True | — | `2af743a020ee4a60` |
| `elektromery_binary_source_configs_double_format_not_null` | NOT NULL | `double_format` | — | True | — | `19dde01bd9917541` |
| `elektromery_binary_source_configs_enabled_not_null` | NOT NULL | `enabled` | — | True | — | `e0d709bf40387214` |
| `elektromery_binary_source_configs_file_name_not_null` | NOT NULL | `file_name` | — | True | — | `6a957198bced74c6` |
| `elektromery_binary_source_configs_first_timestamp_not_null` | NOT NULL | `first_timestamp` | — | True | — | `06d5f73d0c1f6a0b` |
| `elektromery_binary_source_configs_identifikace_not_null` | NOT NULL | `identifikace` | — | True | — | `9790c65f6a970a78` |
| `elektromery_binary_source_configs_interval_minutes_not_null` | NOT NULL | `interval_minutes` | — | True | — | `0b48c83589c51d38` |
| `elektromery_binary_source_configs_pkey` | PK | `source_key` | — | True | — | `877344715e112879` |
| `elektromery_binary_source_configs_source_key_not_null` | NOT NULL | `source_key` | — | True | — | `c7ee1ceb38df5bae` |
| `elektromery_binary_source_configs_source_name_key` | UNIQUE | `source_name` | — | True | — | `5de46e1aa93be9e7` |
| `elektromery_binary_source_configs_source_name_not_null` | NOT NULL | `source_name` | — | True | — | `0cf466f2518fe681` |
| `elektromery_binary_source_configs_source_timezone_not_null` | NOT NULL | `source_timezone` | — | True | — | `8a683b324c80a65e` |
| `elektromery_binary_source_configs_time_basis_not_null` | NOT NULL | `time_basis` | — | True | — | `854f3c5d6b756871` |
| `elektromery_binary_source_configs_timestamp_position_not_null` | NOT NULL | `timestamp_position` | — | True | — | `2455d6bc1ba55e85` |
| `elektromery_binary_source_configs_updated_at_not_null` | NOT NULL | `updated_at` | — | True | — | `85acee4d0e8f8bc3` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `elektromery_binary_source_configs_pkey` | `btree` | `source_key` | True | True | True | — |
| `elektromery_binary_source_configs_source_name_key` | `btree` | `source_name` | True | False | True | — |

### `dbo.posledni_mereni_scvk`

Typ: **view**; vlastník: `tra`; definice SQL: SHA-256 `0769a53b41cefe92`; zdrojové relace: `dbo.Mereni_vodomery_SCVK`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `recid` | `integer` | False | — | — | — |
| `odberne_misto` | `character varying` | False | — | — | — |
| `seriove_cislo` | `character varying` | False | — | — | — |
| `objem` | `double precision` | False | — | — | — |
| `platne` | `boolean` | False | — | — | — |
| `date` | `timestamp without time zone` | False | — | — | — |
| `temp` | `double precision` | False | — | — | — |
| `identifikace` | `character varying` | False | — | — | — |

### `dbo.posledni_stavy_mesic`

Typ: **view**; vlastník: `tra`; definice SQL: SHA-256 `71f38c23eea0d00b`; zdrojové relace: `dbo.Mereni_vodomery_SCVK`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `recid` | `integer` | False | — | — | — |
| `identifikace` | `character varying` | False | — | — | — |
| `objem` | `double precision` | False | — | — | — |
| `platne` | `boolean` | False | — | — | — |
| `date` | `timestamp without time zone` | False | — | — | — |
| `mesic` | `date` | False | — | — | — |

### `dbo.Mereni_elektromery_BINARY_recid_seq`

Typ: **sequence**; vlastník: `tra`.

| Datový typ | Start | Krok | Min | Max | Cache | Cyklus | Vlastněný sloupec |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `bigint` | 1 | 1 | 1 | 9223372036854775807 | 1 | False | `dbo.Mereni_elektromery_BINARY.recid` |

### `dbo.Mereni_vodomery_SCVK_recid_seq`

Typ: **sequence**; vlastník: `tra`.

| Datový typ | Start | Krok | Min | Max | Cache | Cyklus | Vlastněný sloupec |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `integer` | 1 | 1 | 1 | 2147483647 | 1 | False | `dbo.Mereni_vodomery_SCVK.recid` |

### `dbo.Zarizeni_vodomery_SCVK_id_seq`

Typ: **sequence**; vlastník: `tra`.

| Datový typ | Start | Krok | Min | Max | Cache | Cyklus | Vlastněný sloupec |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `integer` | 1 | 1 | 1 | 2147483647 | 1 | False | `dbo.Zarizeni_vodomery_SCVK.id` |

### Typy, enumy a domény

| Název | Druh | Základní typ | Enum hodnoty | Rozšíření |
| --- | --- | --- | --- | --- |
| — | — | — | — | — |

### Funkce, procedury a agregáty

| Signatura | Druh | Vrací | Jazyk | Volatilita | SECURITY DEFINER | Vlastník | Rozšíření | Zdroj SHA-256 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| — | — | — | — | — | — | — | — | — |

## Schéma `evidence`

### `evidence.BOJLERY`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `fid` | `bigint` | True | `d` | — | — |
| `budova` | `character varying` | False | — | — | — |
| `patro` | `character varying` | False | — | — | — |
| `místnost` | `character varying` | False | — | — | — |
| `mistnost_id` | `text` | False | — | `s` | `efd19b27b7e70aa5` |
| `výrobce` | `character varying` | False | — | — | — |
| `typ` | `character varying` | False | — | — | — |
| `výrobní_číslo` | `character varying` | False | — | — | — |
| `rok_výroby` | `date` | False | — | — | — |
| `foto` | `character varying` | False | — | — | — |
| `geom` | `postgis.geometry(MultiPolygon,3857)` | False | — | — | — |
| `zpusob_ohrevu` | `text` | True | — | — | — |
| `node_id_privod` | `bigint` | False | — | — | — |
| `node_id_zpatecka` | `bigint` | False | — | — | — |
| `topny_okruh` | `text` | False | — | — | — |
| `bez_tepla` | `boolean` | False | — | — | — |
| `node_id_studena` | `bigint` | False | — | — | — |
| `node_id_tepla` | `bigint` | False | — | — | — |
| `node_id_cirkulace` | `bigint` | False | — | — | — |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `BOJLERY_fid_not_null` | NOT NULL | `fid` | — | True | — | `3be7c61652b10307` |
| `BOJLERY_node_id_cirkulace_fkey` | FK | `node_id_cirkulace` | `evidence.vodovodni_uzly(node_id)` | True | DELETE NO ACTION; UPDATE NO ACTION | `898c1fbd78934cc7` |
| `BOJLERY_node_id_privod_fkey` | FK | `node_id_privod` | `evidence.topeni_uzly(node_id)` | True | DELETE NO ACTION; UPDATE NO ACTION | `23d9d92a7e3bac11` |
| `BOJLERY_node_id_studena_fkey` | FK | `node_id_studena` | `evidence.vodovodni_uzly(node_id)` | True | DELETE NO ACTION; UPDATE NO ACTION | `6fa4dad8c03b1813` |
| `BOJLERY_node_id_tepla_fkey` | FK | `node_id_tepla` | `evidence.vodovodni_uzly(node_id)` | True | DELETE NO ACTION; UPDATE NO ACTION | `fb1c87af245abe04` |
| `BOJLERY_node_id_zpatecka_fkey` | FK | `node_id_zpatecka` | `evidence.topeni_uzly(node_id)` | True | DELETE NO ACTION; UPDATE NO ACTION | `d65e94ae99bd92b4` |
| `BOJLERY_pkey` | PK | `fid` | — | True | — | `908d57b295dd44b8` |
| `BOJLERY_topny_okruh_fkey` | FK | `topny_okruh` | `evidence.TOPNE_OKRUHY(topny_okruh)` | True | DELETE NO ACTION; UPDATE NO ACTION | `3e6b2b3665560dfa` |
| `BOJLERY_zpusob_ohrevu_not_null` | NOT NULL | `zpusob_ohrevu` | — | True | — | `cf605ca733455bef` |
| `bojler_pripojeni_ohrevu` | CHECK | `zpusob_ohrevu, node_id_privod, node_id_zpatecka, topny_okruh, bez_tepla` | — | True | — | `ddf44a3c7fd4e3f7` |
| `bojler_ruzne_vodovodni_uzly` | CHECK | `node_id_studena, node_id_tepla, node_id_cirkulace` | — | True | — | `0666a2cf606740ee` |
| `fyzicka_mistnost_fk` | FK | `budova, místnost` | `evidence.MÍSTNOSTI(budova, místnost)` | True | DELETE NO ACTION; UPDATE CASCADE | `72d7bdd6fcab913b` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `BOJLERY_pkey` | `btree` | `fid` | True | True | True | — |

Triggery včetně interních FK triggerů:

| Název | Čas | Událost | Úroveň | Režim | Interní | Funkce | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `RI_ConstraintTrigger_c_180139` | AFTER | INSERT | ROW | `O` | True | `pg_catalog.RI_FKey_check_ins()` | `2eb2a3207c34a677` |
| `RI_ConstraintTrigger_c_180140` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_check_upd()` | `3ad722ea7ac1a4f5` |
| `RI_ConstraintTrigger_c_180144` | AFTER | INSERT | ROW | `O` | True | `pg_catalog.RI_FKey_check_ins()` | `10d6670e274d95c9` |
| `RI_ConstraintTrigger_c_180145` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_check_upd()` | `0db3caba4c4f4801` |
| `RI_ConstraintTrigger_c_180149` | AFTER | INSERT | ROW | `O` | True | `pg_catalog.RI_FKey_check_ins()` | `5c0aea5028137b1a` |
| `RI_ConstraintTrigger_c_180150` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_check_upd()` | `0f510d0321a0888a` |
| `RI_ConstraintTrigger_c_180777` | AFTER | INSERT | ROW | `O` | True | `pg_catalog.RI_FKey_check_ins()` | `0a3d9aae602c714d` |
| `RI_ConstraintTrigger_c_180778` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_check_upd()` | `c935840b438e8aa7` |
| `RI_ConstraintTrigger_c_180782` | AFTER | INSERT | ROW | `O` | True | `pg_catalog.RI_FKey_check_ins()` | `2e0003690bd729c3` |
| `RI_ConstraintTrigger_c_180783` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_check_upd()` | `e8a094682030da56` |
| `RI_ConstraintTrigger_c_180787` | AFTER | INSERT | ROW | `O` | True | `pg_catalog.RI_FKey_check_ins()` | `c87b86e715654be9` |
| `RI_ConstraintTrigger_c_180788` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_check_upd()` | `0f004c363b205a9a` |
| `RI_ConstraintTrigger_c_188472` | AFTER | INSERT | ROW | `O` | True | `pg_catalog.RI_FKey_check_ins()` | `17659354a32373cf` |
| `RI_ConstraintTrigger_c_188473` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_check_upd()` | `cca7dc85b2a9c409` |
| `prazdne_umisteni_na_null` | BEFORE | INSERT, UPDATE | ROW | `O` | False | `evidence.trg_prazdne_umisteni_na_null()` | `94b1ef845a70b8d1` |
| `trg_bojlery_delete` | AFTER | DELETE | STATEMENT | `O` | False | `evidence.trg_recompute_topeni_from_bojlery()` | `1ee133a688a5e4a6` |
| `trg_bojlery_insert` | AFTER | INSERT | STATEMENT | `O` | False | `evidence.trg_recompute_topeni_from_bojlery()` | `49fcca8a30b7223c` |
| `trg_bojlery_update` | AFTER | UPDATE | STATEMENT | `O` | False | `evidence.trg_recompute_topeni_from_bojlery()` | `6106ff7c2c4bba3b` |
| `trg_fill_bojler` | BEFORE | INSERT, UPDATE | ROW | `O` | False | `evidence.trg_fill_bojler()` | `f4cc708ea499f7b0` |
| `trg_voda_bojlery_delete` | AFTER | DELETE | STATEMENT | `O` | False | `evidence.trg_voda_bojlery()` | `113466a316990635` |
| `trg_voda_bojlery_insert` | AFTER | INSERT | STATEMENT | `O` | False | `evidence.trg_voda_bojlery()` | `abd83c04e8d7ac99` |
| `trg_voda_bojlery_update` | AFTER | UPDATE | STATEMENT | `O` | False | `evidence.trg_voda_bojlery()` | `9bf8d87745b091ab` |

### `evidence.BUDOVY`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `fid` | `bigint` | True | — | — | `fd03fd8361fd8411` |
| `budova` | `character varying(10)` | False | — | — | — |
| `počet_podlaží` | `integer` | False | — | — | — |
| `foto` | `character varying` | False | — | — | — |
| `geom` | `postgis.geometry(Polygon,3857)` | False | — | — | — |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `BUDOVY_fid_not_null` | NOT NULL | `fid` | — | True | — | `3be7c61652b10307` |
| `BUDOVY_pkey` | PK | `fid` | — | True | — | `908d57b295dd44b8` |
| `budovy_unique` | UNIQUE | `budova` | — | True | — | `a053988275748828` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `BUDOVY_pkey` | `btree` | `fid` | True | True | True | — |
| `budovy_unique` | `btree` | `budova` | True | False | True | — |

Triggery včetně interních FK triggerů:

| Název | Čas | Událost | Úroveň | Režim | Interní | Funkce | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `RI_ConstraintTrigger_a_131388` | AFTER | DELETE | ROW | `O` | True | `pg_catalog.RI_FKey_noaction_del()` | `54c85fe753fe31e9` |
| `RI_ConstraintTrigger_a_131389` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_noaction_upd()` | `8dd920da79d27165` |
| `RI_ConstraintTrigger_a_131393` | AFTER | DELETE | ROW | `O` | True | `pg_catalog.RI_FKey_noaction_del()` | `e5f009c2207ad0a3` |
| `RI_ConstraintTrigger_a_131394` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_noaction_upd()` | `ad3884e860febb16` |
| `RI_ConstraintTrigger_a_181629` | AFTER | DELETE | ROW | `O` | True | `pg_catalog.RI_FKey_setnull_del()` | `f884486fae6b52ce` |
| `RI_ConstraintTrigger_a_181630` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_cascade_upd()` | `d64398e7a7a39939` |
| `RI_ConstraintTrigger_a_75153` | AFTER | DELETE | ROW | `O` | True | `pg_catalog.RI_FKey_noaction_del()` | `f6ee7c7749c30db5` |
| `RI_ConstraintTrigger_a_75154` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_noaction_upd()` | `d3aa3aaef8d5e678` |
| `RI_ConstraintTrigger_a_84760` | AFTER | DELETE | ROW | `O` | True | `pg_catalog.RI_FKey_noaction_del()` | `19c3d8560fd7d6ae` |
| `RI_ConstraintTrigger_a_84761` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_noaction_upd()` | `9294811fb315d588` |
| `RI_ConstraintTrigger_a_84771` | AFTER | DELETE | ROW | `O` | True | `pg_catalog.RI_FKey_noaction_del()` | `1e295326a2fafcc7` |
| `RI_ConstraintTrigger_a_84772` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_noaction_upd()` | `cf953cc2cff7a12c` |
| `RI_ConstraintTrigger_a_84822` | AFTER | DELETE | ROW | `O` | True | `pg_catalog.RI_FKey_restrict_del()` | `00cf4370638ce28a` |
| `RI_ConstraintTrigger_a_84823` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_cascade_upd()` | `425ba738a4b7c23f` |
| `RI_ConstraintTrigger_a_91873` | AFTER | DELETE | ROW | `O` | True | `pg_catalog.RI_FKey_setnull_del()` | `00992169e49daf18` |
| `RI_ConstraintTrigger_a_91874` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_cascade_upd()` | `b75978654a49d4a6` |
| `RI_ConstraintTrigger_a_91889` | AFTER | DELETE | ROW | `O` | True | `pg_catalog.RI_FKey_setnull_del()` | `a74f15744bffda5c` |
| `RI_ConstraintTrigger_a_91890` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_cascade_upd()` | `de7a18f284d5f2f8` |

### `evidence.CHLADIVOVE_OKRUHY`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `chladivovy_okruh_id` | `text` | True | — | — | — |
| `nazev` | `text` | True | — | — | — |
| `popis` | `text` | False | — | — | — |
| `budova` | `character varying(10)` | False | — | — | — |
| `bez_chladu` | `boolean` | False | — | — | — |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `CHLADIVOVE_OKRUHY_budova_fkey` | FK | `budova` | `evidence.BUDOVY(budova)` | True | DELETE SET NULL; UPDATE CASCADE | `775a0b1d65826f40` |
| `CHLADIVOVE_OKRUHY_chladivovy_okruh_id_not_null` | NOT NULL | `chladivovy_okruh_id` | — | True | — | `74a059b070baa79f` |
| `CHLADIVOVE_OKRUHY_nazev_not_null` | NOT NULL | `nazev` | — | True | — | `77fffb4df69f48c5` |
| `CHLADIVOVE_OKRUHY_pkey` | PK | `chladivovy_okruh_id` | — | True | — | `3b7fcebbc61de004` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `CHLADIVOVE_OKRUHY_pkey` | `btree` | `chladivovy_okruh_id` | True | True | True | — |

Triggery včetně interních FK triggerů:

| Název | Čas | Událost | Úroveň | Režim | Interní | Funkce | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `RI_ConstraintTrigger_a_181655` | AFTER | DELETE | ROW | `O` | True | `pg_catalog.RI_FKey_noaction_del()` | `df1c6e2f743177e8` |
| `RI_ConstraintTrigger_a_181656` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_cascade_upd()` | `be18da4834b48de5` |
| `RI_ConstraintTrigger_a_181679` | AFTER | DELETE | ROW | `O` | True | `pg_catalog.RI_FKey_noaction_del()` | `2888e18c60ab3dd1` |
| `RI_ConstraintTrigger_a_181680` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_cascade_upd()` | `0f0a6f8c6ed6ebf0` |
| `RI_ConstraintTrigger_a_181694` | AFTER | DELETE | ROW | `O` | True | `pg_catalog.RI_FKey_noaction_del()` | `5cfa1e991b18b7f7` |
| `RI_ConstraintTrigger_a_181695` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_cascade_upd()` | `42e9b314fa176904` |
| `RI_ConstraintTrigger_a_181711` | AFTER | DELETE | ROW | `O` | True | `pg_catalog.RI_FKey_noaction_del()` | `7d5ad1ad3ef661f3` |
| `RI_ConstraintTrigger_a_181712` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_cascade_upd()` | `344c02e7a4edf0ad` |
| `RI_ConstraintTrigger_c_181631` | AFTER | INSERT | ROW | `O` | True | `pg_catalog.RI_FKey_check_ins()` | `b0707e4aa65dc7ae` |
| `RI_ConstraintTrigger_c_181632` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_check_upd()` | `8257da97d1c252be` |
| `chladivo_odvozene` | BEFORE | INSERT, UPDATE | ROW | `O` | False | `evidence.trg_chladivo_odvozene()` | `bc2c12d8cdaac702` |

### `evidence.DVEŘE`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `fid` | `bigint` | True | — | — | `2ee9dca6737ced9d` |
| `budova` | `character varying` | False | — | — | — |
| `patro` | `character varying` | False | — | — | — |
| `místnost` | `character varying` | False | — | — | — |
| `požární odolnost` | `character varying(50)` | False | — | — | — |
| `mistnost_id` | `text` | False | — | `s` | `efd19b27b7e70aa5` |
| `šířka` | `bigint` | False | — | — | — |
| `výška` | `bigint` | False | — | — | — |
| `foto` | `character varying` | False | — | — | — |
| `geom` | `postgis.geometry(MultiLineString,3857)` | False | — | — | — |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `dveře_fid_not_null` | NOT NULL | `fid` | — | True | — | `3be7c61652b10307` |
| `dveře_pkey` | PK | `fid` | — | True | — | `908d57b295dd44b8` |
| `fyzicka_mistnost_fk` | FK | `budova, místnost` | `evidence.MÍSTNOSTI(budova, místnost)` | True | DELETE NO ACTION; UPDATE CASCADE | `72d7bdd6fcab913b` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `dveře_pkey` | `btree` | `fid` | True | True | True | — |

Triggery včetně interních FK triggerů:

| Název | Čas | Událost | Úroveň | Režim | Interní | Funkce | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `RI_ConstraintTrigger_c_188477` | AFTER | INSERT | ROW | `O` | True | `pg_catalog.RI_FKey_check_ins()` | `26d77c7e78cf33d9` |
| `RI_ConstraintTrigger_c_188478` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_check_upd()` | `ed2ca37758531471` |
| `prazdne_umisteni_na_null` | BEFORE | INSERT, UPDATE | ROW | `O` | False | `evidence.trg_prazdne_umisteni_na_null()` | `e3ce0ce1478e0df9` |

### `evidence.ELEKTRICKÉ KOTLE`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `fid` | `bigint` | True | — | — | `3bd29c1917defdad` |
| `výrobce` | `character varying(15)` | False | — | — | — |
| `druh` | `character varying(15)` | False | — | — | — |
| `typ` | `character varying(30)` | False | — | — | — |
| `výrobní_číslo` | `character varying` | False | — | — | — |
| `výkon` | `numeric` | False | — | — | — |
| `místnost` | `character varying(10)` | False | — | — | — |
| `patro` | `character varying(10)` | False | — | — | — |
| `budova` | `character varying(10)` | False | — | — | — |
| `foto` | `character varying` | False | — | — | — |
| `mistnost_id` | `text` | False | — | — | — |
| `node_id` | `bigint` | False | — | — | — |
| `bez_elektriny` | `boolean` | False | — | — | `b5bea41b6c623f7c` |
| `zdroj_tepla_id` | `text` | False | — | — | — |
| `geom` | `postgis.geometry(Polygon,3857)` | False | — | — | — |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `ELEKTRICKÉ KOTLE_fid_not_null` | NOT NULL | `fid` | — | True | — | `3be7c61652b10307` |
| `elektrické_kotle_pk` | PK | `fid` | — | True | — | `908d57b295dd44b8` |
| `elektrické_kotle_zdroje_tepla_fk` | FK | `zdroj_tepla_id` | `evidence.ZDROJE_TEPLA(zdroj_tepla_id)` | True | DELETE SET NULL; UPDATE CASCADE | `27f2eb839abd2b6b` |
| `umisteni_mistnosti_fk` | FK | `budova, místnost, mistnost_id` | `evidence.MÍSTNOSTI(budova, místnost, mistnost_id)` | True | DELETE NO ACTION; UPDATE CASCADE | `718dadc8f1f5bb08` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `elektricke_kotle_mistnost_id_idx` | `btree` | `mistnost_id` | False | False | True | — |
| `elektricke_kotle_zdroj_tepla_id_idx` | `btree` | `zdroj_tepla_id` | False | False | True | — |
| `elektrické_kotle_pk` | `btree` | `fid` | True | True | True | — |

Triggery včetně interních FK triggerů:

| Název | Čas | Událost | Úroveň | Režim | Interní | Funkce | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `RI_ConstraintTrigger_c_188412` | AFTER | INSERT | ROW | `O` | True | `pg_catalog.RI_FKey_check_ins()` | `2f2cc4f521c80116` |
| `RI_ConstraintTrigger_c_188413` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_check_upd()` | `8cb06f99f1d898cd` |
| `RI_ConstraintTrigger_c_91840` | AFTER | INSERT | ROW | `O` | True | `pg_catalog.RI_FKey_check_ins()` | `fd77dd70f1a1d478` |
| `RI_ConstraintTrigger_c_91841` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_check_upd()` | `00e44cdfbc64ff11` |
| `trg_recompute_topeni_from_elektricke_kotle` | AFTER | INSERT, DELETE, UPDATE | STATEMENT | `O` | False | `evidence.trg_recompute_topeni_network()` | `e3a3e1c670e7dd35` |
| `umisteni_dopln_mistnost_id` | BEFORE | INSERT, UPDATE | ROW | `O` | False | `evidence.trg_dopln_mistnost_id()` | `cd002f9dc56dc84d` |
| `umisteni_zamkni_parovani` | BEFORE | INSERT, UPDATE | STATEMENT | `O` | False | `evidence.trg_zamkni_parovani_mistnosti()` | `88b3973352fe1b20` |

### `evidence.HASÍCÍ PŘÍSTROJE`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `fid` | `bigint` | True | — | — | `2a56c42026ae0605` |
| `výrobce` | `character varying(15)` | False | — | — | — |
| `druh` | `character varying(15)` | False | — | — | — |
| `typ` | `character varying(10)` | False | — | — | — |
| `vydatnost` | `character varying(10)` | False | — | — | — |
| `výrobní_číslo` | `character varying` | False | — | — | — |
| `místnost` | `character varying(10)` | False | — | — | — |
| `patro` | `character varying(10)` | False | — | — | — |
| `budova` | `character varying(10)` | False | — | — | — |
| `foto` | `text` | False | — | — | — |
| `mistnost_id` | `text` | False | — | `s` | `efd19b27b7e70aa5` |
| `geom` | `postgis.geometry(Point,3857)` | False | — | — | — |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `HASÍCÍ PŘÍSTROJE_fid_not_null` | NOT NULL | `fid` | — | True | — | `3be7c61652b10307` |
| `HASÍCÍ PŘÍSTROJE_pkey` | PK | `fid` | — | True | — | `908d57b295dd44b8` |
| `fyzicka_mistnost_fk` | FK | `budova, místnost` | `evidence.MÍSTNOSTI(budova, místnost)` | True | DELETE NO ACTION; UPDATE CASCADE | `72d7bdd6fcab913b` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `HASÍCÍ PŘÍSTROJE_pkey` | `btree` | `fid` | True | True | True | — |

Triggery včetně interních FK triggerů:

| Název | Čas | Událost | Úroveň | Režim | Interní | Funkce | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `RI_ConstraintTrigger_c_188482` | AFTER | INSERT | ROW | `O` | True | `pg_catalog.RI_FKey_check_ins()` | `501234f13b775b59` |
| `RI_ConstraintTrigger_c_188483` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_check_upd()` | `b7aa876c1dc044b3` |
| `prazdne_umisteni_na_null` | BEFORE | INSERT, UPDATE | ROW | `O` | False | `evidence.trg_prazdne_umisteni_na_null()` | `d70af2081fc4acb7` |

### `evidence.HRANICE PBŘ`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `fid` | `bigint` | True | — | — | `d4dc5d3640d3ac7d` |
| `budova` | `character varying(10)` | False | — | — | — |
| `patro` | `character varying(10)` | False | — | — | — |
| `geom` | `postgis.geometry(MultiLineString,3857)` | False | — | — | — |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `HRANICE PBŘ_fid_not_null` | NOT NULL | `fid` | — | True | — | `3be7c61652b10307` |
| `HRANICE PBŘ_pkey` | PK | `fid` | — | True | — | `908d57b295dd44b8` |
| `hranice_pbř_budovy_fk` | FK | `budova` | `evidence.BUDOVY(budova)` | True | DELETE NO ACTION; UPDATE NO ACTION | `6cbc9e7c6739e5f6` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `HRANICE PBŘ_pkey` | `btree` | `fid` | True | True | True | — |

Triggery včetně interních FK triggerů:

| Název | Čas | Událost | Úroveň | Režim | Interní | Funkce | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `RI_ConstraintTrigger_c_75155` | AFTER | INSERT | ROW | `O` | True | `pg_catalog.RI_FKey_check_ins()` | `a70e8ad5f02fe52d` |
| `RI_ConstraintTrigger_c_75156` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_check_upd()` | `2c13e747a9a90c94` |

### `evidence.HROMOSVODY`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `fid` | `bigint` | True | — | — | `a0d73541fefc56d3` |
| `geometry` | `postgis.geometry(MultiLineString,3857)` | False | — | — | — |
| `budova` | `character varying` | False | — | — | — |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `HROMOSVODY_fid_not_null` | NOT NULL | `fid` | — | True | — | `3be7c61652b10307` |
| `HROMOSVODY_pkey` | PK | `fid` | — | True | — | `908d57b295dd44b8` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `HROMOSVODY_pkey` | `btree` | `fid` | True | True | True | — |

### `evidence.HYDRANTY`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `fid` | `bigint` | True | — | — | `f08d375c50c7c620` |
| `číslo` | `integer` | False | — | — | — |
| `průměr_hubice_v_mm` | `integer` | False | — | — | — |
| `místnost` | `character varying(10)` | False | — | — | — |
| `patro` | `character varying(10)` | False | — | — | — |
| `budova` | `character varying(10)` | False | — | — | — |
| `typ` | `character varying(5)` | False | — | — | — |
| `foto` | `text` | False | — | — | — |
| `mistnost_id` | `text` | False | — | — | — |
| `bez_vody` | `boolean` | True | — | — | `b5bea41b6c623f7c` |
| `node_id` | `integer` | False | — | — | — |
| `geom` | `postgis.geometry(Polygon,3857)` | False | — | — | — |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `HYDRANTY_bez_vody_not_null` | NOT NULL | `bez_vody` | — | True | — | `3be36a463331703a` |
| `HYDRANTY_fid_not_null` | NOT NULL | `fid` | — | True | — | `3be7c61652b10307` |
| `HYDRANTY_pkey` | PK | `fid` | — | True | — | `908d57b295dd44b8` |
| `hydranty_node_id_fk` | FK | `node_id` | `evidence.vodovodni_uzly(node_id)` | True | DELETE RESTRICT; UPDATE CASCADE | `bb20f3cb6221ad17` |
| `umisteni_mistnosti_fk` | FK | `budova, místnost, mistnost_id` | `evidence.MÍSTNOSTI(budova, místnost, mistnost_id)` | True | DELETE NO ACTION; UPDATE CASCADE | `718dadc8f1f5bb08` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `HYDRANTY_pkey` | `btree` | `fid` | True | True | True | — |
| `idx_hydranty_node_id` | `btree` | `node_id` | False | False | True | — |

Triggery včetně interních FK triggerů:

| Název | Čas | Událost | Úroveň | Režim | Interní | Funkce | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `RI_ConstraintTrigger_c_130934` | AFTER | INSERT | ROW | `O` | True | `pg_catalog.RI_FKey_check_ins()` | `f62ad7f7972f1fcb` |
| `RI_ConstraintTrigger_c_130935` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_check_upd()` | `41ecd30b3d88f1e4` |
| `RI_ConstraintTrigger_c_188417` | AFTER | INSERT | ROW | `O` | True | `pg_catalog.RI_FKey_check_ins()` | `031ed8103618af57` |
| `RI_ConstraintTrigger_c_188418` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_check_upd()` | `d9e7cb2175aae53f` |
| `trg_check_hydrant_node` | BEFORE | INSERT, UPDATE | ROW | `O` | False | `evidence.trg_check_hydrant_node()` | `05d8911999f5577d` |
| `umisteni_dopln_mistnost_id` | BEFORE | INSERT, UPDATE | ROW | `O` | False | `evidence.trg_dopln_mistnost_id()` | `d7ab73fbb95480f6` |
| `umisteni_zamkni_parovani` | BEFORE | INSERT, UPDATE | STATEMENT | `O` | False | `evidence.trg_zamkni_parovani_mistnosti()` | `1ffd73bcac69b060` |

### `evidence.KAMERY`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `fid` | `bigint` | True | — | — | `81af0e11110b9bb4` |
| `označení` | `character varying` | False | — | — | — |
| `připojeno_v_racku` | `character varying` | False | — | — | — |
| `zoom` | `boolean` | False | — | — | — |
| `NVR` | `bigint` | False | — | — | — |
| `budova` | `character varying` | False | — | — | — |
| `dosah (m)` | `integer` | False | — | — | — |
| `FOV` | `integer` | False | — | — | — |
| `infra senzor` | `boolean` | False | — | — | — |
| `úhel` | `integer` | False | — | — | — |
| `dosah infra (m)` | `bigint` | False | — | — | — |
| `foto` | `text` | False | — | — | — |
| `dokumenty` | `text` | False | — | — | — |
| `geom` | `postgis.geometry(Point,3857)` | False | — | — | — |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `KAMERY_fid_not_null` | NOT NULL | `fid` | — | True | — | `3be7c61652b10307` |
| `KAMERY_pkey` | PK | `fid` | — | True | — | `908d57b295dd44b8` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `KAMERY_pkey` | `btree` | `fid` | True | True | True | — |

### `evidence.KLIMATIZACE`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `fid` | `bigint` | True | — | — | `6c576f63efe6e946` |
| `výrobce` | `character varying` | False | — | — | — |
| `typ` | `character varying` | False | — | — | — |
| `chladivo` | `character varying` | False | — | — | — |
| `rok_výroby` | `date` | False | — | — | — |
| `evidenční_kniha` | `bigint` | False | — | — | — |
| `místnost` | `character varying` | False | — | — | — |
| `patro` | `character varying` | False | — | — | — |
| `budova` | `character varying` | False | — | — | — |
| `výrobní_číslo` | `character varying` | False | — | — | — |
| `množství_chladiva_(kg)` | `numeric` | False | — | — | — |
| `druh` | `character varying(50)` | False | — | — | — |
| `mistnost_id` | `text` | False | — | `s` | `efd19b27b7e70aa5` |
| `foto` | `character varying` | False | — | — | — |
| `geom` | `postgis.geometry(Polygon,3857)` | False | — | — | — |
| `mimo_provoz` | `boolean` | False | — | — | — |
| `bez_chladu` | `boolean` | False | — | — | — |
| `chladivovy_okruh_id` | `text` | False | — | — | — |
| `node_id_privod_chladivo` | `bigint` | False | — | — | — |
| `node_id_zpatecka_chladivo` | `bigint` | False | — | — | — |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `KLIMATIZACE_chladivovy_okruh_id_fkey` | FK | `chladivovy_okruh_id` | `evidence.CHLADIVOVE_OKRUHY(chladivovy_okruh_id)` | True | DELETE NO ACTION; UPDATE CASCADE | `f9c4f8c4977f7f21` |
| `KLIMATIZACE_chladivovy_okruh_id_node_id_privod_chladivo_fkey` | FK | `chladivovy_okruh_id, node_id_privod_chladivo` | `evidence.chladivove_uzly(chladivovy_okruh_id, node_id)` | True | DELETE NO ACTION; UPDATE NO ACTION | `2b866c67d2952efc` |
| `KLIMATIZACE_chladivovy_okruh_id_node_id_zpatecka_chladivo_fkey` | FK | `chladivovy_okruh_id, node_id_zpatecka_chladivo` | `evidence.chladivove_uzly(chladivovy_okruh_id, node_id)` | True | DELETE NO ACTION; UPDATE NO ACTION | `d496b0a90786658c` |
| `KLIMATIZACE_fid_not_null` | NOT NULL | `fid` | — | True | — | `3be7c61652b10307` |
| `KLIMATIZACE_pkey` | PK | `fid` | — | True | — | `908d57b295dd44b8` |
| `fyzicka_mistnost_fk` | FK | `budova, místnost` | `evidence.MÍSTNOSTI(budova, místnost)` | True | DELETE NO ACTION; UPDATE CASCADE | `72d7bdd6fcab913b` |
| `klimatizace_chlazeni_okruh` | CHECK | `chladivovy_okruh_id, node_id_privod_chladivo, node_id_zpatecka_chladivo, bez_chladu` | — | True | — | `8d08ed4b9a784dd7` |
| `klimatizace_chlazeni_ruzne_uzly` | CHECK | `node_id_privod_chladivo, node_id_zpatecka_chladivo` | — | True | — | `b74b1246b8521934` |
| `klimatizace_druh` | CHECK | `druh` | — | True | — | `69bda2ca0d6a5bdd` |
| `klimatizace_odstaveni` | CHECK | `mimo_provoz, druh` | — | True | — | `f735e2e41e36da6b` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `KLIMATIZACE_pkey` | `btree` | `fid` | True | True | True | — |
| `klimatizace_chladivo_privod_idx` | `btree` | `chladivovy_okruh_id, node_id_privod_chladivo` | False | False | True | — |
| `klimatizace_chladivo_zpatecka_idx` | `btree` | `chladivovy_okruh_id, node_id_zpatecka_chladivo` | False | False | True | — |

Triggery včetně interních FK triggerů:

| Název | Čas | Událost | Úroveň | Režim | Interní | Funkce | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `RI_ConstraintTrigger_c_181713` | AFTER | INSERT | ROW | `O` | True | `pg_catalog.RI_FKey_check_ins()` | `81a8b345161f1dd2` |
| `RI_ConstraintTrigger_c_181714` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_check_upd()` | `c6c2a24c6a5f69f8` |
| `RI_ConstraintTrigger_c_181722` | AFTER | INSERT | ROW | `O` | True | `pg_catalog.RI_FKey_check_ins()` | `b8555aecce86331d` |
| `RI_ConstraintTrigger_c_181723` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_check_upd()` | `b8407f14a918bc46` |
| `RI_ConstraintTrigger_c_181727` | AFTER | INSERT | ROW | `O` | True | `pg_catalog.RI_FKey_check_ins()` | `31e44ea7f5597547` |
| `RI_ConstraintTrigger_c_181728` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_check_upd()` | `3b2a6f8cfa516553` |
| `RI_ConstraintTrigger_c_188487` | AFTER | INSERT | ROW | `O` | True | `pg_catalog.RI_FKey_check_ins()` | `5b45f4145ea6b5de` |
| `RI_ConstraintTrigger_c_188488` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_check_upd()` | `0a5497fe57eb39be` |
| `chladivo_delete` | AFTER | DELETE | STATEMENT | `O` | False | `evidence.trg_chladivo_prepocet()` | `d3825aae1feb0838` |
| `chladivo_insert` | AFTER | INSERT | STATEMENT | `O` | False | `evidence.trg_chladivo_prepocet()` | `7a2dfa3af0802ab4` |
| `chladivo_odvozene` | BEFORE | INSERT, UPDATE | ROW | `O` | False | `evidence.trg_chladivo_odvozene()` | `bffe916e6c6c187b` |
| `chladivo_update` | AFTER | UPDATE | STATEMENT | `O` | False | `evidence.trg_chladivo_prepocet()` | `e644a350712f14c3` |
| `prazdne_umisteni_na_null` | BEFORE | INSERT, UPDATE | ROW | `O` | False | `evidence.trg_prazdne_umisteni_na_null()` | `42c8506c36b9ce29` |

### `evidence.MAR CPU a převodníky`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `fid` | `bigint` | True | — | — | `eae639ff36d955a5` |
| `označení` | `character varying` | False | — | — | — |
| `připojeno_v_racku` | `character varying` | False | — | — | — |
| `foto` | `character varying` | False | — | — | — |
| `budova` | `character varying` | False | — | — | — |
| `patro` | `character varying` | False | — | — | — |
| `místnost` | `character varying` | False | — | — | — |
| `geom` | `postgis.geometry(Point,3857)` | False | — | — | — |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `MAR CPU a převodníky_fid_not_null` | NOT NULL | `fid` | — | True | — | `3be7c61652b10307` |
| `MAR CPU a převodníky_pkey` | PK | `fid` | — | True | — | `908d57b295dd44b8` |
| `mar_cpu_a_převodníky_racky_fk` | FK | `připojeno_v_racku` | `evidence.RACKY(označení)` | True | DELETE NO ACTION; UPDATE NO ACTION | `14732ce0a3a43759` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `MAR CPU a převodníky_pkey` | `btree` | `fid` | True | True | True | — |
| `idx_mar_cpu_prevodniky_pripojeno_v_racku` | `btree` | `"připojeno_v_racku"` | False | False | True | — |

Triggery včetně interních FK triggerů:

| Název | Čas | Událost | Úroveň | Režim | Interní | Funkce | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `RI_ConstraintTrigger_c_84964` | AFTER | INSERT | ROW | `O` | True | `pg_catalog.RI_FKey_check_ins()` | `c6a7cdc0c853ec1f` |
| `RI_ConstraintTrigger_c_84965` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_check_upd()` | `285e10a1b4b61e87` |
| `trg_mar_cpu_prevodniky_sync_location_from_rack` | BEFORE | INSERT, UPDATE | ROW | `O` | False | `evidence.sync_mar_cpu_prevodniky_location_from_rack()` | `0faf4e2a4051f979` |

### `evidence.MAR SKŘÍNĚ`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `fid` | `bigint` | True | — | — | `b76c7dee81973b75` |
| `místnost` | `character varying(15)` | False | — | — | — |
| `patro` | `character varying(15)` | False | — | — | — |
| `budova` | `character varying(15)` | False | — | — | — |
| `označení` | `character varying(15)` | False | — | — | — |
| `foto` | `character varying` | False | — | — | — |
| `mistnost_id` | `text` | False | — | `s` | `efd19b27b7e70aa5` |
| `geom` | `postgis.geometry(Polygon,3857)` | False | — | — | — |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `MAR SKŘÍNĚ_fid_not_null` | NOT NULL | `fid` | — | True | — | `3be7c61652b10307` |
| `MAR SKŘÍNĚ_pkey` | PK | `fid` | — | True | — | `908d57b295dd44b8` |
| `fyzicka_mistnost_fk` | FK | `budova, místnost` | `evidence.MÍSTNOSTI(budova, místnost)` | True | DELETE NO ACTION; UPDATE CASCADE | `72d7bdd6fcab913b` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `MAR SKŘÍNĚ_pkey` | `btree` | `fid` | True | True | True | — |

Triggery včetně interních FK triggerů:

| Název | Čas | Událost | Úroveň | Režim | Interní | Funkce | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `RI_ConstraintTrigger_c_188492` | AFTER | INSERT | ROW | `O` | True | `pg_catalog.RI_FKey_check_ins()` | `e87ceb7d03ba3019` |
| `RI_ConstraintTrigger_c_188493` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_check_upd()` | `d6835e58f26fab48` |
| `prazdne_umisteni_na_null` | BEFORE | INSERT, UPDATE | ROW | `O` | False | `evidence.trg_prazdne_umisteni_na_null()` | `f3715e3d19359435` |

### `evidence.MÍSTNOSTI`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `fid` | `bigint` | True | — | — | `149e1883a563a929` |
| `místnost` | `character varying(80)` | False | — | — | — |
| `patro` | `character varying(80)` | False | — | — | — |
| `budova` | `character varying(10)` | False | — | — | — |
| `nájemce` | `character varying(35)` | False | — | — | — |
| `popis` | `character varying` | False | — | — | — |
| `plocha` | `real` | False | — | — | — |
| `mistnost_id` | `text` | False | — | `s` | `efd19b27b7e70aa5` |
| `foto` | `character varying` | False | — | — | — |
| `geom` | `postgis.geometry(MultiPolygon,3857)` | False | — | — | — |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `MÍSTNOSTI_fid_not_null` | NOT NULL | `fid` | — | True | — | `3be7c61652b10307` |
| `MÍSTNOSTI_pkey` | PK | `fid` | — | True | — | `908d57b295dd44b8` |
| `MÍSTNOSTI_unique` | UNIQUE | `mistnost_id` | — | True | — | `79d4985a927eb637` |
| `mistnosti_budova_oznaceni` | UNIQUE | `budova, místnost` | — | True | — | `2c399a7bba538a63` |
| `mistnosti_oznaceni_bez_oddelovace` | CHECK | `budova, místnost` | — | True | — | `4a7876b9cc2ad4a6` |
| `mistnosti_umisteni_klic` | UNIQUE | `budova, místnost, mistnost_id` | — | True | — | `ca46f860ac483216` |
| `místnosti_budovy_fk` | FK | `budova` | `evidence.BUDOVY(budova)` | True | DELETE NO ACTION; UPDATE NO ACTION | `6cbc9e7c6739e5f6` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `MÍSTNOSTI_pkey` | `btree` | `fid` | True | True | True | — |
| `MÍSTNOSTI_unique` | `btree` | `mistnost_id` | True | False | True | — |
| `mistnosti_budova_oznaceni` | `btree` | `budova, "místnost"` | True | False | True | — |
| `mistnosti_umisteni_klic` | `btree` | `budova, "místnost", mistnost_id` | True | False | True | — |

Triggery včetně interních FK triggerů:

| Název | Čas | Událost | Úroveň | Režim | Interní | Funkce | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `RI_ConstraintTrigger_a_188355` | AFTER | DELETE | ROW | `O` | True | `pg_catalog.RI_FKey_noaction_del()` | `b150df3a6cac04a8` |
| `RI_ConstraintTrigger_a_188356` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_cascade_upd()` | `c967b65bbcc6874e` |
| `RI_ConstraintTrigger_a_188400` | AFTER | DELETE | ROW | `O` | True | `pg_catalog.RI_FKey_noaction_del()` | `858a565fe3b1d907` |
| `RI_ConstraintTrigger_a_188401` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_cascade_upd()` | `8e3b95c07a621d1a` |
| `RI_ConstraintTrigger_a_188405` | AFTER | DELETE | ROW | `O` | True | `pg_catalog.RI_FKey_noaction_del()` | `e8172a24c0a3619a` |
| `RI_ConstraintTrigger_a_188406` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_cascade_upd()` | `035cc11a78210d55` |
| `RI_ConstraintTrigger_a_188410` | AFTER | DELETE | ROW | `O` | True | `pg_catalog.RI_FKey_noaction_del()` | `668c0f5cb0c383c3` |
| `RI_ConstraintTrigger_a_188411` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_cascade_upd()` | `a33334c008ec992f` |
| `RI_ConstraintTrigger_a_188415` | AFTER | DELETE | ROW | `O` | True | `pg_catalog.RI_FKey_noaction_del()` | `518f6cb45e47adfd` |
| `RI_ConstraintTrigger_a_188416` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_cascade_upd()` | `8fae8e58e4bf2325` |
| `RI_ConstraintTrigger_a_188420` | AFTER | DELETE | ROW | `O` | True | `pg_catalog.RI_FKey_noaction_del()` | `a8d7661de1e71432` |
| `RI_ConstraintTrigger_a_188421` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_cascade_upd()` | `60aaab026ff6dbdc` |
| `RI_ConstraintTrigger_a_188425` | AFTER | DELETE | ROW | `O` | True | `pg_catalog.RI_FKey_noaction_del()` | `71d8565a668ec24e` |
| `RI_ConstraintTrigger_a_188426` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_cascade_upd()` | `8ad87ca54d3d1352` |
| `RI_ConstraintTrigger_a_188430` | AFTER | DELETE | ROW | `O` | True | `pg_catalog.RI_FKey_noaction_del()` | `24979b8dfce2e23a` |
| `RI_ConstraintTrigger_a_188431` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_cascade_upd()` | `6925c0d009d8fcd5` |
| `RI_ConstraintTrigger_a_188455` | AFTER | DELETE | ROW | `O` | True | `pg_catalog.RI_FKey_noaction_del()` | `6b5f795ca8f8baac` |
| `RI_ConstraintTrigger_a_188456` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_cascade_upd()` | `6c0f8258f9d38353` |
| `RI_ConstraintTrigger_a_188460` | AFTER | DELETE | ROW | `O` | True | `pg_catalog.RI_FKey_noaction_del()` | `b3745d1b5702ec4a` |
| `RI_ConstraintTrigger_a_188461` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_cascade_upd()` | `907f8187e760e6a8` |
| `RI_ConstraintTrigger_a_188465` | AFTER | DELETE | ROW | `O` | True | `pg_catalog.RI_FKey_noaction_del()` | `717ea9860275785a` |
| `RI_ConstraintTrigger_a_188466` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_cascade_upd()` | `f3f142a19ec53a3d` |
| `RI_ConstraintTrigger_a_188470` | AFTER | DELETE | ROW | `O` | True | `pg_catalog.RI_FKey_noaction_del()` | `8a855b3848ca0c59` |
| `RI_ConstraintTrigger_a_188471` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_cascade_upd()` | `ed08d40b9b68487c` |
| `RI_ConstraintTrigger_a_188475` | AFTER | DELETE | ROW | `O` | True | `pg_catalog.RI_FKey_noaction_del()` | `ad5e860948b1c0c0` |
| `RI_ConstraintTrigger_a_188476` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_cascade_upd()` | `b513c85ee2461ab8` |
| `RI_ConstraintTrigger_a_188480` | AFTER | DELETE | ROW | `O` | True | `pg_catalog.RI_FKey_noaction_del()` | `a8b3776e805bcc30` |
| `RI_ConstraintTrigger_a_188481` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_cascade_upd()` | `e689d936f926fd07` |
| `RI_ConstraintTrigger_a_188485` | AFTER | DELETE | ROW | `O` | True | `pg_catalog.RI_FKey_noaction_del()` | `366305fd91cc2930` |
| `RI_ConstraintTrigger_a_188486` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_cascade_upd()` | `26dd056675baba9f` |
| `RI_ConstraintTrigger_a_188490` | AFTER | DELETE | ROW | `O` | True | `pg_catalog.RI_FKey_noaction_del()` | `0ba42d4626ac3488` |
| `RI_ConstraintTrigger_a_188491` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_cascade_upd()` | `e61ed932345526b3` |
| `RI_ConstraintTrigger_a_188495` | AFTER | DELETE | ROW | `O` | True | `pg_catalog.RI_FKey_noaction_del()` | `4c8af7e827d1a94c` |
| `RI_ConstraintTrigger_a_188496` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_cascade_upd()` | `1ef09b0d25511776` |
| `RI_ConstraintTrigger_a_188500` | AFTER | DELETE | ROW | `O` | True | `pg_catalog.RI_FKey_noaction_del()` | `841725aad68e0f8d` |
| `RI_ConstraintTrigger_a_188501` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_cascade_upd()` | `9e2939c95928652d` |
| `RI_ConstraintTrigger_a_188505` | AFTER | DELETE | ROW | `O` | True | `pg_catalog.RI_FKey_noaction_del()` | `2c635a1c59cfb678` |
| `RI_ConstraintTrigger_a_188506` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_cascade_upd()` | `5126512e143b5bc8` |
| `RI_ConstraintTrigger_a_188510` | AFTER | DELETE | ROW | `O` | True | `pg_catalog.RI_FKey_noaction_del()` | `5286113e48188fce` |
| `RI_ConstraintTrigger_a_188511` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_cascade_upd()` | `a2e168b4c67f118a` |
| `RI_ConstraintTrigger_a_188515` | AFTER | DELETE | ROW | `O` | True | `pg_catalog.RI_FKey_noaction_del()` | `2eb899350e574164` |
| `RI_ConstraintTrigger_a_188516` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_cascade_upd()` | `66d9521480de6b5c` |
| `RI_ConstraintTrigger_a_188520` | AFTER | DELETE | ROW | `O` | True | `pg_catalog.RI_FKey_noaction_del()` | `ca1ee24798dd0ba2` |
| `RI_ConstraintTrigger_a_188521` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_cascade_upd()` | `872fe62a1e664e1d` |
| `RI_ConstraintTrigger_a_188525` | AFTER | DELETE | ROW | `O` | True | `pg_catalog.RI_FKey_noaction_del()` | `a5eb23bf3cb76bf5` |
| `RI_ConstraintTrigger_a_188526` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_cascade_upd()` | `d1232556b40ac6cc` |
| `RI_ConstraintTrigger_a_188530` | AFTER | DELETE | ROW | `O` | True | `pg_catalog.RI_FKey_noaction_del()` | `ad0cd6ff22052584` |
| `RI_ConstraintTrigger_a_188531` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_cascade_upd()` | `9296af1e16e4377e` |
| `RI_ConstraintTrigger_a_188535` | AFTER | DELETE | ROW | `O` | True | `pg_catalog.RI_FKey_noaction_del()` | `32167d8bb2c5e08d` |
| `RI_ConstraintTrigger_a_188536` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_cascade_upd()` | `b23573e4df57f135` |
| `RI_ConstraintTrigger_a_188540` | AFTER | DELETE | ROW | `O` | True | `pg_catalog.RI_FKey_noaction_del()` | `3515e66293f982d9` |
| `RI_ConstraintTrigger_a_188541` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_cascade_upd()` | `65ee4d696a21e37d` |
| `RI_ConstraintTrigger_a_188545` | AFTER | DELETE | ROW | `O` | True | `pg_catalog.RI_FKey_noaction_del()` | `a3863da568d21efe` |
| `RI_ConstraintTrigger_a_188546` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_cascade_upd()` | `26fe3d92bf06378a` |
| `RI_ConstraintTrigger_a_188550` | AFTER | DELETE | ROW | `O` | True | `pg_catalog.RI_FKey_noaction_del()` | `cb20c4ef11c4c09f` |
| `RI_ConstraintTrigger_a_188551` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_cascade_upd()` | `012f79660413e193` |
| `RI_ConstraintTrigger_a_188555` | AFTER | DELETE | ROW | `O` | True | `pg_catalog.RI_FKey_noaction_del()` | `910e21604dbedbdd` |
| `RI_ConstraintTrigger_a_188556` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_cascade_upd()` | `d837163420faa422` |
| `RI_ConstraintTrigger_a_188560` | AFTER | DELETE | ROW | `O` | True | `pg_catalog.RI_FKey_noaction_del()` | `bbf70bd7b1321190` |
| `RI_ConstraintTrigger_a_188561` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_cascade_upd()` | `976c2acb237fd1a3` |
| `RI_ConstraintTrigger_c_84773` | AFTER | INSERT | ROW | `O` | True | `pg_catalog.RI_FKey_check_ins()` | `557b315da1ed3e57` |
| `RI_ConstraintTrigger_c_84774` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_check_upd()` | `4c230895b86ed0a1` |
| `mistnosti_prirad_cekajici` | AFTER | INSERT, UPDATE | ROW | `O` | False | `evidence.trg_prirad_cekajici_umisteni()` | `93a925c6a2a3dad8` |
| `mistnosti_zamkni_parovani` | BEFORE | INSERT, DELETE, UPDATE | STATEMENT | `O` | False | `evidence.trg_zamkni_parovani_mistnosti()` | `293ee0a8a6f86d34` |
| `prazdne_umisteni_na_null` | BEFORE | INSERT, UPDATE | ROW | `O` | False | `evidence.trg_prazdne_umisteni_na_null()` | `334862d13c1f561c` |
| `prejmenuj_mistnost_plosiny` | AFTER | UPDATE | ROW | `O` | False | `evidence.trg_prejmenuj_mistnost_plosiny()` | `de62170d9285d66e` |

### `evidence.OPTICKÉ VANY`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `fid` | `bigint` | True | — | — | `94fbd1aae98fe73c` |
| `označení` | `character varying` | False | — | — | — |
| `rack` | `character varying` | False | — | — | — |
| `mod` | `character varying` | False | — | — | — |
| `počet_portů` | `bigint` | False | — | — | — |
| `obsazených` | `bigint` | False | — | — | — |
| `směr` | `character varying(10)` | False | — | — | — |
| `foto` | `character varying` | False | — | — | — |
| `budova` | `character varying` | False | — | — | — |
| `patro` | `character varying` | False | — | — | — |
| `místnost` | `character varying` | False | — | — | — |
| `geom` | `postgis.geometry(Point,3857)` | False | — | — | — |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `OPTICKÉ VANY_fid_not_null` | NOT NULL | `fid` | — | True | — | `3be7c61652b10307` |
| `OPTICKÉ VANY_pkey` | PK | `fid` | — | True | — | `908d57b295dd44b8` |
| `optické_vany_racky_fk` | FK | `rack` | `evidence.RACKY(označení)` | True | DELETE NO ACTION; UPDATE NO ACTION | `4fd05b26b030de54` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `OPTICKÉ VANY_pkey` | `btree` | `fid` | True | True | True | — |
| `idx_opticke_vany_rack` | `btree` | `rack` | False | False | True | — |

Triggery včetně interních FK triggerů:

| Název | Čas | Událost | Úroveň | Režim | Interní | Funkce | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `RI_ConstraintTrigger_c_84979` | AFTER | INSERT | ROW | `O` | True | `pg_catalog.RI_FKey_check_ins()` | `bfa836a02ceb1f5c` |
| `RI_ConstraintTrigger_c_84980` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_check_upd()` | `437e39fac4d583dc` |
| `trg_opticke_vany_sync_location_from_rack` | BEFORE | INSERT, UPDATE | ROW | `O` | False | `evidence.sync_opticke_vany_location_from_rack()` | `0fc6b22b599bafe5` |

### `evidence.PATRA`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `fid` | `integer` | True | — | — | `c5e310dbcff7365b` |
| `budova` | `character varying(10)` | True | — | — | — |
| `patro` | `text` | True | — | — | — |
| `poradi` | `integer` | True | — | — | — |
| `popis` | `text` | False | — | — | — |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `PATRA_budova_not_null` | NOT NULL | `budova` | — | True | — | `3d90113258f71458` |
| `PATRA_id_not_null` | NOT NULL | `fid` | — | True | — | `3be7c61652b10307` |
| `PATRA_patro_not_null` | NOT NULL | `patro` | — | True | — | `e69eda0887268347` |
| `PATRA_pkey` | PK | `fid` | — | True | — | `908d57b295dd44b8` |
| `PATRA_poradi_not_null` | NOT NULL | `poradi` | — | True | — | `d12f259acdcdbefa` |
| `patra_budovy_fk` | FK | `budova` | `evidence.BUDOVY(budova)` | True | DELETE RESTRICT; UPDATE CASCADE | `b39d1b2b7190f199` |
| `patra_unique` | UNIQUE | `budova, patro` | — | True | — | `3e91e9313963a248` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `PATRA_pkey` | `btree` | `fid` | True | True | True | — |
| `patra_unique` | `btree` | `budova, patro` | True | False | True | — |

Triggery včetně interních FK triggerů:

| Název | Čas | Událost | Úroveň | Režim | Interní | Funkce | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `RI_ConstraintTrigger_c_84824` | AFTER | INSERT | ROW | `O` | True | `pg_catalog.RI_FKey_check_ins()` | `62e67afab497e343` |
| `RI_ConstraintTrigger_c_84825` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_check_upd()` | `ed950089facc9352` |

### `evidence.PLYNOVÁ ZAŘÍZENÍ`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `fid` | `bigint` | True | — | — | `4f266a4b91390fff` |
| `výrobce` | `character varying(15)` | False | — | — | — |
| `druh` | `character varying(15)` | False | — | — | — |
| `typ` | `character varying(30)` | False | — | — | — |
| `výrobní_číslo` | `character varying` | False | — | — | — |
| `výkon` | `numeric` | False | — | — | — |
| `místnost` | `character varying(10)` | False | — | — | — |
| `patro` | `character varying(10)` | False | — | — | — |
| `budova` | `character varying(10)` | False | — | — | — |
| `spalinova_cesta_id` | `character varying(10)` | False | — | — | — |
| `foto` | `character varying` | False | — | — | — |
| `mistnost_id` | `text` | False | — | `s` | `efd19b27b7e70aa5` |
| `node_id` | `bigint` | False | — | — | — |
| `bez_plynu` | `boolean` | False | — | — | `b5bea41b6c623f7c` |
| `zdroj_tepla_id` | `text` | False | — | — | — |
| `geom` | `postgis.geometry(Polygon,3857)` | False | — | — | — |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `PLYNOVÁ ZAŘÍZENÍ_fid_not_null` | NOT NULL | `fid` | — | True | — | `3be7c61652b10307` |
| `PLYNOVÁ ZAŘÍZENÍ_pkey` | PK | `fid` | — | True | — | `908d57b295dd44b8` |
| `fyzicka_mistnost_fk` | FK | `budova, místnost` | `evidence.MÍSTNOSTI(budova, místnost)` | True | DELETE NO ACTION; UPDATE CASCADE | `72d7bdd6fcab913b` |
| `plynová_zařízení_plynovodni_uzly_fk` | FK | `node_id` | `evidence.plynovodni_uzly(node_id)` | True | DELETE SET NULL; UPDATE CASCADE | `73121d88665b2186` |
| `plynová_zařízení_spalinové_cesty_fk` | FK | `spalinova_cesta_id` | `evidence.SPALINOVÉ CESTY(spalinova_cesta_id)` | True | DELETE SET NULL; UPDATE CASCADE | `1aa42b1864b5e9ae` |
| `plynová_zařízení_zdroje_tepla_fk` | FK | `zdroj_tepla_id` | `evidence.ZDROJE_TEPLA(zdroj_tepla_id)` | True | DELETE SET NULL; UPDATE CASCADE | `27f2eb839abd2b6b` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `PLYNOVÁ ZAŘÍZENÍ_pkey` | `btree` | `fid` | True | True | True | — |
| `plynova_zarizeni_mistnost_id_idx` | `btree` | `mistnost_id` | False | False | True | — |
| `plynova_zarizeni_node_id_idx` | `btree` | `node_id` | False | False | True | — |
| `plynova_zarizeni_spalinova_cesta_id_idx` | `btree` | `spalinova_cesta_id` | False | False | True | — |
| `plynova_zarizeni_zdroj_tepla_id_idx` | `btree` | `zdroj_tepla_id` | False | False | True | — |
| `plynová_zařízení_node_id_idx` | `btree` | `node_id` | False | False | True | — |

Triggery včetně interních FK triggerů:

| Název | Čas | Událost | Úroveň | Režim | Interní | Funkce | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `RI_ConstraintTrigger_c_188497` | AFTER | INSERT | ROW | `O` | True | `pg_catalog.RI_FKey_check_ins()` | `edadaa6958f5d773` |
| `RI_ConstraintTrigger_c_188498` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_check_upd()` | `1f75b28b157fccec` |
| `RI_ConstraintTrigger_c_91845` | AFTER | INSERT | ROW | `O` | True | `pg_catalog.RI_FKey_check_ins()` | `9854c8e10601b9ac` |
| `RI_ConstraintTrigger_c_91846` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_check_upd()` | `4e2e91a4f93dd688` |
| `RI_ConstraintTrigger_c_91853` | AFTER | INSERT | ROW | `O` | True | `pg_catalog.RI_FKey_check_ins()` | `f55ad9d4ab2754bc` |
| `RI_ConstraintTrigger_c_91854` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_check_upd()` | `e0c5116903d07dc3` |
| `RI_ConstraintTrigger_c_91858` | AFTER | INSERT | ROW | `O` | True | `pg_catalog.RI_FKey_check_ins()` | `5010101e471b0684` |
| `RI_ConstraintTrigger_c_91859` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_check_upd()` | `e31e63136a842efb` |
| `prazdne_umisteni_na_null` | BEFORE | INSERT, UPDATE | ROW | `O` | False | `evidence.trg_prazdne_umisteni_na_null()` | `c4b0b596519a359b` |
| `trg_recompute_plynova_zarizeni_from_zarizeni` | AFTER | INSERT, DELETE, UPDATE | STATEMENT | `O` | False | `evidence.trg_recompute_plynova_zarizeni_from_zarizeni()` | `cde59ac3468133ad` |
| `trg_recompute_topeni_from_plynova_zarizeni` | AFTER | INSERT, DELETE, UPDATE | STATEMENT | `O` | False | `evidence.trg_recompute_topeni_network()` | `24cb08f63eb91fb2` |

### `evidence.POSUVNÉ DVEŘE`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `fid` | `bigint` | True | — | — | `3ef5a18b2e6d4e3e` |
| `výrobní_číslo` | `character varying` | False | — | — | — |
| `místnost` | `character varying` | False | — | — | — |
| `patro` | `character varying` | False | — | — | — |
| `budova` | `character varying` | False | — | — | — |
| `servisní_číslo` | `bigint` | False | — | — | — |
| `foto` | `character varying` | False | — | — | — |
| `výrobce` | `character varying(100)` | False | — | — | — |
| `mistnost_id` | `text` | False | — | `s` | `efd19b27b7e70aa5` |
| `geom` | `postgis.geometry(Polygon,3857)` | False | — | — | — |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `POSUVNÉ DVEŘE_pkey` | PK | `fid` | — | True | — | `908d57b295dd44b8` |
| `SEKČNÍ VRATA_fid_not_null` | NOT NULL | `fid` | — | True | — | `3be7c61652b10307` |
| `fyzicka_mistnost_fk` | FK | `budova, místnost` | `evidence.MÍSTNOSTI(budova, místnost)` | True | DELETE NO ACTION; UPDATE CASCADE | `72d7bdd6fcab913b` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `POSUVNÉ DVEŘE_pkey` | `btree` | `fid` | True | True | True | — |

Triggery včetně interních FK triggerů:

| Název | Čas | Událost | Úroveň | Režim | Interní | Funkce | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `RI_ConstraintTrigger_c_188502` | AFTER | INSERT | ROW | `O` | True | `pg_catalog.RI_FKey_check_ins()` | `7ad32d1ddc521614` |
| `RI_ConstraintTrigger_c_188503` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_check_upd()` | `20b091f94513377c` |
| `prazdne_umisteni_na_null` | BEFORE | INSERT, UPDATE | ROW | `O` | False | `evidence.trg_prazdne_umisteni_na_null()` | `cc5643bce4922f96` |

### `evidence.POŽÁRNÍ ROLETY`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `fid` | `bigint` | True | — | — | `13a397a7ed3d82db` |
| `geom` | `postgis.geometry(Polygon,3857)` | False | — | — | — |
| `výrobní_číslo` | `character varying` | False | — | — | — |
| `místnost` | `character varying` | False | — | — | — |
| `patro` | `character varying` | False | — | — | — |
| `budova` | `character varying` | False | — | — | — |
| `servisní_číslo` | `bigint` | False | — | — | — |
| `typ` | `character varying(20)` | False | — | — | — |
| `foto` | `character varying` | False | — | — | — |
| `výrobce` | `character varying(20)` | False | — | — | — |
| `požární odolnost` | `character varying(50)` | False | — | — | — |
| `mistnost_id` | `text` | False | — | `s` | `efd19b27b7e70aa5` |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `POŽÁRNÍ ROLETY_fid_not_null` | NOT NULL | `fid` | — | True | — | `3be7c61652b10307` |
| `POŽÁRNÍ ROLETY_pkey` | PK | `fid` | — | True | — | `908d57b295dd44b8` |
| `fyzicka_mistnost_fk` | FK | `budova, místnost` | `evidence.MÍSTNOSTI(budova, místnost)` | True | DELETE NO ACTION; UPDATE CASCADE | `72d7bdd6fcab913b` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `POŽÁRNÍ ROLETY_pkey` | `btree` | `fid` | True | True | True | — |

Triggery včetně interních FK triggerů:

| Název | Čas | Událost | Úroveň | Režim | Interní | Funkce | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `RI_ConstraintTrigger_c_188507` | AFTER | INSERT | ROW | `O` | True | `pg_catalog.RI_FKey_check_ins()` | `e34ab54c92e61c9c` |
| `RI_ConstraintTrigger_c_188508` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_check_upd()` | `517826e656a3abc5` |
| `prazdne_umisteni_na_null` | BEFORE | INSERT, UPDATE | ROW | `O` | False | `evidence.trg_prazdne_umisteni_na_null()` | `5e105648382ece78` |

### `evidence.RACKY`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `fid` | `bigint` | True | — | — | `81bfcee0455be864` |
| `označení` | `character varying` | False | — | — | — |
| `typ` | `character varying` | False | — | — | — |
| `počet_U` | `bigint` | False | — | — | — |
| `obsazených` | `bigint` | False | — | — | — |
| `místnost` | `character varying` | False | — | — | — |
| `patro` | `character varying` | False | — | — | — |
| `budova` | `character varying` | False | — | — | — |
| `foto` | `text` | False | — | — | — |
| `mistnost_id` | `text` | False | — | — | — |
| `dokumenty` | `text` | False | — | — | — |
| `geom` | `postgis.geometry(Polygon,3857)` | False | — | — | — |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `RACKY_fid_not_null` | NOT NULL | `fid` | — | True | — | `3be7c61652b10307` |
| `RACKY_pkey` | PK | `fid` | — | True | — | `908d57b295dd44b8` |
| `racky_unique` | UNIQUE | `označení` | — | True | — | `b93529ae51a83c6e` |
| `umisteni_mistnosti_fk` | FK | `budova, místnost, mistnost_id` | `evidence.MÍSTNOSTI(budova, místnost, mistnost_id)` | True | DELETE NO ACTION; UPDATE CASCADE | `718dadc8f1f5bb08` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `RACKY_pkey` | `btree` | `fid` | True | True | True | — |
| `racky_unique` | `btree` | `"označení"` | True | False | True | — |

Triggery včetně interních FK triggerů:

| Název | Čas | Událost | Úroveň | Režim | Interní | Funkce | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `RI_ConstraintTrigger_a_84962` | AFTER | DELETE | ROW | `O` | True | `pg_catalog.RI_FKey_noaction_del()` | `a7b7429f56213b3e` |
| `RI_ConstraintTrigger_a_84963` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_noaction_upd()` | `841af393d929abae` |
| `RI_ConstraintTrigger_a_84977` | AFTER | DELETE | ROW | `O` | True | `pg_catalog.RI_FKey_noaction_del()` | `5007380b9aaf7e1a` |
| `RI_ConstraintTrigger_a_84978` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_noaction_upd()` | `75286f47c5a243b9` |
| `RI_ConstraintTrigger_a_84982` | AFTER | DELETE | ROW | `O` | True | `pg_catalog.RI_FKey_noaction_del()` | `a572263bfcb00920` |
| `RI_ConstraintTrigger_a_84983` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_noaction_upd()` | `1a93ed0c356e3a51` |
| `RI_ConstraintTrigger_c_188357` | AFTER | INSERT | ROW | `O` | True | `pg_catalog.RI_FKey_check_ins()` | `c6cb1e8b84e90fdc` |
| `RI_ConstraintTrigger_c_188358` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_check_upd()` | `b80fb4a293a35d20` |
| `trg_racky_propagate_mar_cpu_prevodniky_location` | AFTER | UPDATE | ROW | `O` | False | `evidence.propagate_racky_location_to_mar_cpu_prevodniky()` | `ea1cf695719988c9` |
| `trg_racky_propagate_opticke_vany_location` | AFTER | UPDATE | ROW | `O` | False | `evidence.propagate_racky_location_to_opticke_vany()` | `4b1b49943ac91076` |
| `trg_racky_propagate_switche_location` | AFTER | UPDATE | ROW | `O` | False | `evidence.propagate_racky_location_to_switche()` | `3299112282f80405` |
| `umisteni_dopln_mistnost_id` | BEFORE | INSERT, UPDATE | ROW | `O` | False | `evidence.trg_dopln_mistnost_id()` | `b8241d2eba55b63b` |
| `umisteni_zamkni_parovani` | BEFORE | INSERT, UPDATE | STATEMENT | `O` | False | `evidence.trg_zamkni_parovani_mistnosti()` | `8910d2bbd4f87688` |

### `evidence.RADIÁTORY`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `fid` | `bigint` | True | — | — | `82f513d39b04a874` |
| `místnost` | `character varying(15)` | False | — | — | — |
| `patro` | `character varying(15)` | False | — | — | — |
| `budova` | `character varying(15)` | False | — | — | — |
| `mistnost_id` | `text` | False | — | `s` | `efd19b27b7e70aa5` |
| `topny_okruh` | `text` | False | — | — | — |
| `node_id_privod` | `bigint` | False | — | — | — |
| `node_id_zpatecka` | `bigint` | False | — | — | — |
| `bez_tepla` | `boolean` | True | — | — | `b5bea41b6c623f7c` |
| `foto` | `character varying` | False | — | — | — |
| `geom` | `postgis.geometry(Polygon,3857)` | False | — | — | — |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `RADIÁTORY_bez_tepla_not_null` | NOT NULL | `bez_tepla` | — | True | — | `d300d5d8b4b8180d` |
| `RADIÁTORY_fid_not_null` | NOT NULL | `fid` | — | True | — | `3be7c61652b10307` |
| `RADIÁTORY_pkey` | PK | `fid` | — | True | — | `908d57b295dd44b8` |
| `fyzicka_mistnost_fk` | FK | `budova, místnost` | `evidence.MÍSTNOSTI(budova, místnost)` | True | DELETE NO ACTION; UPDATE CASCADE | `72d7bdd6fcab913b` |
| `radiatory_privod_zpatecka_diff_chk` | CHECK | `node_id_privod, node_id_zpatecka` | — | True | — | `390c2a18d8f7baec` |
| `radiátory_node_id_privod_fk` | FK | `node_id_privod` | `evidence.topeni_uzly(node_id)` | True | DELETE SET NULL; UPDATE CASCADE | `323fde045c414779` |
| `radiátory_node_id_zpatecka_fk` | FK | `node_id_zpatecka` | `evidence.topeni_uzly(node_id)` | True | DELETE SET NULL; UPDATE CASCADE | `20f6a3b393f88df3` |
| `radiátory_topne_okruhy_fk` | FK | `topny_okruh` | `evidence.TOPNE_OKRUHY(topny_okruh)` | True | DELETE SET NULL; UPDATE CASCADE | `2bd92b7e1a764825` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `RADIÁTORY_pkey` | `btree` | `fid` | True | True | True | — |
| `radiatory_bez_tepla_idx` | `btree` | `bez_tepla` | False | False | True | — |
| `radiatory_geom_gix` | `gist` | `geom` | False | False | True | — |
| `radiatory_node_id_privod_idx` | `btree` | `node_id_privod` | False | False | True | — |
| `radiatory_node_id_zpatecka_idx` | `btree` | `node_id_zpatecka` | False | False | True | — |
| `radiatory_topny_okruh_idx` | `btree` | `topny_okruh` | False | False | True | — |

Triggery včetně interních FK triggerů:

| Název | Čas | Událost | Úroveň | Režim | Interní | Funkce | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `RI_ConstraintTrigger_c_188512` | AFTER | INSERT | ROW | `O` | True | `pg_catalog.RI_FKey_check_ins()` | `81bce591f4af3fcb` |
| `RI_ConstraintTrigger_c_188513` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_check_upd()` | `bb78dafe2611adeb` |
| `RI_ConstraintTrigger_c_91998` | AFTER | INSERT | ROW | `O` | True | `pg_catalog.RI_FKey_check_ins()` | `0816da4bb1a939a3` |
| `RI_ConstraintTrigger_c_91999` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_check_upd()` | `0eb43d86d8e676f5` |
| `RI_ConstraintTrigger_c_92003` | AFTER | INSERT | ROW | `O` | True | `pg_catalog.RI_FKey_check_ins()` | `303eecd58256255e` |
| `RI_ConstraintTrigger_c_92004` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_check_upd()` | `dbe54a777ef22ed9` |
| `RI_ConstraintTrigger_c_92008` | AFTER | INSERT | ROW | `O` | True | `pg_catalog.RI_FKey_check_ins()` | `87539d0c673fabd4` |
| `RI_ConstraintTrigger_c_92009` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_check_upd()` | `740443012551564a` |
| `prazdne_umisteni_na_null` | BEFORE | INSERT, UPDATE | ROW | `O` | False | `evidence.trg_prazdne_umisteni_na_null()` | `3536d1ca2e55eccd` |
| `trg_fill_radiatory` | BEFORE | INSERT, UPDATE | ROW | `O` | False | `evidence.trg_fill_radiatory()` | `6e1101d04041c591` |
| `trg_recompute_topeni_from_radiatory` | AFTER | INSERT, DELETE, UPDATE | STATEMENT | `O` | False | `evidence.trg_recompute_topeni_network()` | `ea0fa1ac269a6639` |

### `evidence.ROZVODOVÉ SKŘÍNĚ`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `fid` | `bigint` | True | — | — | `2e95b1e68744cd26` |
| `místnost` | `character varying(15)` | False | — | — | — |
| `patro` | `character varying(15)` | False | — | — | — |
| `budova` | `character varying(15)` | False | — | — | — |
| `označení` | `character varying(15)` | False | — | — | — |
| `foto` | `character varying` | False | — | — | — |
| `mistnost_id` | `text` | False | — | `s` | `efd19b27b7e70aa5` |
| `geom` | `postgis.geometry(Polygon,3857)` | False | — | — | — |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `ROZVODOVÉ SKŘÍNĚ_fid_not_null` | NOT NULL | `fid` | — | True | — | `3be7c61652b10307` |
| `ROZVODOVÉ SKŘÍNĚ_pkey` | PK | `fid` | — | True | — | `908d57b295dd44b8` |
| `fyzicka_mistnost_fk` | FK | `budova, místnost` | `evidence.MÍSTNOSTI(budova, místnost)` | True | DELETE NO ACTION; UPDATE CASCADE | `72d7bdd6fcab913b` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `ROZVODOVÉ SKŘÍNĚ_pkey` | `btree` | `fid` | True | True | True | — |

Triggery včetně interních FK triggerů:

| Název | Čas | Událost | Úroveň | Režim | Interní | Funkce | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `RI_ConstraintTrigger_c_188517` | AFTER | INSERT | ROW | `O` | True | `pg_catalog.RI_FKey_check_ins()` | `9e95b89f40b21404` |
| `RI_ConstraintTrigger_c_188518` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_check_upd()` | `c58e92cbdec1d8fa` |
| `prazdne_umisteni_na_null` | BEFORE | INSERT, UPDATE | ROW | `O` | False | `evidence.trg_prazdne_umisteni_na_null()` | `3736c82717a80d5a` |

### `evidence.RYCHLOBĚŽNÉ ROLETY`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `fid` | `bigint` | True | — | — | `7de8926d43c7a895` |
| `výrobní_číslo` | `character varying` | False | — | — | — |
| `místnost` | `character varying` | False | — | — | — |
| `patro` | `character varying` | False | — | — | — |
| `budova` | `character varying` | False | — | — | — |
| `servisní_číslo` | `bigint` | False | — | — | — |
| `typ` | `character varying(20)` | False | — | — | — |
| `foto` | `character varying` | False | — | — | — |
| `výrobce` | `character varying(20)` | False | — | — | — |
| `mistnost_id` | `text` | False | — | `s` | `efd19b27b7e70aa5` |
| `geom` | `postgis.geometry(Polygon,3857)` | False | — | — | — |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `RYCHLOBĚŽNÉ ROLETY_fid_not_null` | NOT NULL | `fid` | — | True | — | `3be7c61652b10307` |
| `RYCHLOBĚŽNÉ ROLETY_pkey` | PK | `fid` | — | True | — | `908d57b295dd44b8` |
| `fyzicka_mistnost_fk` | FK | `budova, místnost` | `evidence.MÍSTNOSTI(budova, místnost)` | True | DELETE NO ACTION; UPDATE CASCADE | `72d7bdd6fcab913b` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `RYCHLOBĚŽNÉ ROLETY_pkey` | `btree` | `fid` | True | True | True | — |

Triggery včetně interních FK triggerů:

| Název | Čas | Událost | Úroveň | Režim | Interní | Funkce | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `RI_ConstraintTrigger_c_188522` | AFTER | INSERT | ROW | `O` | True | `pg_catalog.RI_FKey_check_ins()` | `a1df09d0e3c9a053` |
| `RI_ConstraintTrigger_c_188523` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_check_upd()` | `1ee7a5c9567195b8` |
| `prazdne_umisteni_na_null` | BEFORE | INSERT, UPDATE | ROW | `O` | False | `evidence.trg_prazdne_umisteni_na_null()` | `fcfc9ce9f96f30a3` |

### `evidence.SEKČNÍ VRATA`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `fid` | `bigint` | True | — | — | `2a4a25e7e1a4e18c` |
| `výrobní_číslo` | `character varying` | False | — | — | — |
| `místnost` | `character varying` | False | — | — | — |
| `patro` | `character varying` | False | — | — | — |
| `budova` | `character varying` | False | — | — | — |
| `servisní_číslo` | `bigint` | False | — | — | — |
| `foto` | `character varying` | False | — | — | — |
| `výrobce` | `character varying(100)` | False | — | — | — |
| `mistnost_id` | `text` | False | — | `s` | `efd19b27b7e70aa5` |
| `geom` | `postgis.geometry(Polygon,3857)` | False | — | — | — |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `SEKČNÍ VRATA_fid_not_null` | NOT NULL | `fid` | — | True | — | `3be7c61652b10307` |
| `SEKČNÍ VRATA_pkey` | PK | `fid` | — | True | — | `908d57b295dd44b8` |
| `fyzicka_mistnost_fk` | FK | `budova, místnost` | `evidence.MÍSTNOSTI(budova, místnost)` | True | DELETE NO ACTION; UPDATE CASCADE | `72d7bdd6fcab913b` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `SEKČNÍ VRATA_pkey` | `btree` | `fid` | True | True | True | — |

Triggery včetně interních FK triggerů:

| Název | Čas | Událost | Úroveň | Režim | Interní | Funkce | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `RI_ConstraintTrigger_c_188527` | AFTER | INSERT | ROW | `O` | True | `pg_catalog.RI_FKey_check_ins()` | `b2ebd1cb35343b7b` |
| `RI_ConstraintTrigger_c_188528` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_check_upd()` | `8f59d36974b19912` |
| `prazdne_umisteni_na_null` | BEFORE | INSERT, UPDATE | ROW | `O` | False | `evidence.trg_prazdne_umisteni_na_null()` | `2d7c73ea6bfd85d1` |

### `evidence.SPALINOVÉ CESTY`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `fid` | `bigint` | True | — | — | `1f8e4627cf784c90` |
| `místnost` | `character varying(15)` | False | — | — | — |
| `budova` | `character varying(15)` | False | — | — | — |
| `patro` | `character varying(5)` | False | — | — | — |
| `spalinova_cesta_id` | `character varying(10)` | False | — | — | — |
| `mistnost_id` | `text` | False | — | `s` | `efd19b27b7e70aa5` |
| `foto` | `character varying` | False | — | — | — |
| `geom` | `postgis.geometry(CurvePolygon,3857)` | False | — | — | — |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `SPALINOVÉ CESTY_fid_not_null` | NOT NULL | `fid` | — | True | — | `3be7c61652b10307` |
| `SPALINOVÉ CESTY_pkey` | PK | `fid` | — | True | — | `908d57b295dd44b8` |
| `fyzicka_mistnost_fk` | FK | `budova, místnost` | `evidence.MÍSTNOSTI(budova, místnost)` | True | DELETE NO ACTION; UPDATE CASCADE | `72d7bdd6fcab913b` |
| `spalinové_cesty_unique` | UNIQUE | `spalinova_cesta_id` | — | True | — | `c9e1486bedc206d7` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `SPALINOVÉ CESTY_pkey` | `btree` | `fid` | True | True | True | — |
| `spalinové_cesty_unique` | `btree` | `spalinova_cesta_id` | True | False | True | — |

Triggery včetně interních FK triggerů:

| Název | Čas | Událost | Úroveň | Režim | Interní | Funkce | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `RI_ConstraintTrigger_a_91856` | AFTER | DELETE | ROW | `O` | True | `pg_catalog.RI_FKey_setnull_del()` | `4cdc80c6256449b8` |
| `RI_ConstraintTrigger_a_91857` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_cascade_upd()` | `6cde53ea9052dce3` |
| `RI_ConstraintTrigger_c_188532` | AFTER | INSERT | ROW | `O` | True | `pg_catalog.RI_FKey_check_ins()` | `228f73bdee0dd2ee` |
| `RI_ConstraintTrigger_c_188533` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_check_upd()` | `854e8aadff970334` |
| `prazdne_umisteni_na_null` | BEFORE | INSERT, UPDATE | ROW | `O` | False | `evidence.trg_prazdne_umisteni_na_null()` | `fb20fd71873f7e16` |

### `evidence.SWITCHE`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `fid` | `bigint` | True | — | — | `181fa91fa2ee88e3` |
| `označení` | `character varying` | False | — | — | — |
| `rack` | `character varying` | False | — | — | — |
| `POE` | `boolean` | False | — | — | — |
| `počet_portů` | `bigint` | False | — | — | — |
| `obsazených` | `bigint` | False | — | — | — |
| `VLAN` | `bigint` | False | — | — | — |
| `foto` | `character varying` | False | — | — | — |
| `budova` | `character varying` | False | — | — | — |
| `patro` | `character varying` | False | — | — | — |
| `místnost` | `character varying` | False | — | — | — |
| `geom` | `postgis.geometry(Point,3857)` | False | — | — | — |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `SWITCHE_fid_not_null` | NOT NULL | `fid` | — | True | — | `3be7c61652b10307` |
| `SWITCHE_pkey` | PK | `fid` | — | True | — | `908d57b295dd44b8` |
| `switche_racky_fk` | FK | `rack` | `evidence.RACKY(označení)` | True | DELETE NO ACTION; UPDATE NO ACTION | `4fd05b26b030de54` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `SWITCHE_pkey` | `btree` | `fid` | True | True | True | — |
| `idx_switche_rack` | `btree` | `rack` | False | False | True | — |

Triggery včetně interních FK triggerů:

| Název | Čas | Událost | Úroveň | Režim | Interní | Funkce | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `RI_ConstraintTrigger_c_84984` | AFTER | INSERT | ROW | `O` | True | `pg_catalog.RI_FKey_check_ins()` | `0a03c551fa00f75b` |
| `RI_ConstraintTrigger_c_84985` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_check_upd()` | `4bacfc15f85be566` |
| `trg_switche_sync_location_from_rack` | BEFORE | INSERT, UPDATE | ROW | `O` | False | `evidence.sync_switche_location_from_rack()` | `08b40fbbbffc711f` |

### `evidence.TLAKOVÉ NÁDOBY`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `fid` | `bigint` | True | — | — | `810684946b65c156` |
| `objem` | `bigint` | False | — | — | — |
| `foto` | `text` | False | — | — | — |
| `výrobní_číslo` | `character varying` | False | — | — | — |
| `výrobce` | `character varying(50)` | False | — | — | — |
| `budova` | `character varying(20)` | False | — | — | — |
| `patro` | `character varying(10)` | False | — | — | — |
| `místnost` | `character varying(20)` | False | — | — | — |
| `mistnost_id` | `text` | False | — | `s` | `efd19b27b7e70aa5` |
| `geom` | `postgis.geometry(Point,3857)` | False | — | — | — |
| `označení` | `character varying(20)` | False | — | — | — |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `TLAKOVÉ NÁDOBY_fid_not_null` | NOT NULL | `fid` | — | True | — | `3be7c61652b10307` |
| `TLAKOVÉ NÁDOBY_pkey` | PK | `fid` | — | True | — | `908d57b295dd44b8` |
| `fyzicka_mistnost_fk` | FK | `budova, místnost` | `evidence.MÍSTNOSTI(budova, místnost)` | True | DELETE NO ACTION; UPDATE CASCADE | `72d7bdd6fcab913b` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `TLAKOVÉ NÁDOBY_pkey` | `btree` | `fid` | True | True | True | — |

Triggery včetně interních FK triggerů:

| Název | Čas | Událost | Úroveň | Režim | Interní | Funkce | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `RI_ConstraintTrigger_c_188537` | AFTER | INSERT | ROW | `O` | True | `pg_catalog.RI_FKey_check_ins()` | `dcc54e54a70680ad` |
| `RI_ConstraintTrigger_c_188538` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_check_upd()` | `3bbd0cca1b854b07` |
| `prazdne_umisteni_na_null` | BEFORE | INSERT, UPDATE | ROW | `O` | False | `evidence.trg_prazdne_umisteni_na_null()` | `2e80e72307ba8eec` |

### `evidence.TOPNE_OKRUHY`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `topny_okruh` | `text` | True | — | — | — |
| `nazev` | `text` | True | — | — | — |
| `popis` | `text` | False | — | — | — |
| `budova` | `character varying(10)` | False | — | — | — |
| `mereno_kalorimetrem` | `text` | False | — | — | — |
| `start_node_id` | `bigint` | False | — | — | — |
| `bez_tepla` | `boolean` | False | — | — | `b5bea41b6c623f7c` |
| `zdroj_tepla_id` | `text` | False | — | — | — |
| `end_node_id` | `bigint` | False | — | — | — |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `TOPNE_OKRUHY_nazev_not_null` | NOT NULL | `nazev` | — | True | — | `77fffb4df69f48c5` |
| `TOPNE_OKRUHY_pkey` | PK | `topny_okruh` | — | True | — | `adffc86b5fa9294f` |
| `TOPNE_OKRUHY_topny_okruh_not_null` | NOT NULL | `topny_okruh` | — | True | — | `262090d018b971ff` |
| `topne_okruhy_budovy_fk` | FK | `budova` | `evidence.BUDOVY(budova)` | True | DELETE SET NULL; UPDATE CASCADE | `775a0b1d65826f40` |
| `topne_okruhy_end_node_id_fk` | FK | `end_node_id` | `evidence.topeni_uzly(node_id)` | True | DELETE SET NULL; UPDATE CASCADE | `07599826316ef2d7` |
| `topne_okruhy_start_end_diff_chk` | CHECK | `start_node_id, end_node_id` | — | True | — | `472105ef9880dd45` |
| `topne_okruhy_start_node_id_fk` | FK | `start_node_id` | `evidence.topeni_uzly(node_id)` | True | DELETE SET NULL; UPDATE CASCADE | `2e1e9a9555aac35e` |
| `topne_okruhy_unique` | UNIQUE | `mereno_kalorimetrem` | — | True | — | `76677cb7dddcdeb5` |
| `topne_okruhy_zdroje_tepla_fk` | FK | `zdroj_tepla_id` | `evidence.ZDROJE_TEPLA(zdroj_tepla_id)` | True | DELETE SET NULL; UPDATE CASCADE | `27f2eb839abd2b6b` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `TOPNE_OKRUHY_pkey` | `btree` | `topny_okruh` | True | True | True | — |
| `topne_okruhy_budova_idx` | `btree` | `budova` | False | False | True | — |
| `topne_okruhy_mereno_kalorimetrem_idx` | `btree` | `mereno_kalorimetrem` | False | False | True | — |
| `topne_okruhy_node_id_idx` | `btree` | `start_node_id` | False | False | True | — |
| `topne_okruhy_unique` | `btree` | `mereno_kalorimetrem` | True | False | True | — |
| `topne_okruhy_zdroj_tepla_id_idx` | `btree` | `zdroj_tepla_id` | False | False | True | — |

Triggery včetně interních FK triggerů:

| Název | Čas | Událost | Úroveň | Režim | Interní | Funkce | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `RI_ConstraintTrigger_a_105364` | AFTER | DELETE | ROW | `O` | True | `pg_catalog.RI_FKey_noaction_del()` | `761a5bbb3b1cd7c1` |
| `RI_ConstraintTrigger_a_105365` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_noaction_upd()` | `ee88da03e2e901fd` |
| `RI_ConstraintTrigger_a_180147` | AFTER | DELETE | ROW | `O` | True | `pg_catalog.RI_FKey_noaction_del()` | `3261ff90e63668ec` |
| `RI_ConstraintTrigger_a_180148` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_noaction_upd()` | `ec3f09604d39844d` |
| `RI_ConstraintTrigger_a_91930` | AFTER | DELETE | ROW | `O` | True | `pg_catalog.RI_FKey_setnull_del()` | `9b757ea6086c9375` |
| `RI_ConstraintTrigger_a_91931` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_cascade_upd()` | `a716368d42cc4894` |
| `RI_ConstraintTrigger_a_91961` | AFTER | DELETE | ROW | `O` | True | `pg_catalog.RI_FKey_setnull_del()` | `82e4489c426737ca` |
| `RI_ConstraintTrigger_a_91962` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_cascade_upd()` | `166fc1643a945063` |
| `RI_ConstraintTrigger_a_91996` | AFTER | DELETE | ROW | `O` | True | `pg_catalog.RI_FKey_setnull_del()` | `7fc286aab665e8f7` |
| `RI_ConstraintTrigger_a_91997` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_cascade_upd()` | `de03b3f12dba1e74` |
| `RI_ConstraintTrigger_c_91835` | AFTER | INSERT | ROW | `O` | True | `pg_catalog.RI_FKey_check_ins()` | `5a8d69cdc7314dc8` |
| `RI_ConstraintTrigger_c_91836` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_check_upd()` | `24e254c841424180` |
| `RI_ConstraintTrigger_c_91891` | AFTER | INSERT | ROW | `O` | True | `pg_catalog.RI_FKey_check_ins()` | `82a2c4a43069a6af` |
| `RI_ConstraintTrigger_c_91892` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_check_upd()` | `6de435f514538261` |
| `RI_ConstraintTrigger_c_92019` | AFTER | INSERT | ROW | `O` | True | `pg_catalog.RI_FKey_check_ins()` | `f7b6ed53ed2f7246` |
| `RI_ConstraintTrigger_c_92020` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_check_upd()` | `a6c158a217b6c570` |
| `RI_ConstraintTrigger_c_92027` | AFTER | INSERT | ROW | `O` | True | `pg_catalog.RI_FKey_check_ins()` | `e33ba319e8fb1494` |
| `RI_ConstraintTrigger_c_92028` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_check_upd()` | `08d32f59cbab7d38` |
| `trg_recompute_topeni_from_topne_okruhy` | AFTER | INSERT, DELETE, UPDATE | STATEMENT | `O` | False | `evidence.trg_recompute_topeni_network()` | `1b6d87b0bd2ff525` |

### `evidence.VZT`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `fid` | `bigint` | True | — | — | `64e12f5c58c363ca` |
| `výrobce` | `character varying` | False | — | — | — |
| `typ` | `character varying` | False | — | — | — |
| `výrobní_číslo` | `character varying` | False | — | — | — |
| `rok_výroby` | `date` | False | — | — | — |
| `místnost` | `character varying` | False | — | — | — |
| `patro` | `character varying` | False | — | — | — |
| `budova` | `character varying` | False | — | — | — |
| `mistnost_id` | `text` | False | — | `s` | `efd19b27b7e70aa5` |
| `topny_okruh` | `text` | False | — | — | — |
| `node_id_privod` | `bigint` | False | — | — | — |
| `node_id_zpatecka` | `bigint` | False | — | — | — |
| `bez_tepla` | `boolean` | False | — | — | — |
| `foto` | `character varying` | False | — | — | — |
| `geom` | `postgis.geometry(MultiPolygon,3857)` | False | — | — | — |
| `zpusob_ohrevu` | `text` | True | — | — | — |
| `bez_chladu` | `boolean` | False | — | — | — |
| `chladivovy_okruh_id` | `text` | False | — | — | — |
| `node_id_privod_chladivo` | `bigint` | False | — | — | — |
| `node_id_zpatecka_chladivo` | `bigint` | False | — | — | — |
| `node_id_privod_zvenku` | `bigint` | False | — | — | — |
| `node_id_vyfuk_ven` | `bigint` | False | — | — | — |
| `node_id_vystup_do_prostoru` | `bigint` | False | — | — | — |
| `node_id_zpatecka_z_prostoru` | `bigint` | False | — | — | — |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `VZT_chladivovy_okruh_id_fkey` | FK | `chladivovy_okruh_id` | `evidence.CHLADIVOVE_OKRUHY(chladivovy_okruh_id)` | True | DELETE NO ACTION; UPDATE CASCADE | `f9c4f8c4977f7f21` |
| `VZT_chladivovy_okruh_id_node_id_privod_chladivo_fkey` | FK | `chladivovy_okruh_id, node_id_privod_chladivo` | `evidence.chladivove_uzly(chladivovy_okruh_id, node_id)` | True | DELETE NO ACTION; UPDATE NO ACTION | `2b866c67d2952efc` |
| `VZT_chladivovy_okruh_id_node_id_zpatecka_chladivo_fkey` | FK | `chladivovy_okruh_id, node_id_zpatecka_chladivo` | `evidence.chladivove_uzly(chladivovy_okruh_id, node_id)` | True | DELETE NO ACTION; UPDATE NO ACTION | `d496b0a90786658c` |
| `VZT_fid_not_null` | NOT NULL | `fid` | — | True | — | `3be7c61652b10307` |
| `VZT_node_id_privod_zvenku_fkey` | FK | `node_id_privod_zvenku` | `evidence.vzt_rozvody_uzly(node_id)` | True | DELETE NO ACTION; UPDATE NO ACTION | `747558a78dd78e60` |
| `VZT_node_id_vyfuk_ven_fkey` | FK | `node_id_vyfuk_ven` | `evidence.vzt_rozvody_uzly(node_id)` | True | DELETE NO ACTION; UPDATE NO ACTION | `38100c90f592bed9` |
| `VZT_node_id_vystup_do_prostoru_fkey` | FK | `node_id_vystup_do_prostoru` | `evidence.vzt_rozvody_uzly(node_id)` | True | DELETE NO ACTION; UPDATE NO ACTION | `3c6e7f4d5ffa04b9` |
| `VZT_node_id_zpatecka_z_prostoru_fkey` | FK | `node_id_zpatecka_z_prostoru` | `evidence.vzt_rozvody_uzly(node_id)` | True | DELETE NO ACTION; UPDATE NO ACTION | `e79afe6d30590a96` |
| `VZT_pkey` | PK | `fid` | — | True | — | `908d57b295dd44b8` |
| `VZT_zpusob_ohrevu_not_null` | NOT NULL | `zpusob_ohrevu` | — | True | — | `cf605ca733455bef` |
| `fk_vzt_node_id_privod` | FK | `node_id_privod` | `evidence.topeni_uzly(node_id)` | True | DELETE NO ACTION; UPDATE NO ACTION | `23d9d92a7e3bac11` |
| `fk_vzt_node_id_zpatecka` | FK | `node_id_zpatecka` | `evidence.topeni_uzly(node_id)` | True | DELETE NO ACTION; UPDATE NO ACTION | `d65e94ae99bd92b4` |
| `fk_vzt_topny_okruh` | FK | `topny_okruh` | `evidence.TOPNE_OKRUHY(topny_okruh)` | True | DELETE NO ACTION; UPDATE NO ACTION | `3e6b2b3665560dfa` |
| `fyzicka_mistnost_fk` | FK | `budova, místnost` | `evidence.MÍSTNOSTI(budova, místnost)` | True | DELETE NO ACTION; UPDATE CASCADE | `72d7bdd6fcab913b` |
| `vzt_chlazeni_okruh` | CHECK | `chladivovy_okruh_id, node_id_privod_chladivo, node_id_zpatecka_chladivo, bez_chladu` | — | True | — | `8d08ed4b9a784dd7` |
| `vzt_chlazeni_ruzne_uzly` | CHECK | `node_id_privod_chladivo, node_id_zpatecka_chladivo` | — | True | — | `b74b1246b8521934` |
| `vzt_pripojeni_ohrevu` | CHECK | `zpusob_ohrevu, node_id_privod, node_id_zpatecka, topny_okruh, bez_tepla` | — | True | — | `ddf44a3c7fd4e3f7` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `VZT_pkey` | `btree` | `fid` | True | True | True | — |
| `vzt_chladivo_privod_idx` | `btree` | `chladivovy_okruh_id, node_id_privod_chladivo` | False | False | True | — |
| `vzt_chladivo_zpatecka_idx` | `btree` | `chladivovy_okruh_id, node_id_zpatecka_chladivo` | False | False | True | — |

Triggery včetně interních FK triggerů:

| Název | Čas | Událost | Úroveň | Režim | Interní | Funkce | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `RI_ConstraintTrigger_c_105366` | AFTER | INSERT | ROW | `O` | True | `pg_catalog.RI_FKey_check_ins()` | `cc09c2a0e31925e2` |
| `RI_ConstraintTrigger_c_105367` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_check_upd()` | `a718ea15801f3688` |
| `RI_ConstraintTrigger_c_105371` | AFTER | INSERT | ROW | `O` | True | `pg_catalog.RI_FKey_check_ins()` | `65d12fd8d4b6de7b` |
| `RI_ConstraintTrigger_c_105372` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_check_upd()` | `765f72e981997dd3` |
| `RI_ConstraintTrigger_c_105376` | AFTER | INSERT | ROW | `O` | True | `pg_catalog.RI_FKey_check_ins()` | `b6e5c51bc0272e29` |
| `RI_ConstraintTrigger_c_105377` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_check_upd()` | `d4b844f086f6339c` |
| `RI_ConstraintTrigger_c_181696` | AFTER | INSERT | ROW | `O` | True | `pg_catalog.RI_FKey_check_ins()` | `b0389a23dd47f888` |
| `RI_ConstraintTrigger_c_181697` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_check_upd()` | `ec499830dce092b3` |
| `RI_ConstraintTrigger_c_181703` | AFTER | INSERT | ROW | `O` | True | `pg_catalog.RI_FKey_check_ins()` | `416ba546df50d7c9` |
| `RI_ConstraintTrigger_c_181704` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_check_upd()` | `333438aa0dfeaca1` |
| `RI_ConstraintTrigger_c_181708` | AFTER | INSERT | ROW | `O` | True | `pg_catalog.RI_FKey_check_ins()` | `c708a6a4f999b247` |
| `RI_ConstraintTrigger_c_181709` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_check_upd()` | `05c7fa27c7c16ec1` |
| `RI_ConstraintTrigger_c_182789` | AFTER | INSERT | ROW | `O` | True | `pg_catalog.RI_FKey_check_ins()` | `5b5b5256ce216d89` |
| `RI_ConstraintTrigger_c_182790` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_check_upd()` | `9c3e9d647aad9cdc` |
| `RI_ConstraintTrigger_c_182794` | AFTER | INSERT | ROW | `O` | True | `pg_catalog.RI_FKey_check_ins()` | `a72c6d935eb22375` |
| `RI_ConstraintTrigger_c_182795` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_check_upd()` | `d2e9272875c020d6` |
| `RI_ConstraintTrigger_c_182799` | AFTER | INSERT | ROW | `O` | True | `pg_catalog.RI_FKey_check_ins()` | `4173e7a1e8f1a773` |
| `RI_ConstraintTrigger_c_182800` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_check_upd()` | `3341fd7ccdf408e8` |
| `RI_ConstraintTrigger_c_182804` | AFTER | INSERT | ROW | `O` | True | `pg_catalog.RI_FKey_check_ins()` | `8eb7cdf4131effec` |
| `RI_ConstraintTrigger_c_182805` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_check_upd()` | `fd7d96ce99b2d06c` |
| `RI_ConstraintTrigger_c_188542` | AFTER | INSERT | ROW | `O` | True | `pg_catalog.RI_FKey_check_ins()` | `2eac63644a9eb139` |
| `RI_ConstraintTrigger_c_188543` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_check_upd()` | `c810281a39a73583` |
| `chladivo_delete` | AFTER | DELETE | STATEMENT | `O` | False | `evidence.trg_chladivo_prepocet()` | `0af21b97a25b8f5e` |
| `chladivo_insert` | AFTER | INSERT | STATEMENT | `O` | False | `evidence.trg_chladivo_prepocet()` | `870a03bc59a6efc8` |
| `chladivo_odvozene` | BEFORE | INSERT, UPDATE | ROW | `O` | False | `evidence.trg_chladivo_odvozene()` | `e8a00ef156fe1794` |
| `chladivo_update` | AFTER | UPDATE | STATEMENT | `O` | False | `evidence.trg_chladivo_prepocet()` | `8d1abcb0cf8fadd3` |
| `prazdne_umisteni_na_null` | BEFORE | INSERT, UPDATE | ROW | `O` | False | `evidence.trg_prazdne_umisteni_na_null()` | `c4bda54dad10d15d` |
| `trg_fill_vzt` | BEFORE | INSERT, UPDATE | ROW | `O` | False | `evidence.trg_fill_vzt()` | `0f958c43c52580fa` |
| `trg_vzt_delete` | AFTER | DELETE | STATEMENT | `O` | False | `evidence.trg_recompute_topeni_from_bojlery()` | `d00a477ab1f2b75b` |
| `trg_vzt_insert` | AFTER | INSERT | STATEMENT | `O` | False | `evidence.trg_recompute_topeni_from_bojlery()` | `c8e77db0facb15c5` |
| `trg_vzt_update` | AFTER | UPDATE | STATEMENT | `O` | False | `evidence.trg_recompute_topeni_from_bojlery()` | `cc5f77cb28bba820` |
| `vzt_over_pripojky_vzduchu` | AFTER | INSERT, UPDATE | ROW | `O` | False | `evidence.trg_vzt_over_pripojky_vzduchu()` | `ab37895b82422aef` |

### `evidence.VZT ROZVODY`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `fid` | `bigint` | True | — | — | `4b69ec2de28223f2` |
| `geometry` | `postgis.geometry(MultiLineString,3857)` | False | — | — | — |
| `typ` | `character varying` | False | — | — | — |
| `budova` | `character varying` | False | — | — | — |
| `patro` | `character varying` | False | — | — | — |
| `místnost` | `character varying` | False | — | — | — |
| `mistnost_id` | `text` | False | — | `s` | `efd19b27b7e70aa5` |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `VZT ROZVODY_fid_not_null` | NOT NULL | `fid` | — | True | — | `3be7c61652b10307` |
| `VZT ROZVODY_pkey` | PK | `fid` | — | True | — | `908d57b295dd44b8` |
| `fyzicka_mistnost_fk` | FK | `budova, místnost` | `evidence.MÍSTNOSTI(budova, místnost)` | True | DELETE NO ACTION; UPDATE CASCADE | `72d7bdd6fcab913b` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `VZT ROZVODY_pkey` | `btree` | `fid` | True | True | True | — |

Triggery včetně interních FK triggerů:

| Název | Čas | Událost | Úroveň | Režim | Interní | Funkce | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `RI_ConstraintTrigger_c_188547` | AFTER | INSERT | ROW | `O` | True | `pg_catalog.RI_FKey_check_ins()` | `82b3c42c5a47ae83` |
| `RI_ConstraintTrigger_c_188548` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_check_upd()` | `26427296e4d2e7e6` |
| `prazdne_umisteni_na_null` | BEFORE | INSERT, UPDATE | ROW | `O` | False | `evidence.trg_prazdne_umisteni_na_null()` | `c6c611b0be88cfc7` |

### `evidence.VÝTAHY`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `fid` | `bigint` | True | — | — | `222378912c5d945f` |
| `výrobní_číslo` | `character varying` | False | — | — | — |
| `uvedení_do_provozu` | `date` | False | — | — | — |
| `počet_stanic` | `bigint` | False | — | — | — |
| `budova` | `character varying(10)` | False | — | — | — |
| `foto` | `character varying` | False | — | — | — |
| `geom` | `postgis.geometry(MultiPolygon,3857)` | False | — | — | — |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `VÝTAHY_fid_not_null` | NOT NULL | `fid` | — | True | — | `3be7c61652b10307` |
| `VÝTAHY_pkey` | PK | `fid` | — | True | — | `908d57b295dd44b8` |
| `výtahy_budovy_fk` | FK | `budova` | `evidence.BUDOVY(budova)` | True | DELETE NO ACTION; UPDATE NO ACTION | `6cbc9e7c6739e5f6` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `VÝTAHY_pkey` | `btree` | `fid` | True | True | True | — |

Triggery včetně interních FK triggerů:

| Název | Čas | Událost | Úroveň | Režim | Interní | Funkce | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `RI_ConstraintTrigger_c_84762` | AFTER | INSERT | ROW | `O` | True | `pg_catalog.RI_FKey_check_ins()` | `e40eb577a3d63662` |
| `RI_ConstraintTrigger_c_84763` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_check_upd()` | `b350670c6d84e89c` |

### `evidence.ZDROJE_TEPLA`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `zdroj_tepla_id` | `text` | True | — | — | — |
| `nazev` | `text` | True | — | — | — |
| `popis` | `text` | False | — | — | — |
| `budova` | `text` | False | — | — | — |
| `aktivni` | `boolean` | True | — | — | `b5bea41b6c623f7c` |
| `bez_tepla` | `boolean` | True | — | — | `b5bea41b6c623f7c` |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `ZDROJE_TEPLA_aktivni_not_null` | NOT NULL | `aktivni` | — | True | — | `a2d2450405da8951` |
| `ZDROJE_TEPLA_bez_tepla_not_null` | NOT NULL | `bez_tepla` | — | True | — | `d300d5d8b4b8180d` |
| `ZDROJE_TEPLA_nazev_not_null` | NOT NULL | `nazev` | — | True | — | `77fffb4df69f48c5` |
| `ZDROJE_TEPLA_pkey` | PK | `zdroj_tepla_id` | — | True | — | `5d2bfafc05c26c0a` |
| `ZDROJE_TEPLA_zdroj_tepla_id_not_null` | NOT NULL | `zdroj_tepla_id` | — | True | — | `09d72bbb7f5f6c94` |
| `zdroje_tepla_budovy_fk` | FK | `budova` | `evidence.BUDOVY(budova)` | True | DELETE SET NULL; UPDATE CASCADE | `775a0b1d65826f40` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `ZDROJE_TEPLA_pkey` | `btree` | `zdroj_tepla_id` | True | True | True | — |

Triggery včetně interních FK triggerů:

| Název | Čas | Událost | Úroveň | Režim | Interní | Funkce | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `RI_ConstraintTrigger_a_91833` | AFTER | DELETE | ROW | `O` | True | `pg_catalog.RI_FKey_setnull_del()` | `2c9ddfb1e0a0d797` |
| `RI_ConstraintTrigger_a_91834` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_cascade_upd()` | `606d25ae641cc6aa` |
| `RI_ConstraintTrigger_a_91838` | AFTER | DELETE | ROW | `O` | True | `pg_catalog.RI_FKey_setnull_del()` | `288f75da4f79a111` |
| `RI_ConstraintTrigger_a_91839` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_cascade_upd()` | `acc90145d64df29b` |
| `RI_ConstraintTrigger_a_91843` | AFTER | DELETE | ROW | `O` | True | `pg_catalog.RI_FKey_setnull_del()` | `b8fa57fa04995d45` |
| `RI_ConstraintTrigger_a_91844` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_cascade_upd()` | `ca23b4f3e47096de` |
| `RI_ConstraintTrigger_a_93189` | AFTER | DELETE | ROW | `O` | True | `pg_catalog.RI_FKey_setnull_del()` | `a4001c02ec98d50d` |
| `RI_ConstraintTrigger_a_93190` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_cascade_upd()` | `48aa743f94d778a5` |
| `RI_ConstraintTrigger_a_93862` | AFTER | DELETE | ROW | `O` | True | `pg_catalog.RI_FKey_setnull_del()` | `04fdd691095dc7f5` |
| `RI_ConstraintTrigger_a_93863` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_cascade_upd()` | `1b52efcbfe28fef9` |
| `RI_ConstraintTrigger_c_91875` | AFTER | INSERT | ROW | `O` | True | `pg_catalog.RI_FKey_check_ins()` | `c9d1c963e6c6bb38` |
| `RI_ConstraintTrigger_c_91876` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_check_upd()` | `cee9cf99d2eda5a7` |
| `trg_recompute_topeni_from_zdroje_tepla` | AFTER | INSERT, DELETE, UPDATE | STATEMENT | `O` | False | `evidence.trg_recompute_topeni_network()` | `b1d5629dd79a74df` |

### `evidence.ZDVIHACÍ PLOŠINY`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `fid` | `bigint` | True | — | — | `a6fdbd768643e4cb` |
| `výrobní_číslo` | `character varying` | False | — | — | — |
| `typ` | `character varying(100)` | False | — | — | — |
| `nosnost` | `integer` | False | — | — | — |
| `výrobce` | `character varying(100)` | False | — | — | — |
| `rok_výroby` | `character varying(10)` | False | — | — | — |
| `výška_zdvihu` | `real` | False | — | — | — |
| `budova` | `character varying(20)` | False | — | — | — |
| `patro` | `character varying` | False | — | — | — |
| `foto` | `character varying` | False | — | — | — |
| `místnost` | `character varying` | False | — | — | — |
| `geom` | `postgis.geometry(Polygon,3857)` | False | — | — | — |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `ZDVIHACÍ PLOŠINY_fid_not_null` | NOT NULL | `fid` | — | True | — | `3be7c61652b10307` |
| `ZDVIHACÍ PLOŠINY_pkey` | PK | `fid` | — | True | — | `908d57b295dd44b8` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `ZDVIHACÍ PLOŠINY_pkey` | `btree` | `fid` | True | True | True | — |

### `evidence.ZÁVORY`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `fid` | `bigint` | True | — | — | `277a6aa42692f8d3` |
| `číslo` | `integer` | False | — | — | — |
| `popis` | `character varying` | False | — | — | — |
| `budova` | `text` | False | — | — | — |
| `foto` | `character varying` | False | — | — | — |
| `tel_číslo` | `bigint` | False | — | — | — |
| `geom` | `postgis.geometry(MultiLineString,3857)` | False | — | — | — |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `ZÁVORY_budova_fkey` | FK | `budova` | `evidence.BUDOVY(budova)` | True | DELETE NO ACTION; UPDATE NO ACTION | `6cbc9e7c6739e5f6` |
| `ZÁVORY_fid_not_null` | NOT NULL | `fid` | — | True | — | `3be7c61652b10307` |
| `ZÁVORY_pkey` | PK | `fid` | — | True | — | `908d57b295dd44b8` |
| `zavory_budova_fk` | FK | `budova` | `evidence.BUDOVY(budova)` | True | DELETE NO ACTION; UPDATE NO ACTION | `6cbc9e7c6739e5f6` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `ZÁVORY_pkey` | `btree` | `fid` | True | True | True | — |

Triggery včetně interních FK triggerů:

| Název | Čas | Událost | Úroveň | Režim | Interní | Funkce | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `RI_ConstraintTrigger_c_131390` | AFTER | INSERT | ROW | `O` | True | `pg_catalog.RI_FKey_check_ins()` | `757ce403588eefe6` |
| `RI_ConstraintTrigger_c_131391` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_check_upd()` | `15525ce8e325d5d0` |
| `RI_ConstraintTrigger_c_131395` | AFTER | INSERT | ROW | `O` | True | `pg_catalog.RI_FKey_check_ins()` | `e437f391fca1f4e8` |
| `RI_ConstraintTrigger_c_131396` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_check_upd()` | `9a0b9e1f6179bc67` |

### `evidence.chladivove_potrubi`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `fid` | `bigint` | True | `d` | — | — |
| `edge_id` | `bigint` | True | — | — | `fd2cf6621b91a762` |
| `chladivovy_okruh_id` | `text` | True | — | — | — |
| `start_node_id` | `bigint` | False | — | — | — |
| `end_node_id` | `bigint` | False | — | — | — |
| `vetev` | `text` | False | — | — | — |
| `otevreno` | `boolean` | True | — | — | `b5bea41b6c623f7c` |
| `DN` | `integer` | False | — | — | — |
| `materiál` | `text` | False | — | — | — |
| `popis` | `text` | False | — | — | — |
| `budova` | `character varying` | False | — | — | — |
| `patro` | `character varying` | False | — | — | — |
| `místnost` | `character varying` | False | — | — | — |
| `mistnost_id` | `text` | False | — | — | — |
| `bez_chladu` | `boolean` | False | — | — | — |
| `geom` | `postgis.geometry(MultiLineString,3857)` | False | — | — | — |
| `smer` | `bigint` | False | — | — | — |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `chladivove_potrubi_check` | CHECK | `start_node_id, end_node_id` | — | True | — | `7683868444aa9b92` |
| `chladivove_potrubi_chladivovy_okruh_id_end_node_id_fkey` | FK | `chladivovy_okruh_id, end_node_id` | `evidence.chladivove_uzly(chladivovy_okruh_id, node_id)` | True | DELETE NO ACTION; UPDATE NO ACTION | `2867f5b82bda522b` |
| `chladivove_potrubi_chladivovy_okruh_id_fkey` | FK | `chladivovy_okruh_id` | `evidence.CHLADIVOVE_OKRUHY(chladivovy_okruh_id)` | True | DELETE NO ACTION; UPDATE CASCADE | `f9c4f8c4977f7f21` |
| `chladivove_potrubi_chladivovy_okruh_id_not_null` | NOT NULL | `chladivovy_okruh_id` | — | True | — | `74a059b070baa79f` |
| `chladivove_potrubi_chladivovy_okruh_id_start_node_id_fkey` | FK | `chladivovy_okruh_id, start_node_id` | `evidence.chladivove_uzly(chladivovy_okruh_id, node_id)` | True | DELETE NO ACTION; UPDATE NO ACTION | `fd686b96e3eacd99` |
| `chladivove_potrubi_edge_id_key` | UNIQUE | `edge_id` | — | True | — | `ab00ea0ad4660a99` |
| `chladivove_potrubi_edge_id_not_null` | NOT NULL | `edge_id` | — | True | — | `eb362595e96a3a69` |
| `chladivove_potrubi_fid_not_null` | NOT NULL | `fid` | — | True | — | `3be7c61652b10307` |
| `chladivove_potrubi_otevreno_not_null` | NOT NULL | `otevreno` | — | True | — | `a6ad9b3f45a27942` |
| `chladivove_potrubi_pkey` | PK | `fid` | — | True | — | `908d57b295dd44b8` |
| `chladivove_potrubi_smer_check` | CHECK | `smer` | — | True | — | `a7bd8d4e7bf7abfe` |
| `umisteni_mistnosti_fk` | FK | `budova, místnost, mistnost_id` | `evidence.MÍSTNOSTI(budova, místnost, mistnost_id)` | True | DELETE NO ACTION; UPDATE CASCADE | `718dadc8f1f5bb08` |

Odložitelná omezení:

| Omezení | Výchozí okamžik kontroly |
| --- | --- |
| `chladivove_potrubi_chladivovy_okruh_id_end_node_id_fkey` | konec transakce |
| `chladivove_potrubi_chladivovy_okruh_id_start_node_id_fkey` | konec transakce |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `chladivove_potrubi_edge_id_key` | `btree` | `edge_id` | True | False | True | — |
| `chladivove_potrubi_end_idx` | `btree` | `chladivovy_okruh_id, end_node_id` | False | False | True | — |
| `chladivove_potrubi_geom_idx` | `gist` | `geom` | False | False | True | — |
| `chladivove_potrubi_pkey` | `btree` | `fid` | True | True | True | — |
| `chladivove_potrubi_start_idx` | `btree` | `chladivovy_okruh_id, start_node_id` | False | False | True | — |

Triggery včetně interních FK triggerů:

| Název | Čas | Událost | Úroveň | Režim | Interní | Funkce | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `RI_ConstraintTrigger_c_181681` | AFTER | INSERT | ROW | `O` | True | `pg_catalog.RI_FKey_check_ins()` | `7953cbfb667d1dc2` |
| `RI_ConstraintTrigger_c_181682` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_check_upd()` | `89c7d0bfb092a446` |
| `RI_ConstraintTrigger_c_181686` | AFTER | INSERT | ROW | `O` | True | `pg_catalog.RI_FKey_check_ins()` | `b7bb12b50dfda6c7` |
| `RI_ConstraintTrigger_c_181687` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_check_upd()` | `2304cbc28990d6c2` |
| `RI_ConstraintTrigger_c_181691` | AFTER | INSERT | ROW | `O` | True | `pg_catalog.RI_FKey_check_ins()` | `48cba6a2d1faef0f` |
| `RI_ConstraintTrigger_c_181692` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_check_upd()` | `5bca9dfbf3d3ffad` |
| `RI_ConstraintTrigger_c_188422` | AFTER | INSERT | ROW | `O` | True | `pg_catalog.RI_FKey_check_ins()` | `f0e18ccec49fd3db` |
| `RI_ConstraintTrigger_c_188423` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_check_upd()` | `947b222b545861df` |
| `chladivo_delete` | AFTER | DELETE | STATEMENT | `O` | False | `evidence.trg_chladivo_prepocet()` | `18b1a9032b4c8b44` |
| `chladivo_insert` | AFTER | INSERT | STATEMENT | `O` | False | `evidence.trg_chladivo_prepocet()` | `a23571ecb92dbd9a` |
| `chladivo_odvozene` | BEFORE | INSERT, UPDATE | ROW | `O` | False | `evidence.trg_chladivo_odvozene()` | `70eee4916f0e751d` |
| `chladivo_update` | AFTER | UPDATE | STATEMENT | `O` | False | `evidence.trg_chladivo_prepocet()` | `a96a8628a9c07e2c` |
| `umisteni_dopln_mistnost_id` | BEFORE | INSERT, UPDATE | ROW | `O` | False | `evidence.trg_dopln_mistnost_id()` | `fcfb3f6227bcfca6` |
| `umisteni_zamkni_parovani` | BEFORE | INSERT, UPDATE | STATEMENT | `O` | False | `evidence.trg_zamkni_parovani_mistnosti()` | `afcbfb948ab62b2b` |

### `evidence.chladivove_uzly`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `fid` | `bigint` | True | `d` | — | — |
| `node_id` | `bigint` | True | — | — | `31b1b15b6c95f7db` |
| `chladivovy_okruh_id` | `text` | True | — | — | — |
| `typ` | `text` | True | — | — | — |
| `otevreno` | `boolean` | True | — | — | `b5bea41b6c623f7c` |
| `popis` | `text` | False | — | — | — |
| `budova` | `character varying` | False | — | — | — |
| `patro` | `character varying` | False | — | — | — |
| `místnost` | `character varying` | False | — | — | — |
| `mistnost_id` | `text` | False | — | — | — |
| `geom` | `postgis.geometry(Point,3857)` | False | — | — | — |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `chladivove_uzly_chladivovy_okruh_id_fkey` | FK | `chladivovy_okruh_id` | `evidence.CHLADIVOVE_OKRUHY(chladivovy_okruh_id)` | True | DELETE NO ACTION; UPDATE CASCADE | `f9c4f8c4977f7f21` |
| `chladivove_uzly_chladivovy_okruh_id_node_id_key` | UNIQUE | `chladivovy_okruh_id, node_id` | — | True | — | `676933308fa14fd8` |
| `chladivove_uzly_chladivovy_okruh_id_not_null` | NOT NULL | `chladivovy_okruh_id` | — | True | — | `74a059b070baa79f` |
| `chladivove_uzly_fid_not_null` | NOT NULL | `fid` | — | True | — | `3be7c61652b10307` |
| `chladivove_uzly_node_id_key` | UNIQUE | `node_id` | — | True | — | `56b2ce2fe4e0923a` |
| `chladivove_uzly_node_id_not_null` | NOT NULL | `node_id` | — | True | — | `24386470cd1107b2` |
| `chladivove_uzly_otevreno_not_null` | NOT NULL | `otevreno` | — | True | — | `a6ad9b3f45a27942` |
| `chladivove_uzly_pkey` | PK | `fid` | — | True | — | `908d57b295dd44b8` |
| `chladivove_uzly_typ_not_null` | NOT NULL | `typ` | — | True | — | `a9ae62df7a537b13` |
| `umisteni_mistnosti_fk` | FK | `budova, místnost, mistnost_id` | `evidence.MÍSTNOSTI(budova, místnost, mistnost_id)` | True | DELETE NO ACTION; UPDATE CASCADE | `718dadc8f1f5bb08` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `chladivove_uzly_chladivovy_okruh_id_node_id_key` | `btree` | `chladivovy_okruh_id, node_id` | True | False | True | — |
| `chladivove_uzly_geom_idx` | `gist` | `geom` | False | False | True | — |
| `chladivove_uzly_node_id_key` | `btree` | `node_id` | True | False | True | — |
| `chladivove_uzly_pkey` | `btree` | `fid` | True | True | True | — |

Triggery včetně interních FK triggerů:

| Název | Čas | Událost | Úroveň | Režim | Interní | Funkce | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `RI_ConstraintTrigger_a_181684` | AFTER | DELETE | ROW | `O` | True | `pg_catalog.RI_FKey_noaction_del()` | `8cff97b953b9c43a` |
| `RI_ConstraintTrigger_a_181685` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_noaction_upd()` | `584913d5879e4561` |
| `RI_ConstraintTrigger_a_181689` | AFTER | DELETE | ROW | `O` | True | `pg_catalog.RI_FKey_noaction_del()` | `d17077f6144bad29` |
| `RI_ConstraintTrigger_a_181690` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_noaction_upd()` | `326d0bdcb370044b` |
| `RI_ConstraintTrigger_a_181701` | AFTER | DELETE | ROW | `O` | True | `pg_catalog.RI_FKey_noaction_del()` | `a2f8d5752cd43a75` |
| `RI_ConstraintTrigger_a_181702` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_noaction_upd()` | `d7f91fabdd24154e` |
| `RI_ConstraintTrigger_a_181706` | AFTER | DELETE | ROW | `O` | True | `pg_catalog.RI_FKey_noaction_del()` | `528dcadd7968027a` |
| `RI_ConstraintTrigger_a_181707` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_noaction_upd()` | `60ce0d576bb4f4cb` |
| `RI_ConstraintTrigger_a_181720` | AFTER | DELETE | ROW | `O` | True | `pg_catalog.RI_FKey_noaction_del()` | `c81ef37eeb716178` |
| `RI_ConstraintTrigger_a_181721` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_noaction_upd()` | `e097b58164f92f3a` |
| `RI_ConstraintTrigger_a_181725` | AFTER | DELETE | ROW | `O` | True | `pg_catalog.RI_FKey_noaction_del()` | `be1069fcab2f9ef2` |
| `RI_ConstraintTrigger_a_181726` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_noaction_upd()` | `6fb1731abf41afe3` |
| `RI_ConstraintTrigger_c_181657` | AFTER | INSERT | ROW | `O` | True | `pg_catalog.RI_FKey_check_ins()` | `81559f32e28ffea7` |
| `RI_ConstraintTrigger_c_181658` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_check_upd()` | `a55688b34dd8f3ee` |
| `RI_ConstraintTrigger_c_188427` | AFTER | INSERT | ROW | `O` | True | `pg_catalog.RI_FKey_check_ins()` | `a032d60ceb1d9795` |
| `RI_ConstraintTrigger_c_188428` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_check_upd()` | `93b2172ef4333590` |
| `chladivo_delete` | AFTER | DELETE | STATEMENT | `O` | False | `evidence.trg_chladivo_prepocet()` | `4d6e842e21bb13ef` |
| `chladivo_insert` | AFTER | INSERT | STATEMENT | `O` | False | `evidence.trg_chladivo_prepocet()` | `1cc4d58b31540c42` |
| `chladivo_update` | AFTER | UPDATE | STATEMENT | `O` | False | `evidence.trg_chladivo_prepocet()` | `e2c3d620ee34249c` |
| `umisteni_dopln_mistnost_id` | BEFORE | INSERT, UPDATE | ROW | `O` | False | `evidence.trg_dopln_mistnost_id()` | `4c48bc61de6a5c6c` |
| `umisteni_zamkni_parovani` | BEFORE | INSERT, UPDATE | STATEMENT | `O` | False | `evidence.trg_zamkni_parovani_mistnosti()` | `bfac9446e62b05d6` |

### `evidence.mistnosti_zamek_parovani`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `id` | `boolean` | True | — | — | — |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `mistnosti_zamek_parovani_id_check` | CHECK | `id` | — | True | — | `cb1fe0a9f570761c` |
| `mistnosti_zamek_parovani_id_not_null` | NOT NULL | `id` | — | True | — | `6d7506d8233cbea9` |
| `mistnosti_zamek_parovani_pkey` | PK | `id` | — | True | — | `8c8464f42472e42e` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `mistnosti_zamek_parovani_pkey` | `btree` | `id` | True | True | True | — |

### `evidence.plynovod`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `fid` | `bigint` | True | — | — | — |
| `rozměr` | `character varying` | False | — | — | — |
| `větev` | `character varying` | False | — | — | — |
| `budova` | `character varying` | False | — | — | — |
| `patro` | `character varying` | False | — | — | — |
| `místnost` | `character varying` | False | — | — | — |
| `mistnost_id` | `text` | False | — | — | — |
| `páteřní rozvod` | `boolean` | False | — | — | — |
| `vnitřní rozvod` | `boolean` | False | — | — | — |
| `geom` | `postgis.geometry(MultiLineString,3857)` | False | — | — | — |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `plynovod_fid_not_null` | NOT NULL | `fid` | — | True | — | `3be7c61652b10307` |
| `plynovod_pkey` | PK | `fid` | — | True | — | `908d57b295dd44b8` |
| `umisteni_mistnosti_fk` | FK | `budova, místnost, mistnost_id` | `evidence.MÍSTNOSTI(budova, místnost, mistnost_id)` | True | DELETE NO ACTION; UPDATE CASCADE | `718dadc8f1f5bb08` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `plynovod_pkey` | `btree` | `fid` | True | True | True | — |

Triggery včetně interních FK triggerů:

| Název | Čas | Událost | Úroveň | Režim | Interní | Funkce | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `RI_ConstraintTrigger_c_188432` | AFTER | INSERT | ROW | `O` | True | `pg_catalog.RI_FKey_check_ins()` | `fd884c0d499ef202` |
| `RI_ConstraintTrigger_c_188433` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_check_upd()` | `c47fcb776ecd1551` |
| `umisteni_dopln_mistnost_id` | BEFORE | INSERT, UPDATE | ROW | `O` | False | `evidence.trg_dopln_mistnost_id()` | `ca65b31d7344b4f6` |
| `umisteni_zamkni_parovani` | BEFORE | INSERT, UPDATE | STATEMENT | `O` | False | `evidence.trg_zamkni_parovani_mistnosti()` | `be15de78c97a64cb` |

### `evidence.plynovod GASNET`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `fid` | `bigint` | True | — | — | — |
| `Layer` | `character varying` | False | — | — | — |
| `SubClasses` | `character varying` | False | — | — | — |
| `RawCodeValues` | `character varying` | False | — | — | — |
| `EntityHandle` | `character varying` | False | — | — | — |
| `ogr_style` | `character varying` | False | — | — | — |
| `color` | `character varying` | False | — | — | — |
| `geom` | `postgis.geometry(LineString,3857)` | False | — | — | — |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `plynovod GASNET_fid_not_null` | NOT NULL | `fid` | — | True | — | `3be7c61652b10307` |
| `plynovod GASNET_pkey` | PK | `fid` | — | True | — | `908d57b295dd44b8` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `plynovod GASNET_pkey` | `btree` | `fid` | True | True | True | — |

### `evidence.plynovodni_potrubi`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `fid` | `bigint` | True | — | — | `567481be6e4e5072` |
| `edge_id` | `bigint` | False | — | — | `3458642a3f6f46db` |
| `start_node_id` | `bigint` | False | — | — | — |
| `end_node_id` | `bigint` | False | — | — | — |
| `větev` | `character varying` | False | — | — | — |
| `otevřeno` | `boolean` | False | — | — | — |
| `DN` | `bigint` | False | — | — | — |
| `materiál` | `character varying` | False | — | — | — |
| `popis` | `character varying` | False | — | — | — |
| `bez_plynu` | `boolean` | False | — | — | — |
| `stav_prutoku` | `character varying(20)` | False | — | — | — |
| `budova` | `character varying` | False | — | — | — |
| `patro` | `character varying` | False | — | — | — |
| `místnost` | `character varying` | False | — | — | — |
| `mistnost_id` | `text` | False | — | — | — |
| `vnitřní rozvod` | `boolean` | False | — | — | — |
| `páteřní rozvod` | `boolean` | False | — | — | — |
| `neovereno` | `boolean` | False | — | — | — |
| `geom` | `postgis.geometry(MultiLineString,3857)` | False | — | — | — |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `plynovodni_potrubi_fid_not_null` | NOT NULL | `fid` | — | True | — | `3be7c61652b10307` |
| `plynovodni_potrubi_pkey` | PK | `fid` | — | True | — | `908d57b295dd44b8` |
| `umisteni_mistnosti_fk` | FK | `budova, místnost, mistnost_id` | `evidence.MÍSTNOSTI(budova, místnost, mistnost_id)` | True | DELETE NO ACTION; UPDATE CASCADE | `718dadc8f1f5bb08` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `plynovodni_potrubi_end_idx` | `btree` | `end_node_id` | False | False | True | — |
| `plynovodni_potrubi_geom_idx` | `gist` | `geom` | False | False | True | — |
| `plynovodni_potrubi_pkey` | `btree` | `fid` | True | True | True | — |
| `plynovodni_potrubi_start_idx` | `btree` | `start_node_id` | False | False | True | — |

Triggery včetně interních FK triggerů:

| Název | Čas | Událost | Úroveň | Režim | Interní | Funkce | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `RI_ConstraintTrigger_c_188457` | AFTER | INSERT | ROW | `O` | True | `pg_catalog.RI_FKey_check_ins()` | `5bf303bb6236d08b` |
| `RI_ConstraintTrigger_c_188458` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_check_upd()` | `d48f50f66437ba7e` |
| `set_nodes_plynovodni_potrubi_trg` | BEFORE | INSERT, UPDATE | ROW | `O` | False | `evidence.set_nodes_plynovodni_potrubi()` | `3bb25be80ab577ea` |
| `trg_recompute_network_plyn_potrubi` | AFTER | INSERT, DELETE, UPDATE | STATEMENT | `O` | False | `evidence.trg_recompute_network_plyn()` | `0577d31e8c374798` |
| `umisteni_dopln_mistnost_id` | BEFORE | INSERT, UPDATE | ROW | `O` | False | `evidence.trg_dopln_mistnost_id()` | `47931aa2fabca51d` |
| `umisteni_zamkni_parovani` | BEFORE | INSERT, UPDATE | STATEMENT | `O` | False | `evidence.trg_zamkni_parovani_mistnosti()` | `559e2889c17f09f5` |

### `evidence.plynovodni_uzly`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `fid` | `bigint` | True | — | — | `f186be4fd272baf4` |
| `větev` | `character varying(30)` | False | — | — | — |
| `popis` | `character varying(30)` | False | — | — | — |
| `node_id` | `bigint` | False | — | — | `4bc920b480cb7a97` |
| `typ` | `character varying(20)` | False | — | — | — |
| `otevřeno` | `boolean` | False | — | — | — |
| `budova` | `character varying` | False | — | — | — |
| `patro` | `character varying` | False | — | — | — |
| `místnost` | `character varying` | False | — | — | — |
| `mistnost_id` | `text` | False | — | — | — |
| `vnitřní rozvod` | `boolean` | False | — | — | — |
| `páteřní rozvod` | `boolean` | False | — | — | — |
| `geom` | `postgis.geometry(Point,3857)` | False | — | — | — |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `plynovodni_uzly_fid_not_null` | NOT NULL | `fid` | — | True | — | `3be7c61652b10307` |
| `plynovodni_uzly_pkey` | PK | `fid` | — | True | — | `908d57b295dd44b8` |
| `plynovodni_uzly_typ_check` | CHECK | `typ` | — | True | — | `a1df01e9e0208101` |
| `plynovodny_uzly_unique` | UNIQUE | `node_id` | — | True | — | `56b2ce2fe4e0923a` |
| `umisteni_mistnosti_fk` | FK | `budova, místnost, mistnost_id` | `evidence.MÍSTNOSTI(budova, místnost, mistnost_id)` | True | DELETE NO ACTION; UPDATE CASCADE | `718dadc8f1f5bb08` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `plynovodni_uzly_pkey` | `btree` | `fid` | True | True | True | — |
| `plynovodny_uzly_unique` | `btree` | `node_id` | True | False | True | — |

Triggery včetně interních FK triggerů:

| Název | Čas | Událost | Úroveň | Režim | Interní | Funkce | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `RI_ConstraintTrigger_a_91851` | AFTER | DELETE | ROW | `O` | True | `pg_catalog.RI_FKey_setnull_del()` | `41a8646a0fcb289b` |
| `RI_ConstraintTrigger_a_91852` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_cascade_upd()` | `7c26c55d0e793f4a` |
| `RI_ConstraintTrigger_c_188402` | AFTER | INSERT | ROW | `O` | True | `pg_catalog.RI_FKey_check_ins()` | `c8d1988215e723f6` |
| `RI_ConstraintTrigger_c_188403` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_check_upd()` | `6c113de37545c34d` |
| `trg_recompute_network_plyn_uzly` | AFTER | INSERT, DELETE, UPDATE | STATEMENT | `O` | False | `evidence.trg_recompute_network_plyn()` | `6450c2ed1118f4fc` |
| `trg_recompute_plynova_zarizeni_from_uzly` | AFTER | INSERT, DELETE, UPDATE | STATEMENT | `O` | False | `evidence.trg_recompute_plynova_zarizeni_from_uzly()` | `1892e8f12927bbc8` |
| `umisteni_dopln_mistnost_id` | BEFORE | INSERT, UPDATE | ROW | `O` | False | `evidence.trg_dopln_mistnost_id()` | `5940f7de5cb14c2a` |
| `umisteni_zamkni_parovani` | BEFORE | INSERT, UPDATE | STATEMENT | `O` | False | `evidence.trg_zamkni_parovani_mistnosti()` | `cc0c6213e04e4138` |

### `evidence.topeni_potrubi`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `fid` | `bigint` | True | — | — | `e1d712c01d2cabba` |
| `budova` | `character varying` | False | — | — | — |
| `patro` | `character varying` | False | — | — | — |
| `místnost` | `character varying` | False | — | — | — |
| `mistnost_id` | `text` | False | — | — | — |
| `popis` | `character varying(100)` | False | — | — | — |
| `topny_okruh` | `character varying(100)` | False | — | — | — |
| `edge_id` | `bigint` | False | — | — | `ec1b7f2e99920d27` |
| `start_node_id` | `bigint` | False | — | — | — |
| `end_node_id` | `bigint` | False | — | — | — |
| `otevřeno` | `boolean` | False | — | — | `b5bea41b6c623f7c` |
| `DN` | `integer` | False | — | — | — |
| `materiál` | `text` | False | — | — | — |
| `bez_tepla` | `boolean` | False | — | — | `b5bea41b6c623f7c` |
| `mereno_kalorimetrem` | `text` | False | — | — | — |
| `smer` | `bigint` | False | — | — | — |
| `cast_systemu` | `text` | True | — | — | — |
| `zdroj_tepla_id` | `text` | False | — | — | — |
| `vetev_systemu` | `text` | False | — | — | — |
| `geom` | `postgis.geometry(MultiLineString,3857)` | False | — | — | — |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `topeni_potrubi_cast_systemu_chk` | CHECK | `cast_systemu` | — | True | — | `21e38607fbd5b073` |
| `topeni_potrubi_cast_systemu_not_null` | NOT NULL | `cast_systemu` | — | True | — | `325deaea639bbc4f` |
| `topeni_potrubi_end_node_fk` | FK | `end_node_id` | `evidence.topeni_uzly(node_id)` | True | DELETE SET NULL; UPDATE CASCADE | `07599826316ef2d7` |
| `topeni_potrubi_smer_chk` | CHECK | `smer` | — | True | — | `692c88787fdafd17` |
| `topeni_potrubi_start_end_diff_chk` | CHECK | `start_node_id, end_node_id` | — | True | — | `472105ef9880dd45` |
| `topeni_potrubi_start_node_fk` | FK | `start_node_id` | `evidence.topeni_uzly(node_id)` | True | DELETE SET NULL; UPDATE CASCADE | `2e1e9a9555aac35e` |
| `topeni_potrubi_unique` | UNIQUE | `edge_id` | — | True | — | `ab00ea0ad4660a99` |
| `topeni_potrubi_vetev_systemu_chk` | CHECK | `vetev_systemu` | — | True | — | `fb477a364021808a` |
| `topeni_potrubi_zdroj_tepla_fk` | FK | `zdroj_tepla_id` | `evidence.ZDROJE_TEPLA(zdroj_tepla_id)` | True | DELETE SET NULL; UPDATE CASCADE | `27f2eb839abd2b6b` |
| `topení_fid_not_null` | NOT NULL | `fid` | — | True | — | `3be7c61652b10307` |
| `topení_pkey` | PK | `fid` | — | True | — | `908d57b295dd44b8` |
| `topení_topne_okruhy_fk` | FK | `topny_okruh` | `evidence.TOPNE_OKRUHY(topny_okruh)` | True | DELETE SET NULL; UPDATE CASCADE | `2bd92b7e1a764825` |
| `umisteni_mistnosti_fk` | FK | `budova, místnost, mistnost_id` | `evidence.MÍSTNOSTI(budova, místnost, mistnost_id)` | True | DELETE NO ACTION; UPDATE CASCADE | `718dadc8f1f5bb08` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `topeni_potrubi_bez_tepla_idx` | `btree` | `bez_tepla` | False | False | True | — |
| `topeni_potrubi_edge_id_idx` | `btree` | `edge_id` | False | False | True | — |
| `topeni_potrubi_end_node_id_idx` | `btree` | `end_node_id` | False | False | True | — |
| `topeni_potrubi_geom_gix` | `gist` | `geom` | False | False | True | — |
| `topeni_potrubi_start_node_id_idx` | `btree` | `start_node_id` | False | False | True | — |
| `topeni_potrubi_topny_okruh_idx` | `btree` | `topny_okruh` | False | False | True | — |
| `topeni_potrubi_unique` | `btree` | `edge_id` | True | False | True | — |
| `topení_pkey` | `btree` | `fid` | True | True | True | — |

Triggery včetně interních FK triggerů:

| Název | Čas | Událost | Úroveň | Režim | Interní | Funkce | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `RI_ConstraintTrigger_c_188462` | AFTER | INSERT | ROW | `O` | True | `pg_catalog.RI_FKey_check_ins()` | `b056affaf03919dd` |
| `RI_ConstraintTrigger_c_188463` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_check_upd()` | `62e54d8dc2018228` |
| `RI_ConstraintTrigger_c_91963` | AFTER | INSERT | ROW | `O` | True | `pg_catalog.RI_FKey_check_ins()` | `d982bf683f4eac76` |
| `RI_ConstraintTrigger_c_91964` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_check_upd()` | `f36364da360ee2ab` |
| `RI_ConstraintTrigger_c_91971` | AFTER | INSERT | ROW | `O` | True | `pg_catalog.RI_FKey_check_ins()` | `3964f59d4e94b486` |
| `RI_ConstraintTrigger_c_91972` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_check_upd()` | `6e871948b440dce4` |
| `RI_ConstraintTrigger_c_91976` | AFTER | INSERT | ROW | `O` | True | `pg_catalog.RI_FKey_check_ins()` | `d2c7f85cad2c3011` |
| `RI_ConstraintTrigger_c_91977` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_check_upd()` | `f0f21f9535b839f7` |
| `RI_ConstraintTrigger_c_93191` | AFTER | INSERT | ROW | `O` | True | `pg_catalog.RI_FKey_check_ins()` | `101fc3907f2b7db7` |
| `RI_ConstraintTrigger_c_93192` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_check_upd()` | `9f2877b144577c85` |
| `trg_fill_topeni_potrubi` | BEFORE | INSERT, UPDATE | ROW | `O` | False | `evidence.trg_fill_topeni_potrubi()` | `e1dfb917e3406fb1` |
| `trg_recompute_topeni_from_topeni_potrubi` | AFTER | INSERT, DELETE, UPDATE | STATEMENT | `O` | False | `evidence.trg_recompute_topeni_network()` | `4f8a8fea17b9ceb9` |
| `umisteni_dopln_mistnost_id` | BEFORE | INSERT, UPDATE | ROW | `O` | False | `evidence.trg_dopln_mistnost_id()` | `3b4c52b1c4527a1e` |
| `umisteni_zamkni_parovani` | BEFORE | INSERT, UPDATE | STATEMENT | `O` | False | `evidence.trg_zamkni_parovani_mistnosti()` | `33629d8c8d00f4da` |

### `evidence.topeni_uzly`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `fid` | `bigint` | True | — | — | `ff5a946e81c24315` |
| `topny_okruh` | `text` | False | — | — | — |
| `node_id` | `bigint` | True | — | — | `a24f8447e50f23a9` |
| `typ` | `text` | True | — | — | — |
| `otevreno` | `boolean` | False | — | — | `b5bea41b6c623f7c` |
| `budova` | `text` | False | — | — | — |
| `patro` | `text` | False | — | — | — |
| `mistnost` | `text` | False | — | — | — |
| `zdroj_tepla_id` | `text` | False | — | — | — |
| `popis` | `character varying(100)` | False | — | — | — |
| `geom` | `postgis.geometry(Point,3857)` | False | — | — | — |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `fyzicka_mistnost_fk` | FK | `budova, mistnost` | `evidence.MÍSTNOSTI(budova, místnost)` | True | DELETE NO ACTION; UPDATE CASCADE | `dbb172d06498538f` |
| `topeni_uzly_fid_not_null` | NOT NULL | `fid` | — | True | — | `3be7c61652b10307` |
| `topeni_uzly_node_id_key` | UNIQUE | `node_id` | — | True | — | `56b2ce2fe4e0923a` |
| `topeni_uzly_node_id_not_null` | NOT NULL | `node_id` | — | True | — | `24386470cd1107b2` |
| `topeni_uzly_pkey` | PK | `fid` | — | True | — | `908d57b295dd44b8` |
| `topeni_uzly_topne_okruhy_fk` | FK | `topny_okruh` | `evidence.TOPNE_OKRUHY(topny_okruh)` | True | DELETE SET NULL; UPDATE CASCADE | `2bd92b7e1a764825` |
| `topeni_uzly_typ_check` | CHECK | `typ` | — | True | — | `47383ac54602fcf1` |
| `topeni_uzly_typ_not_null` | NOT NULL | `typ` | — | True | — | `a9ae62df7a537b13` |
| `topeni_uzly_zdroj_tepla_fk` | FK | `zdroj_tepla_id` | `evidence.ZDROJE_TEPLA(zdroj_tepla_id)` | True | DELETE SET NULL; UPDATE CASCADE | `27f2eb839abd2b6b` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `topeni_uzly_jeden_zdroj_na_okruh_idx` | `btree` | `topny_okruh` | True | False | True | `de1d0d6c9bd7ade1` |
| `topeni_uzly_jedna_zpatecka_na_okruh_idx` | `btree` | `topny_okruh` | True | False | True | `ddfff2a3d854c642` |
| `topeni_uzly_node_id_idx` | `btree` | `node_id` | False | False | True | — |
| `topeni_uzly_node_id_key` | `btree` | `node_id` | True | False | True | — |
| `topeni_uzly_pkey` | `btree` | `fid` | True | True | True | — |
| `topeni_uzly_topny_okruh_idx` | `btree` | `topny_okruh` | False | False | True | — |
| `topeni_uzly_typ_idx` | `btree` | `typ` | False | False | True | — |

Triggery včetně interních FK triggerů:

| Název | Čas | Událost | Úroveň | Režim | Interní | Funkce | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `RI_ConstraintTrigger_a_105369` | AFTER | DELETE | ROW | `O` | True | `pg_catalog.RI_FKey_noaction_del()` | `f12fccd569db6306` |
| `RI_ConstraintTrigger_a_105370` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_noaction_upd()` | `ee882968e1801aa9` |
| `RI_ConstraintTrigger_a_105374` | AFTER | DELETE | ROW | `O` | True | `pg_catalog.RI_FKey_noaction_del()` | `58f9da093fc706af` |
| `RI_ConstraintTrigger_a_105375` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_noaction_upd()` | `5a6174b352c8103b` |
| `RI_ConstraintTrigger_a_180137` | AFTER | DELETE | ROW | `O` | True | `pg_catalog.RI_FKey_noaction_del()` | `2d070dbd8849b51a` |
| `RI_ConstraintTrigger_a_180138` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_noaction_upd()` | `52b0708abde6e35f` |
| `RI_ConstraintTrigger_a_180142` | AFTER | DELETE | ROW | `O` | True | `pg_catalog.RI_FKey_noaction_del()` | `a7d5679e0506e7a7` |
| `RI_ConstraintTrigger_a_180143` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_noaction_upd()` | `bf360f17c3889f4b` |
| `RI_ConstraintTrigger_a_91969` | AFTER | DELETE | ROW | `O` | True | `pg_catalog.RI_FKey_setnull_del()` | `593958b6d21de48f` |
| `RI_ConstraintTrigger_a_91970` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_cascade_upd()` | `316a97d879a653e5` |
| `RI_ConstraintTrigger_a_91974` | AFTER | DELETE | ROW | `O` | True | `pg_catalog.RI_FKey_setnull_del()` | `59798dcfb5decb88` |
| `RI_ConstraintTrigger_a_91975` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_cascade_upd()` | `d1ba7f9e53c4233d` |
| `RI_ConstraintTrigger_a_92001` | AFTER | DELETE | ROW | `O` | True | `pg_catalog.RI_FKey_setnull_del()` | `8fc6018ddf658905` |
| `RI_ConstraintTrigger_a_92002` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_cascade_upd()` | `9b640ee398cfb215` |
| `RI_ConstraintTrigger_a_92006` | AFTER | DELETE | ROW | `O` | True | `pg_catalog.RI_FKey_setnull_del()` | `74e21e37f1e2cf98` |
| `RI_ConstraintTrigger_a_92007` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_cascade_upd()` | `098701e0788bb15e` |
| `RI_ConstraintTrigger_a_92017` | AFTER | DELETE | ROW | `O` | True | `pg_catalog.RI_FKey_setnull_del()` | `e03b4b01f333cb88` |
| `RI_ConstraintTrigger_a_92018` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_cascade_upd()` | `2d7c76e9f8dc88a6` |
| `RI_ConstraintTrigger_a_92025` | AFTER | DELETE | ROW | `O` | True | `pg_catalog.RI_FKey_setnull_del()` | `fc615efb9da66e2a` |
| `RI_ConstraintTrigger_a_92026` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_cascade_upd()` | `dced358c1027dc61` |
| `RI_ConstraintTrigger_c_188557` | AFTER | INSERT | ROW | `O` | True | `pg_catalog.RI_FKey_check_ins()` | `ea4f5ee69763eac4` |
| `RI_ConstraintTrigger_c_188558` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_check_upd()` | `b8189ee017e2eff6` |
| `RI_ConstraintTrigger_c_91932` | AFTER | INSERT | ROW | `O` | True | `pg_catalog.RI_FKey_check_ins()` | `2b48180f5dc36ef0` |
| `RI_ConstraintTrigger_c_91933` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_check_upd()` | `e84f6ebbfc8a542d` |
| `RI_ConstraintTrigger_c_93864` | AFTER | INSERT | ROW | `O` | True | `pg_catalog.RI_FKey_check_ins()` | `87c0a233749f812d` |
| `RI_ConstraintTrigger_c_93865` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_check_upd()` | `4b582d1cab005f41` |
| `prazdne_umisteni_na_null` | BEFORE | INSERT, UPDATE | ROW | `O` | False | `evidence.trg_prazdne_umisteni_na_null()` | `5a7975cdc671ab8a` |
| `trg_recompute_topeni_from_topeni_uzly` | AFTER | INSERT, DELETE, UPDATE | STATEMENT | `O` | False | `evidence.trg_refresh_topeni_potrubi_from_uzly()` | `db7426d8ddbc00a0` |

### `evidence.vodomery_identifikace`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `identifikace` | `character varying(250)` | True | — | — | — |
| `first_seen_at` | `timestamp with time zone` | True | — | — | — |
| `last_seen_at` | `timestamp with time zone` | False | — | — | — |
| `source_present` | `boolean` | True | — | — | — |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `vodomery_identifikace_check` | CHECK | `last_seen_at, first_seen_at` | — | True | — | `7ba776d6c4f6caaa` |
| `vodomery_identifikace_check1` | CHECK | `source_present, last_seen_at` | — | True | — | `5e772c4ca374a649` |
| `vodomery_identifikace_first_seen_at_not_null` | NOT NULL | `first_seen_at` | — | True | — | `fe4dcd0e1f277e37` |
| `vodomery_identifikace_identifikace_check` | CHECK | `identifikace` | — | True | — | `b6c8c0de836713f2` |
| `vodomery_identifikace_identifikace_not_null` | NOT NULL | `identifikace` | — | True | — | `9790c65f6a970a78` |
| `vodomery_identifikace_pkey` | PK | `identifikace` | — | True | — | `e88e07fae847a8f8` |
| `vodomery_identifikace_source_present_not_null` | NOT NULL | `source_present` | — | True | — | `ff01e215d230153a` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `vodomery_identifikace_pkey` | `btree` | `identifikace` | True | True | True | — |

Triggery včetně interních FK triggerů:

| Název | Čas | Událost | Úroveň | Režim | Interní | Funkce | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `RI_ConstraintTrigger_a_166334` | AFTER | DELETE | ROW | `O` | True | `pg_catalog.RI_FKey_restrict_del()` | `5a2ba859f2064e08` |
| `RI_ConstraintTrigger_a_166335` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_restrict_upd()` | `2cb31eb06beba64e` |
| `RI_ConstraintTrigger_a_166339` | AFTER | DELETE | ROW | `O` | True | `pg_catalog.RI_FKey_restrict_del()` | `b1cc67ee0fb56180` |
| `RI_ConstraintTrigger_a_166340` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_restrict_upd()` | `1d5c2b7b2fd6bdb9` |
| `RI_ConstraintTrigger_a_166344` | AFTER | DELETE | ROW | `O` | True | `pg_catalog.RI_FKey_restrict_del()` | `9c35149cc22a5a61` |
| `RI_ConstraintTrigger_a_166345` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_restrict_upd()` | `d3620fd342b2ea20` |
| `RI_ConstraintTrigger_a_166349` | AFTER | DELETE | ROW | `O` | True | `pg_catalog.RI_FKey_restrict_del()` | `9b1542dc9c9c1792` |
| `RI_ConstraintTrigger_a_166350` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_restrict_upd()` | `ed2a0181f459c5f3` |
| `RI_ConstraintTrigger_a_166354` | AFTER | DELETE | ROW | `O` | True | `pg_catalog.RI_FKey_restrict_del()` | `2401ab412de11cc2` |
| `RI_ConstraintTrigger_a_166355` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_restrict_upd()` | `2482bb45df2857b1` |

### `evidence.vodomery_identifikace_sync`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `source_name` | `character varying(64)` | True | — | — | — |
| `revision` | `bigint` | True | — | — | — |
| `last_attempt_at` | `timestamp with time zone` | True | — | — | — |
| `last_success_at` | `timestamp with time zone` | False | — | — | — |
| `status` | `character varying(24)` | True | — | — | — |
| `last_error_code` | `character varying(64)` | False | — | — | — |
| `accepted_key_count` | `bigint` | True | — | — | — |
| `accepted_key_hash` | `character varying(64)` | False | — | — | — |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `vodomery_identifikace_sync_accepted_key_count_check` | CHECK | `accepted_key_count` | — | True | — | `1f9e5194a0fe4226` |
| `vodomery_identifikace_sync_accepted_key_count_not_null` | NOT NULL | `accepted_key_count` | — | True | — | `ceb386e22f4bd7ef` |
| `vodomery_identifikace_sync_accepted_key_hash_check` | CHECK | `accepted_key_hash` | — | True | — | `1074907d2b89e6cb` |
| `vodomery_identifikace_sync_check` | CHECK | `last_success_at, last_attempt_at` | — | True | — | `14d19275a2a4e272` |
| `vodomery_identifikace_sync_check1` | CHECK | `revision, last_success_at, accepted_key_hash, accepted_key_count, status` | — | True | — | `b08b9f891cd38198` |
| `vodomery_identifikace_sync_check2` | CHECK | `status, last_error_code` | — | True | — | `8e045cf73f6b7126` |
| `vodomery_identifikace_sync_last_attempt_at_not_null` | NOT NULL | `last_attempt_at` | — | True | — | `cee782482cfe8ecd` |
| `vodomery_identifikace_sync_last_error_code_check` | CHECK | `last_error_code` | — | True | — | `3f4d85bb44fe7f7e` |
| `vodomery_identifikace_sync_pkey` | PK | `source_name` | — | True | — | `f6610bacc7ce3e9f` |
| `vodomery_identifikace_sync_revision_check` | CHECK | `revision` | — | True | — | `516ba81339ddb3f3` |
| `vodomery_identifikace_sync_revision_not_null` | NOT NULL | `revision` | — | True | — | `de35bd2697461118` |
| `vodomery_identifikace_sync_source_name_check` | CHECK | `source_name` | — | True | — | `da98bbdcd9d65be7` |
| `vodomery_identifikace_sync_source_name_not_null` | NOT NULL | `source_name` | — | True | — | `0cf466f2518fe681` |
| `vodomery_identifikace_sync_status_check` | CHECK | `status` | — | True | — | `348f3431f5e2c175` |
| `vodomery_identifikace_sync_status_not_null` | NOT NULL | `status` | — | True | — | `777d325c7cfc2c75` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `vodomery_identifikace_sync_pkey` | `btree` | `source_name` | True | True | True | — |

### `evidence.vodovod SČVK`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `fid` | `bigint` | True | — | — | — |
| `Layer` | `character varying` | False | — | — | — |
| `SubClasses` | `character varying` | False | — | — | — |
| `RawCodeValues` | `character varying` | False | — | — | — |
| `Linetype` | `character varying` | False | — | — | — |
| `EntityHandle` | `character varying` | False | — | — | — |
| `ogr_style` | `character varying` | False | — | — | — |
| `color` | `character varying` | False | — | — | — |
| `geom` | `postgis.geometry(LineString,3857)` | False | — | — | — |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `vodovod SČVK_fid_not_null` | NOT NULL | `fid` | — | True | — | `3be7c61652b10307` |
| `vodovod SČVK_pkey` | PK | `fid` | — | True | — | `908d57b295dd44b8` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `vodovod SČVK_pkey` | `btree` | `fid` | True | True | True | — |

### `evidence.vodovodni_potrubi`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `fid` | `bigint` | True | — | — | `a9d1ae5af56ac67a` |
| `edge_id` | `bigint` | False | — | — | `3ade6e9c2d8195d3` |
| `start_node_id` | `bigint` | False | — | — | — |
| `end_node_id` | `bigint` | False | — | — | — |
| `větev` | `character varying` | False | — | — | — |
| `obousměr` | `boolean` | False | — | — | — |
| `otevřeno` | `boolean` | False | — | — | — |
| `DN` | `bigint` | False | — | — | — |
| `materiál` | `character varying` | False | — | — | — |
| `popis` | `character varying` | False | — | — | — |
| `smer` | `bigint` | False | — | — | — |
| `bez_vody` | `boolean` | False | — | — | — |
| `stav_prutoku` | `character varying(20)` | False | — | — | — |
| `budova` | `character varying` | False | — | — | — |
| `patro` | `character varying` | False | — | — | — |
| `místnost` | `character varying` | False | — | — | — |
| `mistnost_id` | `text` | False | — | — | — |
| `vnitřní rozvod` | `boolean` | False | — | — | — |
| `páteřní rozvod` | `boolean` | False | — | — | — |
| `požární voda` | `boolean` | False | — | — | — |
| `teplota` | `character varying(10)` | False | — | — | — |
| `za_redukcnim_ventilem` | `boolean` | True | — | — | `fcbcf165908dd18a` |
| `za_filtrem` | `boolean` | True | — | — | `fcbcf165908dd18a` |
| `neovereno` | `boolean` | False | — | — | — |
| `geom` | `postgis.geometry(MultiLineString,3857)` | False | — | — | — |
| `stav_tuv` | `text` | False | — | — | — |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `umisteni_mistnosti_fk` | FK | `budova, místnost, mistnost_id` | `evidence.MÍSTNOSTI(budova, místnost, mistnost_id)` | True | DELETE NO ACTION; UPDATE CASCADE | `718dadc8f1f5bb08` |
| `vodovodni_potrubi_fid_not_null` | NOT NULL | `fid` | — | True | — | `3be7c61652b10307` |
| `vodovodni_potrubi_pkey` | PK | `fid` | — | True | — | `908d57b295dd44b8` |
| `vodovodni_potrubi_stav_tuv_check` | CHECK | `stav_tuv` | — | True | — | `0b76a194301d77eb` |
| `vodovodni_potrubi_za_filtrem_not_null` | NOT NULL | `za_filtrem` | — | True | — | `a9bb8fc452b8327d` |
| `vodovodni_potrubi_za_redukcnim_ventilem_not_null` | NOT NULL | `za_redukcnim_ventilem` | — | True | — | `9418769a33d7f6b5` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `vodovodni_potrubi_end_idx` | `btree` | `end_node_id` | False | False | True | — |
| `vodovodni_potrubi_geom_idx` | `gist` | `geom` | False | False | True | — |
| `vodovodni_potrubi_pkey` | `btree` | `fid` | True | True | True | — |
| `vodovodni_potrubi_start_idx` | `btree` | `start_node_id` | False | False | True | — |

Triggery včetně interních FK triggerů:

| Název | Čas | Událost | Úroveň | Režim | Interní | Funkce | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `RI_ConstraintTrigger_c_188467` | AFTER | INSERT | ROW | `O` | True | `pg_catalog.RI_FKey_check_ins()` | `580dfe66a144734f` |
| `RI_ConstraintTrigger_c_188468` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_check_upd()` | `2aed2ab9aa12f25a` |
| `trg_recompute_network_potrubi` | AFTER | INSERT, DELETE, UPDATE | STATEMENT | `O` | False | `evidence.trg_recompute_network()` | `abb3886e3fec9435` |
| `trg_set_nodes` | BEFORE | INSERT, UPDATE | ROW | `O` | False | `evidence.set_nodes_vodovodni_potrubi()` | `e0cd251edc3e4413` |
| `umisteni_dopln_mistnost_id` | BEFORE | INSERT, UPDATE | ROW | `O` | False | `evidence.trg_dopln_mistnost_id()` | `b4968317d978c891` |
| `umisteni_zamkni_parovani` | BEFORE | INSERT, UPDATE | STATEMENT | `O` | False | `evidence.trg_zamkni_parovani_mistnosti()` | `851715a4d9851eea` |

### `evidence.vodovodni_uzly`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `fid` | `bigint` | True | — | — | `5212cccfc0ba328e` |
| `větev` | `character varying(30)` | False | — | — | — |
| `popis` | `character varying(30)` | False | — | — | — |
| `node_id` | `bigint` | False | — | — | `5f1044c4f8ec9de2` |
| `typ` | `character varying(20)` | True | — | — | — |
| `otevřeno` | `boolean` | False | — | — | — |
| `budova` | `character varying` | False | — | — | — |
| `patro` | `character varying` | False | — | — | — |
| `místnost` | `character varying` | False | — | — | — |
| `mistnost_id` | `text` | False | — | — | — |
| `vnitřní rozvod` | `boolean` | False | — | — | — |
| `páteřní rozvod` | `boolean` | False | — | — | — |
| `geom` | `postgis.geometry(Point,3857)` | False | — | — | — |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `umisteni_mistnosti_fk` | FK | `budova, místnost, mistnost_id` | `evidence.MÍSTNOSTI(budova, místnost, mistnost_id)` | True | DELETE NO ACTION; UPDATE CASCADE | `718dadc8f1f5bb08` |
| `vodovodni_uzly_typ_check` | CHECK | `typ` | — | True | — | `e9ff6f109e3cf7b3` |
| `vodovodni_uzly_typ_not_null` | NOT NULL | `typ` | — | True | — | `a9ae62df7a537b13` |
| `vodovodní uzly_fid_not_null` | NOT NULL | `fid` | — | True | — | `3be7c61652b10307` |
| `vodovodní uzly_pkey` | PK | `fid` | — | True | — | `908d57b295dd44b8` |
| `vodovodní_uzly_unique` | UNIQUE | `node_id` | — | True | — | `56b2ce2fe4e0923a` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `vodovodni_uzly_geom_idx` | `gist` | `geom` | False | False | True | — |
| `vodovodni_uzly_node_id_idx` | `btree` | `node_id` | False | False | True | — |
| `vodovodní uzly_pkey` | `btree` | `fid` | True | True | True | — |
| `vodovodní_uzly_unique` | `btree` | `node_id` | True | False | True | — |

Triggery včetně interních FK triggerů:

| Název | Čas | Událost | Úroveň | Režim | Interní | Funkce | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `RI_ConstraintTrigger_a_130932` | AFTER | DELETE | ROW | `O` | True | `pg_catalog.RI_FKey_restrict_del()` | `52be7da1517ce001` |
| `RI_ConstraintTrigger_a_130933` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_cascade_upd()` | `497a925254a614c1` |
| `RI_ConstraintTrigger_a_180775` | AFTER | DELETE | ROW | `O` | True | `pg_catalog.RI_FKey_noaction_del()` | `d480a05b033157b5` |
| `RI_ConstraintTrigger_a_180776` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_noaction_upd()` | `49d5602947dc385f` |
| `RI_ConstraintTrigger_a_180780` | AFTER | DELETE | ROW | `O` | True | `pg_catalog.RI_FKey_noaction_del()` | `62bb55477590e321` |
| `RI_ConstraintTrigger_a_180781` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_noaction_upd()` | `7ec20775af2aa576` |
| `RI_ConstraintTrigger_a_180785` | AFTER | DELETE | ROW | `O` | True | `pg_catalog.RI_FKey_noaction_del()` | `6fbd548cd8245a81` |
| `RI_ConstraintTrigger_a_180786` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_noaction_upd()` | `899401bd87a7e180` |
| `RI_ConstraintTrigger_c_188407` | AFTER | INSERT | ROW | `O` | True | `pg_catalog.RI_FKey_check_ins()` | `b3edf821e10ec2ea` |
| `RI_ConstraintTrigger_c_188408` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_check_upd()` | `963a4538678e8ded` |
| `trg_recompute_network` | AFTER | INSERT, DELETE, UPDATE | STATEMENT | `O` | False | `evidence.trg_recompute_network()` | `665c4d3cc4aa41c1` |
| `trg_validate_hydrant_node_type` | BEFORE | UPDATE | ROW | `O` | False | `evidence.trg_validate_hydrant_node_type()` | `18f832d3cff5b433` |
| `umisteni_dopln_mistnost_id` | BEFORE | INSERT, UPDATE | ROW | `O` | False | `evidence.trg_dopln_mistnost_id()` | `313dc9be996ef6e0` |
| `umisteni_zamkni_parovani` | BEFORE | INSERT, UPDATE | STATEMENT | `O` | False | `evidence.trg_zamkni_parovani_mistnosti()` | `1da8d15cce77a137` |

### `evidence.vzt_rozvody_uzly`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `fid` | `bigint` | True | `d` | — | — |
| `node_id` | `bigint` | True | — | — | `bf959ebecc7bc820` |
| `typ` | `text` | True | — | — | — |
| `geom` | `postgis.geometry(Point,3857)` | True | — | — | — |
| `budova` | `character varying` | False | — | — | — |
| `patro` | `character varying` | False | — | — | — |
| `místnost` | `character varying` | False | — | — | — |
| `mistnost_id` | `text` | False | — | `s` | `efd19b27b7e70aa5` |
| `obsluhovana_mistnost_id` | `text` | False | — | — | — |
| `otevreno` | `boolean` | False | — | — | — |
| `popis` | `text` | False | — | — | — |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `fyzicka_mistnost_fk` | FK | `budova, místnost` | `evidence.MÍSTNOSTI(budova, místnost)` | True | DELETE NO ACTION; UPDATE CASCADE | `72d7bdd6fcab913b` |
| `obsluhovana_mistnost_fk` | FK | `obsluhovana_mistnost_id` | `evidence.MÍSTNOSTI(mistnost_id)` | True | DELETE NO ACTION; UPDATE CASCADE | `b388af172066486a` |
| `vzt_rozvody_uzly_fid_not_null` | NOT NULL | `fid` | — | True | — | `3be7c61652b10307` |
| `vzt_rozvody_uzly_geom_not_null` | NOT NULL | `geom` | — | True | — | `3ed5d6b874eef267` |
| `vzt_rozvody_uzly_node_id_key` | UNIQUE | `node_id` | — | True | — | `56b2ce2fe4e0923a` |
| `vzt_rozvody_uzly_node_id_not_null` | NOT NULL | `node_id` | — | True | — | `24386470cd1107b2` |
| `vzt_rozvody_uzly_pkey` | PK | `fid` | — | True | — | `908d57b295dd44b8` |
| `vzt_rozvody_uzly_typ_not_null` | NOT NULL | `typ` | — | True | — | `a9ae62df7a537b13` |
| `vzt_uzly_obsluhovana_mistnost` | CHECK | `typ, obsluhovana_mistnost_id` | — | True | — | `89fb13c3116728c4` |
| `vzt_uzly_otevreno` | CHECK | `typ, otevreno` | — | True | — | `49e00001de8dcbb3` |
| `vzt_uzly_typ` | CHECK | `typ` | — | True | — | `4937c778e542ac84` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `vzt_rozvody_uzly_geom_idx` | `gist` | `geom` | False | False | True | — |
| `vzt_rozvody_uzly_node_id_key` | `btree` | `node_id` | True | False | True | — |
| `vzt_rozvody_uzly_pkey` | `btree` | `fid` | True | True | True | — |

Triggery včetně interních FK triggerů:

| Název | Čas | Událost | Úroveň | Režim | Interní | Funkce | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `RI_ConstraintTrigger_a_182787` | AFTER | DELETE | ROW | `O` | True | `pg_catalog.RI_FKey_noaction_del()` | `b0fdd8addd3a7fc9` |
| `RI_ConstraintTrigger_a_182788` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_noaction_upd()` | `a52d3c3d9e2843cf` |
| `RI_ConstraintTrigger_a_182792` | AFTER | DELETE | ROW | `O` | True | `pg_catalog.RI_FKey_noaction_del()` | `4b5e0d7139b4d881` |
| `RI_ConstraintTrigger_a_182793` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_noaction_upd()` | `437099c283a3ca76` |
| `RI_ConstraintTrigger_a_182797` | AFTER | DELETE | ROW | `O` | True | `pg_catalog.RI_FKey_noaction_del()` | `06b7e8ccc6af52b3` |
| `RI_ConstraintTrigger_a_182798` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_noaction_upd()` | `d9a8a84397f11446` |
| `RI_ConstraintTrigger_a_182802` | AFTER | DELETE | ROW | `O` | True | `pg_catalog.RI_FKey_noaction_del()` | `22cf82f837d9465b` |
| `RI_ConstraintTrigger_a_182803` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_noaction_upd()` | `8832ac297e11142a` |
| `RI_ConstraintTrigger_c_188552` | AFTER | INSERT | ROW | `O` | True | `pg_catalog.RI_FKey_check_ins()` | `bf33b542574610d9` |
| `RI_ConstraintTrigger_c_188553` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_check_upd()` | `5538279956d644c0` |
| `RI_ConstraintTrigger_c_188562` | AFTER | INSERT | ROW | `O` | True | `pg_catalog.RI_FKey_check_ins()` | `f7731663f1de6207` |
| `RI_ConstraintTrigger_c_188563` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_check_upd()` | `29ed4f3aecc97efb` |
| `prazdne_umisteni_na_null` | BEFORE | INSERT, UPDATE | ROW | `O` | False | `evidence.trg_prazdne_umisteni_na_null()` | `41a215355ee7b91c` |
| `vzt_over_zmenu_typu_uzlu` | BEFORE | UPDATE | ROW | `O` | False | `evidence.trg_vzt_over_zmenu_typu_uzlu()` | `0ae43c7710bccdab` |

### `evidence.v_DVEŘE`

Typ: **view**; vlastník: `tra`; definice SQL: SHA-256 `98743a800b284b98`; zdrojové relace: `evidence.DVEŘE`, `revize.v_aktualni_revize`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `fid` | `bigint` | False | — | — | — |
| `geom` | `postgis.geometry(MultiLineString,3857)` | False | — | — | — |
| `budova` | `character varying` | False | — | — | — |
| `patro` | `character varying` | False | — | — | — |
| `místnost` | `character varying` | False | — | — | — |
| `požární odolnost` | `character varying(50)` | False | — | — | — |
| `mistnost_id` | `text` | False | — | — | — |
| `šířka` | `bigint` | False | — | — | — |
| `výška` | `bigint` | False | — | — | — |
| `revize_id` | `integer` | False | — | — | — |
| `revize_datum` | `date` | False | — | — | — |
| `revize_delka_platnosti` | `numeric(4,2)` | False | — | — | — |
| `revize_datum_platnosti` | `date` | False | — | — | — |
| `revize_typ_zarizeni` | `character varying(100)` | False | — | — | — |
| `revize_nazev` | `character varying(255)` | False | — | — | — |
| `revize_dodavatel` | `character varying(200)` | False | — | — | — |
| `revize_servisni_smlouva` | `character varying(500)` | False | — | — | — |
| `revize_soubor` | `character varying(500)` | False | — | — | — |
| `revize_poznamka` | `text` | False | — | — | — |
| `foto` | `character varying` | False | — | — | — |

### `evidence.v_HASÍCÍ PŘÍSTROJE`

Typ: **view**; vlastník: `tra`; definice SQL: SHA-256 `bcce39121e71fd3b`; zdrojové relace: `evidence.HASÍCÍ PŘÍSTROJE`, `revize.v_aktualni_revize`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `fid` | `bigint` | False | — | — | — |
| `geom` | `postgis.geometry(Point,3857)` | False | — | — | — |
| `výrobce` | `character varying(15)` | False | — | — | — |
| `druh` | `character varying(15)` | False | — | — | — |
| `typ` | `character varying(10)` | False | — | — | — |
| `vydatnost` | `character varying(10)` | False | — | — | — |
| `výrobní_číslo` | `character varying` | False | — | — | — |
| `místnost` | `character varying(10)` | False | — | — | — |
| `patro` | `character varying(10)` | False | — | — | — |
| `budova` | `character varying(10)` | False | — | — | — |
| `foto` | `text` | False | — | — | — |
| `mistnost_id` | `text` | False | — | — | — |
| `revize_id` | `integer` | False | — | — | — |
| `revize_datum` | `date` | False | — | — | — |
| `revize_delka_platnosti` | `numeric(4,2)` | False | — | — | — |
| `revize_datum_platnosti` | `date` | False | — | — | — |
| `revize_typ_zarizeni` | `character varying(100)` | False | — | — | — |
| `revize_nazev` | `character varying(255)` | False | — | — | — |
| `revize_dodavatel` | `character varying(200)` | False | — | — | — |
| `revize_servisni_smlouva` | `character varying(500)` | False | — | — | — |
| `revize_soubor` | `character varying(500)` | False | — | — | — |
| `revize_poznamka` | `text` | False | — | — | — |

### `evidence.v_HROMOSVODY`

Typ: **view**; vlastník: `tra`; definice SQL: SHA-256 `4423c20186d4f113`; zdrojové relace: `evidence.HROMOSVODY`, `revize.v_aktualni_revize`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `fid` | `bigint` | False | — | — | — |
| `geom` | `postgis.geometry(MultiLineString,3857)` | False | — | — | — |
| `budova` | `character varying` | False | — | — | — |
| `revize_id` | `integer` | False | — | — | — |
| `revize_datum` | `date` | False | — | — | — |
| `revize_delka_platnosti` | `numeric(4,2)` | False | — | — | — |
| `revize_datum_platnosti` | `date` | False | — | — | — |
| `revize_typ_zarizeni` | `character varying(100)` | False | — | — | — |
| `revize_nazev` | `character varying(255)` | False | — | — | — |
| `revize_dodavatel` | `character varying(200)` | False | — | — | — |
| `revize_servisni_smlouva` | `character varying(500)` | False | — | — | — |
| `revize_soubor` | `character varying(500)` | False | — | — | — |
| `revize_poznamka` | `text` | False | — | — | — |

### `evidence.v_HYDRANTY`

Typ: **view**; vlastník: `tra`; definice SQL: SHA-256 `0312cce79774ad16`; zdrojové relace: `evidence.HYDRANTY`, `revize.v_aktualni_revize`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `fid` | `bigint` | False | — | — | — |
| `geom` | `postgis.geometry(Polygon,3857)` | False | — | — | — |
| `číslo` | `integer` | False | — | — | — |
| `průměr_hubice_v_mm` | `integer` | False | — | — | — |
| `místnost` | `character varying(10)` | False | — | — | — |
| `patro` | `character varying(10)` | False | — | — | — |
| `budova` | `character varying(10)` | False | — | — | — |
| `typ` | `character varying(5)` | False | — | — | — |
| `foto` | `text` | False | — | — | — |
| `mistnost_id` | `text` | False | — | — | — |
| `bez_vody` | `boolean` | False | — | — | — |
| `node_id` | `integer` | False | — | — | — |
| `revize_id` | `integer` | False | — | — | — |
| `revize_datum` | `date` | False | — | — | — |
| `revize_delka_platnosti` | `numeric(4,2)` | False | — | — | — |
| `revize_datum_platnosti` | `date` | False | — | — | — |
| `revize_typ_zarizeni` | `character varying(100)` | False | — | — | — |
| `revize_nazev` | `character varying(255)` | False | — | — | — |
| `revize_dodavatel` | `character varying(200)` | False | — | — | — |
| `revize_servisni_smlouva` | `character varying(500)` | False | — | — | — |
| `revize_soubor` | `character varying(500)` | False | — | — | — |
| `revize_poznamka` | `text` | False | — | — | — |

### `evidence.v_KALORIMETRY`

Typ: **view**; vlastník: `tra`; definice SQL: SHA-256 `8df5c235e2d3feff`; zdrojové relace: `evidence.topeni_uzly`, `monitoring.posledni_mereni_kalorimetry`, `mssql.Zarizeni_kalorimetry`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `fid` | `bigint` | False | — | — | — |
| `geom` | `postgis.geometry(Point,3857)` | False | — | — | — |
| `node_id` | `bigint` | False | — | — | — |
| `typ` | `text` | False | — | — | — |
| `budova` | `text` | False | — | — | — |
| `patro` | `text` | False | — | — | — |
| `mistnost` | `text` | False | — | — | — |
| `topny_okruh` | `text` | False | — | — | — |
| `otevreno` | `boolean` | False | — | — | — |
| `identifikace` | `character varying(250)` | False | — | — | — |
| `seriove_cislo` | `bigint` | False | — | — | — |
| `MBUS` | `bigint` | False | — | — | — |
| `objekt` | `character varying(250)` | False | — | — | — |
| `evidence_mistnost` | `character varying(250)` | False | — | — | — |
| `umisteni` | `character varying(250)` | False | — | — | — |
| `napaji` | `character varying(250)` | False | — | — | — |
| `zdroj` | `character varying(250)` | False | — | — | — |
| `zdroj_mereni` | `character varying(250)` | False | — | — | — |
| `koncovy_odberatel` | `character varying(250)` | False | — | — | — |
| `platnost_cejchu` | `timestamp without time zone` | False | — | — | — |
| `evidence_patro` | `character varying(10)` | False | — | — | — |
| `poznamka_kalorimetry` | `character varying(250)` | False | — | — | — |
| `foto` | `character varying(550)` | False | — | — | — |
| `posledni_mereni_datum` | `timestamp without time zone` | False | — | — | — |
| `posledni_stav` | `double precision` | False | — | — | — |

### `evidence.v_KLIMATIZACE`

Typ: **view**; vlastník: `tra`; definice SQL: SHA-256 `90b152b20426dbbf`; zdrojové relace: `evidence.KLIMATIZACE`, `revize.v_aktualni_revize`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `fid` | `bigint` | False | — | — | — |
| `geom` | `postgis.geometry(Polygon,3857)` | False | — | — | — |
| `výrobce` | `character varying` | False | — | — | — |
| `typ` | `character varying` | False | — | — | — |
| `chladivo` | `character varying` | False | — | — | — |
| `rok_výroby` | `date` | False | — | — | — |
| `evidenční_kniha` | `bigint` | False | — | — | — |
| `místnost` | `character varying` | False | — | — | — |
| `patro` | `character varying` | False | — | — | — |
| `budova` | `character varying` | False | — | — | — |
| `výrobní_číslo` | `character varying` | False | — | — | — |
| `množství_chladiva_(kg)` | `numeric` | False | — | — | — |
| `druh` | `character varying(50)` | False | — | — | — |
| `mistnost_id` | `text` | False | — | — | — |
| `revize_id` | `integer` | False | — | — | — |
| `revize_datum` | `date` | False | — | — | — |
| `revize_delka_platnosti` | `numeric(4,2)` | False | — | — | — |
| `revize_datum_platnosti` | `date` | False | — | — | — |
| `revize_typ_zarizeni` | `character varying(100)` | False | — | — | — |
| `revize_nazev` | `character varying(255)` | False | — | — | — |
| `revize_dodavatel` | `character varying(200)` | False | — | — | — |
| `revize_servisni_smlouva` | `character varying(500)` | False | — | — | — |
| `revize_soubor` | `character varying(500)` | False | — | — | — |
| `revize_poznamka` | `text` | False | — | — | — |
| `foto` | `character varying` | False | — | — | — |
| `mimo_provoz` | `boolean` | False | — | — | — |
| `bez_chladu` | `boolean` | False | — | — | — |
| `chladivovy_okruh_id` | `text` | False | — | — | — |
| `node_id_privod_chladivo` | `bigint` | False | — | — | — |
| `node_id_zpatecka_chladivo` | `bigint` | False | — | — | — |

### `evidence.v_MANOMETRY`

Typ: **view**; vlastník: `tra`; definice SQL: SHA-256 `e11176ba3ad65669`; zdrojové relace: `evidence.vodovodni_uzly`, `monitoring.posledni_mereni_manometry`, `mssql.Zarizeni_manometry`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `fid` | `bigint` | False | — | — | — |
| `geom` | `postgis.geometry(Point,3857)` | False | — | — | — |
| `node_id` | `bigint` | False | — | — | — |
| `typ` | `character varying(20)` | False | — | — | — |
| `budova` | `character varying` | False | — | — | — |
| `patro` | `character varying` | False | — | — | — |
| `místnost` | `character varying` | False | — | — | — |
| `mistnost_id` | `text` | False | — | — | — |
| `větev` | `character varying(30)` | False | — | — | — |
| `popis` | `character varying(30)` | False | — | — | — |
| `otevřeno` | `boolean` | False | — | — | — |
| `identifikace` | `character varying(250)` | False | — | — | — |
| `seriove_cislo` | `character varying` | False | — | — | — |
| `foto` | `character varying(550)` | False | — | — | — |
| `posledni_mereni_datum` | `timestamp without time zone` | False | — | — | — |
| `posledni_stav` | `double precision` | False | — | — | — |

### `evidence.v_PATRA_GEOMETRY`

Typ: **view**; vlastník: `tra`; definice SQL: SHA-256 `59b0ac81346e49e4`; zdrojové relace: `evidence.MÍSTNOSTI`, `evidence.PATRA`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `fid` | `integer` | False | — | — | — |
| `budova` | `character varying(10)` | False | — | — | — |
| `patro` | `text` | False | — | — | — |
| `poradi` | `integer` | False | — | — | — |
| `popis` | `text` | False | — | — | — |
| `pocet_mistnosti` | `bigint` | False | — | — | — |
| `geom` | `postgis.geometry(MultiPolygon,3857)` | False | — | — | — |

### `evidence.v_PLYNOMĚRY`

Typ: **view**; vlastník: `tra`; definice SQL: SHA-256 `e23e20a85e170080`; zdrojové relace: `evidence.plynovodni_uzly`, `monitoring.posledni_mereni_plynomery`, `mssql.Zarizeni_plynomery`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `fid` | `bigint` | False | — | — | — |
| `geom` | `postgis.geometry(Point,3857)` | False | — | — | — |
| `node_id` | `bigint` | False | — | — | — |
| `typ` | `character varying(20)` | False | — | — | — |
| `budova` | `character varying` | False | — | — | — |
| `patro` | `character varying` | False | — | — | — |
| `místnost` | `character varying` | False | — | — | — |
| `mistnost_id` | `text` | False | — | — | — |
| `větev` | `character varying(30)` | False | — | — | — |
| `popis` | `character varying(30)` | False | — | — | — |
| `otevřeno` | `boolean` | False | — | — | — |
| `identifikace` | `character varying(250)` | False | — | — | — |
| `seriove_cislo` | `character varying(250)` | False | — | — | — |
| `MBUS` | `character varying(250)` | False | — | — | — |
| `pozice` | `character varying(250)` | False | — | — | — |
| `podruzny` | `character varying(250)` | False | — | — | — |
| `mistnost` | `character varying(250)` | False | — | — | — |
| `objekt` | `character varying(50)` | False | — | — | — |
| `umisteni` | `character varying(250)` | False | — | — | — |
| `napaji` | `character varying(250)` | False | — | — | — |
| `koncovy_odberatel` | `character varying(250)` | False | — | — | — |
| `platnost_cejchu` | `timestamp without time zone` | False | — | — | — |
| `poznamka_plynomery` | `character varying(250)` | False | — | — | — |
| `evidence_patro` | `character varying(10)` | False | — | — | — |
| `foto` | `character varying(550)` | False | — | — | — |
| `posledni_mereni_datum` | `timestamp without time zone` | False | — | — | — |
| `posledni_stav` | `double precision` | False | — | — | — |

### `evidence.v_PLYNOVÁ ZAŘÍZENÍ`

Typ: **view**; vlastník: `tra`; definice SQL: SHA-256 `0f0e7575f23a0f72`; zdrojové relace: `evidence.PLYNOVÁ ZAŘÍZENÍ`, `revize.v_aktualni_revize`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `fid` | `bigint` | False | — | — | — |
| `geom` | `postgis.geometry(Polygon,3857)` | False | — | — | — |
| `výrobce` | `character varying(15)` | False | — | — | — |
| `druh` | `character varying(15)` | False | — | — | — |
| `typ` | `character varying(30)` | False | — | — | — |
| `výrobní_číslo` | `character varying` | False | — | — | — |
| `výkon` | `numeric` | False | — | — | — |
| `místnost` | `character varying(10)` | False | — | — | — |
| `patro` | `character varying(10)` | False | — | — | — |
| `budova` | `character varying(10)` | False | — | — | — |
| `spalinova_cesta_id` | `character varying(10)` | False | — | — | — |
| `foto` | `character varying` | False | — | — | — |
| `mistnost_id` | `text` | False | — | — | — |
| `node_id` | `bigint` | False | — | — | — |
| `bez_plynu` | `boolean` | False | — | — | — |
| `zdroj_tepla_id` | `text` | False | — | — | — |
| `revize_id` | `integer` | False | — | — | — |
| `revize_datum` | `date` | False | — | — | — |
| `revize_delka_platnosti` | `numeric(4,2)` | False | — | — | — |
| `revize_datum_platnosti` | `date` | False | — | — | — |
| `revize_typ_zarizeni` | `character varying(100)` | False | — | — | — |
| `revize_nazev` | `character varying(255)` | False | — | — | — |
| `revize_dodavatel` | `character varying(200)` | False | — | — | — |
| `revize_servisni_smlouva` | `character varying(500)` | False | — | — | — |
| `revize_soubor` | `character varying(500)` | False | — | — | — |
| `revize_poznamka` | `text` | False | — | — | — |

### `evidence.v_POŽÁRNÍ ROLETY`

Typ: **view**; vlastník: `tra`; definice SQL: SHA-256 `1f3f997a887b91a1`; zdrojové relace: `evidence.POŽÁRNÍ ROLETY`, `revize.v_aktualni_revize`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `fid` | `bigint` | False | — | — | — |
| `geom` | `postgis.geometry(Polygon,3857)` | False | — | — | — |
| `výrobní_číslo` | `character varying` | False | — | — | — |
| `místnost` | `character varying` | False | — | — | — |
| `patro` | `character varying` | False | — | — | — |
| `budova` | `character varying` | False | — | — | — |
| `servisní_číslo` | `bigint` | False | — | — | — |
| `typ` | `character varying(20)` | False | — | — | — |
| `foto` | `character varying` | False | — | — | — |
| `výrobce` | `character varying(20)` | False | — | — | — |
| `mistnost_id` | `text` | False | — | — | — |
| `požární odolnost` | `character varying(50)` | False | — | — | — |
| `revize_id` | `integer` | False | — | — | — |
| `revize_datum` | `date` | False | — | — | — |
| `revize_delka_platnosti` | `numeric(4,2)` | False | — | — | — |
| `revize_datum_platnosti` | `date` | False | — | — | — |
| `revize_typ_zarizeni` | `character varying(100)` | False | — | — | — |
| `revize_nazev` | `character varying(255)` | False | — | — | — |
| `revize_dodavatel` | `character varying(200)` | False | — | — | — |
| `revize_servisni_smlouva` | `character varying(500)` | False | — | — | — |
| `revize_soubor` | `character varying(500)` | False | — | — | — |
| `revize_poznamka` | `text` | False | — | — | — |

### `evidence.v_RYCHLOBĚŽNÉ ROLETY`

Typ: **view**; vlastník: `tra`; definice SQL: SHA-256 `f9539b773adcb751`; zdrojové relace: `evidence.RYCHLOBĚŽNÉ ROLETY`, `revize.v_aktualni_revize`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `fid` | `bigint` | False | — | — | — |
| `geom` | `postgis.geometry(Polygon,3857)` | False | — | — | — |
| `výrobní_číslo` | `character varying` | False | — | — | — |
| `místnost` | `character varying` | False | — | — | — |
| `patro` | `character varying` | False | — | — | — |
| `budova` | `character varying` | False | — | — | — |
| `servisní_číslo` | `bigint` | False | — | — | — |
| `typ` | `character varying(20)` | False | — | — | — |
| `foto` | `character varying` | False | — | — | — |
| `výrobce` | `character varying(20)` | False | — | — | — |
| `mistnost_id` | `text` | False | — | — | — |
| `revize_id` | `integer` | False | — | — | — |
| `revize_datum` | `date` | False | — | — | — |
| `revize_delka_platnosti` | `numeric(4,2)` | False | — | — | — |
| `revize_datum_platnosti` | `date` | False | — | — | — |
| `revize_typ_zarizeni` | `character varying(100)` | False | — | — | — |
| `revize_nazev` | `character varying(255)` | False | — | — | — |
| `revize_dodavatel` | `character varying(200)` | False | — | — | — |
| `revize_servisni_smlouva` | `character varying(500)` | False | — | — | — |
| `revize_soubor` | `character varying(500)` | False | — | — | — |
| `revize_poznamka` | `text` | False | — | — | — |

### `evidence.v_SEKČNÍ VRATA`

Typ: **view**; vlastník: `tra`; definice SQL: SHA-256 `f8f45312ad4b0dce`; zdrojové relace: `evidence.SEKČNÍ VRATA`, `revize.v_aktualni_revize`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `fid` | `bigint` | False | — | — | — |
| `geom` | `postgis.geometry(Polygon,3857)` | False | — | — | — |
| `výrobní_číslo` | `character varying` | False | — | — | — |
| `místnost` | `character varying` | False | — | — | — |
| `patro` | `character varying` | False | — | — | — |
| `budova` | `character varying` | False | — | — | — |
| `servisní_číslo` | `bigint` | False | — | — | — |
| `foto` | `character varying` | False | — | — | — |
| `výrobce` | `character varying(100)` | False | — | — | — |
| `mistnost_id` | `text` | False | — | — | — |
| `revize_id` | `integer` | False | — | — | — |
| `revize_datum` | `date` | False | — | — | — |
| `revize_delka_platnosti` | `numeric(4,2)` | False | — | — | — |
| `revize_datum_platnosti` | `date` | False | — | — | — |
| `revize_typ_zarizeni` | `character varying(100)` | False | — | — | — |
| `revize_nazev` | `character varying(255)` | False | — | — | — |
| `revize_dodavatel` | `character varying(200)` | False | — | — | — |
| `revize_servisni_smlouva` | `character varying(500)` | False | — | — | — |
| `revize_soubor` | `character varying(500)` | False | — | — | — |
| `revize_poznamka` | `text` | False | — | — | — |

### `evidence.v_SPALINOVÉ CESTY`

Typ: **view**; vlastník: `tra`; definice SQL: SHA-256 `5313aa65d54b534f`; zdrojové relace: `evidence.SPALINOVÉ CESTY`, `revize.v_aktualni_revize`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `fid` | `bigint` | False | — | — | — |
| `geom` | `postgis.geometry(CurvePolygon,3857)` | False | — | — | — |
| `místnost` | `character varying(15)` | False | — | — | — |
| `budova` | `character varying(15)` | False | — | — | — |
| `patro` | `character varying(5)` | False | — | — | — |
| `spalinova_cesta_id` | `character varying(10)` | False | — | — | — |
| `mistnost_id` | `text` | False | — | — | — |
| `revize_id` | `integer` | False | — | — | — |
| `revize_datum` | `date` | False | — | — | — |
| `revize_delka_platnosti` | `numeric(4,2)` | False | — | — | — |
| `revize_datum_platnosti` | `date` | False | — | — | — |
| `revize_typ_zarizeni` | `character varying(100)` | False | — | — | — |
| `revize_nazev` | `character varying(255)` | False | — | — | — |
| `revize_dodavatel` | `character varying(200)` | False | — | — | — |
| `revize_servisni_smlouva` | `character varying(500)` | False | — | — | — |
| `revize_soubor` | `character varying(500)` | False | — | — | — |
| `revize_poznamka` | `text` | False | — | — | — |
| `foto` | `character varying` | False | — | — | — |

### `evidence.v_TLAKOVÉ NÁDOBY`

Typ: **view**; vlastník: `tra`; definice SQL: SHA-256 `6b964ed02b99da6f`; zdrojové relace: `evidence.TLAKOVÉ NÁDOBY`, `revize.v_aktualni_revize`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `fid` | `bigint` | False | — | — | — |
| `geom` | `postgis.geometry(Point,3857)` | False | — | — | — |
| `objem` | `bigint` | False | — | — | — |
| `foto` | `text` | False | — | — | — |
| `výrobní_číslo` | `character varying` | False | — | — | — |
| `výrobce` | `character varying(50)` | False | — | — | — |
| `budova` | `character varying(20)` | False | — | — | — |
| `patro` | `character varying(10)` | False | — | — | — |
| `místnost` | `character varying(20)` | False | — | — | — |
| `mistnost_id` | `text` | False | — | — | — |
| `revize_id` | `integer` | False | — | — | — |
| `revize_datum` | `date` | False | — | — | — |
| `revize_delka_platnosti` | `numeric(4,2)` | False | — | — | — |
| `revize_datum_platnosti` | `date` | False | — | — | — |
| `revize_typ_zarizeni` | `character varying(100)` | False | — | — | — |
| `revize_nazev` | `character varying(255)` | False | — | — | — |
| `revize_dodavatel` | `character varying(200)` | False | — | — | — |
| `revize_servisni_smlouva` | `character varying(500)` | False | — | — | — |
| `revize_soubor` | `character varying(500)` | False | — | — | — |
| `revize_poznamka` | `text` | False | — | — | — |

### `evidence.v_VODOMĚRY`

Typ: **view**; vlastník: `tra`; definice SQL: SHA-256 `cdfceb88ed012040`; zdrojové relace: `evidence.vodovodni_uzly`, `monitoring.posledni_mereni_vodomery`, `mssql.Zarizeni_vodomery`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `fid` | `bigint` | False | — | — | — |
| `geom` | `postgis.geometry(Point,3857)` | False | — | — | — |
| `node_id` | `bigint` | False | — | — | — |
| `typ` | `character varying(20)` | False | — | — | — |
| `budova` | `character varying` | False | — | — | — |
| `patro` | `character varying` | False | — | — | — |
| `místnost` | `character varying` | False | — | — | — |
| `mistnost_id` | `text` | False | — | — | — |
| `větev` | `character varying(30)` | False | — | — | — |
| `popis` | `character varying(30)` | False | — | — | — |
| `otevřeno` | `boolean` | False | — | — | — |
| `identifikace` | `character varying(250)` | False | — | — | — |
| `seriove_cislo` | `character varying(250)` | False | — | — | — |
| `MBUS` | `character varying(250)` | False | — | — | — |
| `pozice` | `character varying(250)` | False | — | — | — |
| `podruzny` | `character varying(250)` | False | — | — | — |
| `umisteni` | `character varying(250)` | False | — | — | — |
| `napaji` | `character varying(250)` | False | — | — | — |
| `koncovy_odberatel` | `character varying(250)` | False | — | — | — |
| `platnost_cejchu` | `timestamp without time zone` | False | — | — | — |
| `redukcni_ventil` | `character varying(250)` | False | — | — | — |
| `filtr` | `character varying(250)` | False | — | — | — |
| `poznamka_vodomery` | `character varying(250)` | False | — | — | — |
| `foto` | `character varying(550)` | False | — | — | — |
| `posledni_mereni_datum` | `timestamp without time zone` | False | — | — | — |
| `posledni_stav` | `double precision` | False | — | — | — |

### `evidence.v_VZT`

Typ: **view**; vlastník: `tra`; definice SQL: SHA-256 `80131087e645937d`; zdrojové relace: `evidence.VZT`, `revize.v_aktualni_revize`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `fid` | `bigint` | False | — | — | — |
| `geom` | `postgis.geometry(MultiPolygon,3857)` | False | — | — | — |
| `výrobce` | `character varying` | False | — | — | — |
| `typ` | `character varying` | False | — | — | — |
| `výrobní_číslo` | `character varying` | False | — | — | — |
| `rok_výroby` | `date` | False | — | — | — |
| `místnost` | `character varying` | False | — | — | — |
| `patro` | `character varying` | False | — | — | — |
| `budova` | `character varying` | False | — | — | — |
| `mistnost_id` | `text` | False | — | — | — |
| `topny_okruh` | `text` | False | — | — | — |
| `node_id_privod` | `bigint` | False | — | — | — |
| `node_id_zpatecka` | `bigint` | False | — | — | — |
| `bez_tepla` | `boolean` | False | — | — | — |
| `revize_id` | `integer` | False | — | — | — |
| `revize_datum` | `date` | False | — | — | — |
| `revize_delka_platnosti` | `numeric(4,2)` | False | — | — | — |
| `revize_datum_platnosti` | `date` | False | — | — | — |
| `revize_typ_zarizeni` | `character varying(100)` | False | — | — | — |
| `revize_nazev` | `character varying(255)` | False | — | — | — |
| `revize_dodavatel` | `character varying(200)` | False | — | — | — |
| `revize_servisni_smlouva` | `character varying(500)` | False | — | — | — |
| `revize_soubor` | `character varying(500)` | False | — | — | — |
| `revize_poznamka` | `text` | False | — | — | — |
| `foto` | `character varying` | False | — | — | — |
| `zpusob_ohrevu` | `text` | False | — | — | — |
| `bez_chladu` | `boolean` | False | — | — | — |
| `chladivovy_okruh_id` | `text` | False | — | — | — |
| `node_id_privod_chladivo` | `bigint` | False | — | — | — |
| `node_id_zpatecka_chladivo` | `bigint` | False | — | — | — |
| `node_id_privod_zvenku` | `bigint` | False | — | — | — |
| `node_id_vyfuk_ven` | `bigint` | False | — | — | — |
| `node_id_vystup_do_prostoru` | `bigint` | False | — | — | — |
| `node_id_zpatecka_z_prostoru` | `bigint` | False | — | — | — |

### `evidence.v_VÝTAHY`

Typ: **view**; vlastník: `tra`; definice SQL: SHA-256 `49937d8145a529d9`; zdrojové relace: `evidence.VÝTAHY`, `revize.v_aktualni_revize`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `fid` | `bigint` | False | — | — | — |
| `geom` | `postgis.geometry(MultiPolygon,3857)` | False | — | — | — |
| `výrobní_číslo` | `character varying` | False | — | — | — |
| `uvedení_do_provozu` | `date` | False | — | — | — |
| `počet_stanic` | `bigint` | False | — | — | — |
| `budova` | `character varying(10)` | False | — | — | — |
| `revize_id` | `integer` | False | — | — | — |
| `revize_datum` | `date` | False | — | — | — |
| `revize_delka_platnosti` | `numeric(4,2)` | False | — | — | — |
| `revize_datum_platnosti` | `date` | False | — | — | — |
| `revize_typ_zarizeni` | `character varying(100)` | False | — | — | — |
| `revize_nazev` | `character varying(255)` | False | — | — | — |
| `revize_dodavatel` | `character varying(200)` | False | — | — | — |
| `revize_servisni_smlouva` | `character varying(500)` | False | — | — | — |
| `revize_soubor` | `character varying(500)` | False | — | — | — |
| `revize_poznamka` | `text` | False | — | — | — |
| `foto` | `character varying` | False | — | — | — |

### `evidence.v_ZDVIHACÍ PLOŠINY`

Typ: **view**; vlastník: `tra`; definice SQL: SHA-256 `d2a3d766e18ffcc3`; zdrojové relace: `evidence.ZDVIHACÍ PLOŠINY`, `revize.v_aktualni_revize`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `fid` | `bigint` | False | — | — | — |
| `geom` | `postgis.geometry(Polygon,3857)` | False | — | — | — |
| `výrobní_číslo` | `character varying` | False | — | — | — |
| `typ` | `character varying(100)` | False | — | — | — |
| `nosnost` | `integer` | False | — | — | — |
| `výrobce` | `character varying(100)` | False | — | — | — |
| `rok_výroby` | `character varying(10)` | False | — | — | — |
| `výška_zdvihu` | `real` | False | — | — | — |
| `budova` | `character varying(20)` | False | — | — | — |
| `revize_id` | `integer` | False | — | — | — |
| `revize_datum` | `date` | False | — | — | — |
| `revize_delka_platnosti` | `numeric(4,2)` | False | — | — | — |
| `revize_datum_platnosti` | `date` | False | — | — | — |
| `revize_typ_zarizeni` | `character varying(100)` | False | — | — | — |
| `revize_nazev` | `character varying(255)` | False | — | — | — |
| `revize_dodavatel` | `character varying(200)` | False | — | — | — |
| `revize_servisni_smlouva` | `character varying(500)` | False | — | — | — |
| `revize_soubor` | `character varying(500)` | False | — | — | — |
| `revize_poznamka` | `text` | False | — | — | — |
| `foto` | `character varying` | False | — | — | — |
| `místnost` | `character varying` | False | — | — | — |
| `patro` | `character varying` | False | — | — | — |

### `evidence.v_ZÁVORY`

Typ: **view**; vlastník: `tra`; definice SQL: SHA-256 `e2ba66585df500f6`; zdrojové relace: `evidence.ZÁVORY`, `revize.v_aktualni_revize`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `fid` | `bigint` | False | — | — | — |
| `geom` | `postgis.geometry(MultiLineString,3857)` | False | — | — | — |
| `číslo` | `integer` | False | — | — | — |
| `popis` | `character varying` | False | — | — | — |
| `budova` | `text` | False | — | — | — |
| `revize_id` | `integer` | False | — | — | — |
| `revize_datum` | `date` | False | — | — | — |
| `revize_delka_platnosti` | `numeric(4,2)` | False | — | — | — |
| `revize_datum_platnosti` | `date` | False | — | — | — |
| `revize_typ_zarizeni` | `character varying(100)` | False | — | — | — |
| `revize_nazev` | `character varying(255)` | False | — | — | — |
| `revize_dodavatel` | `character varying(200)` | False | — | — | — |
| `revize_servisni_smlouva` | `character varying(500)` | False | — | — | — |
| `revize_soubor` | `character varying(500)` | False | — | — | — |
| `revize_poznamka` | `text` | False | — | — | — |
| `foto` | `character varying` | False | — | — | — |
| `tel_číslo` | `bigint` | False | — | — | — |

### `evidence.v_bojlery_s_privodem_vody`

Typ: **view**; vlastník: `tra`; definice SQL: SHA-256 `a5fe1872aea1102d`; zdrojové relace: `evidence.BOJLERY`, `evidence.vodovodni_potrubi`, `evidence.vodovodni_uzly`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `fid` | `bigint` | False | — | — | — |
| `node_id_studena` | `bigint` | False | — | — | — |
| `node_id_tepla` | `bigint` | False | — | — | — |
| `node_id_cirkulace` | `bigint` | False | — | — | — |
| `zpusob_ohrevu` | `text` | False | — | — | — |
| `bez_tepla` | `boolean` | False | — | — | — |

### `evidence.v_hrany_vodovodni_site`

Typ: **view**; vlastník: `tra`; definice SQL: SHA-256 `1b29fd15826a4a9b`; zdrojové relace: `evidence.v_bojlery_s_privodem_vody`, `evidence.vodovodni_potrubi`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `start_node_id` | `bigint` | False | — | — | — |
| `end_node_id` | `bigint` | False | — | — | — |
| `edge_id` | `bigint` | False | — | — | — |

### `evidence.v_kontrola_topeni_potrubi`

Typ: **view**; vlastník: `tra`; definice SQL: SHA-256 `cb48e42af82c05ef`; zdrojové relace: `evidence.topeni_potrubi`, `evidence.topeni_uzly`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `fid` | `bigint` | False | — | — | — |
| `start_node_id` | `bigint` | False | — | — | — |
| `start_typ` | `text` | False | — | — | — |
| `start_topny_okruh` | `text` | False | — | — | — |
| `start_zdroj_tepla_id` | `text` | False | — | — | — |
| `end_node_id` | `bigint` | False | — | — | — |
| `end_typ` | `text` | False | — | — | — |
| `end_topny_okruh` | `text` | False | — | — | — |
| `end_zdroj_tepla_id` | `text` | False | — | — | — |
| `cast_systemu` | `text` | False | — | — | — |
| `topny_okruh` | `character varying(100)` | False | — | — | — |
| `zdroj_tepla_id` | `text` | False | — | — | — |
| `vetev_systemu` | `text` | False | — | — | — |
| `otevřeno` | `boolean` | False | — | — | — |
| `smer` | `bigint` | False | — | — | — |
| `bez_tepla` | `boolean` | False | — | — | — |
| `kontrola` | `text` | False | — | — | — |

### `evidence.v_pripojeni_vzt_a_bojleru`

Typ: **view**; vlastník: `tra`; definice SQL: SHA-256 `5abc3e387a571578`; zdrojové relace: `evidence.BOJLERY`, `evidence.VZT`, `evidence.topeni_uzly`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `topny_okruh` | `text` | False | — | — | — |
| `node_id_privod` | `bigint` | False | — | — | — |
| `node_id_zpatecka` | `bigint` | False | — | — | — |

### `evidence.BOJLERY_fid_seq`

Typ: **sequence**; vlastník: `tra`.

| Datový typ | Start | Krok | Min | Max | Cache | Cyklus | Vlastněný sloupec |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `bigint` | 1 | 1 | 1 | 9223372036854775807 | 1 | False | `evidence.BOJLERY.fid` |

### `evidence.budovy_fid_seq`

Typ: **sequence**; vlastník: `tra`.

| Datový typ | Start | Krok | Min | Max | Cache | Cyklus | Vlastněný sloupec |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `bigint` | 1 | 1 | 1 | 9223372036854775807 | 1 | False | — |

### `evidence.chladivove_potrubi_edge_id_seq`

Typ: **sequence**; vlastník: `tra`.

| Datový typ | Start | Krok | Min | Max | Cache | Cyklus | Vlastněný sloupec |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `bigint` | 1 | 1 | 1 | 9223372036854775807 | 1 | False | `evidence.chladivove_potrubi.edge_id` |

### `evidence.chladivove_potrubi_fid_seq`

Typ: **sequence**; vlastník: `tra`.

| Datový typ | Start | Krok | Min | Max | Cache | Cyklus | Vlastněný sloupec |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `bigint` | 1 | 1 | 1 | 9223372036854775807 | 1 | False | `evidence.chladivove_potrubi.fid` |

### `evidence.chladivove_uzly_fid_seq`

Typ: **sequence**; vlastník: `tra`.

| Datový typ | Start | Krok | Min | Max | Cache | Cyklus | Vlastněný sloupec |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `bigint` | 1 | 1 | 1 | 9223372036854775807 | 1 | False | `evidence.chladivove_uzly.fid` |

### `evidence.chladivove_uzly_node_id_seq`

Typ: **sequence**; vlastník: `tra`.

| Datový typ | Start | Krok | Min | Max | Cache | Cyklus | Vlastněný sloupec |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `bigint` | 1 | 1 | 1 | 9223372036854775807 | 1 | False | `evidence.chladivove_uzly.node_id` |

### `evidence.dvere_fid_seq`

Typ: **sequence**; vlastník: `tra`.

| Datový typ | Start | Krok | Min | Max | Cache | Cyklus | Vlastněný sloupec |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `bigint` | 1 | 1 | 1 | 9223372036854775807 | 1 | False | — |

### `evidence.elektricke_kotle_fid_seq`

Typ: **sequence**; vlastník: `tra`.

| Datový typ | Start | Krok | Min | Max | Cache | Cyklus | Vlastněný sloupec |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `bigint` | 1 | 1 | 1 | 9223372036854775807 | 1 | False | — |

### `evidence.hasici_pristroje_fid_seq`

Typ: **sequence**; vlastník: `tra`.

| Datový typ | Start | Krok | Min | Max | Cache | Cyklus | Vlastněný sloupec |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `bigint` | 1 | 1 | 1 | 9223372036854775807 | 1 | False | — |

### `evidence.hranice_pbr_fid_seq`

Typ: **sequence**; vlastník: `tra`.

| Datový typ | Start | Krok | Min | Max | Cache | Cyklus | Vlastněný sloupec |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `bigint` | 1 | 1 | 1 | 9223372036854775807 | 1 | False | — |

### `evidence.hromosvody_fid_seq`

Typ: **sequence**; vlastník: `tra`.

| Datový typ | Start | Krok | Min | Max | Cache | Cyklus | Vlastněný sloupec |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `bigint` | 2 | 1 | 1 | 9223372036854775807 | 1 | False | — |

### `evidence.hydranty_fid_seq`

Typ: **sequence**; vlastník: `tra`.

| Datový typ | Start | Krok | Min | Max | Cache | Cyklus | Vlastněný sloupec |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `bigint` | 1 | 1 | 1 | 9223372036854775807 | 1 | False | — |

### `evidence.kalorimetry_fid_seq`

Typ: **sequence**; vlastník: `tra`.

| Datový typ | Start | Krok | Min | Max | Cache | Cyklus | Vlastněný sloupec |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `bigint` | 1 | 1 | 1 | 9223372036854775807 | 1 | False | — |

### `evidence.kamery_fid_seq`

Typ: **sequence**; vlastník: `tra`.

| Datový typ | Start | Krok | Min | Max | Cache | Cyklus | Vlastněný sloupec |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `bigint` | 1 | 1 | 1 | 9223372036854775807 | 1 | False | — |

### `evidence.klimatizace_fid_seq`

Typ: **sequence**; vlastník: `tra`.

| Datový typ | Start | Krok | Min | Max | Cache | Cyklus | Vlastněný sloupec |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `bigint` | 1 | 1 | 1 | 9223372036854775807 | 1 | False | — |

### `evidence.mar_cpu_a_prevodniky_fid_seq`

Typ: **sequence**; vlastník: `tra`.

| Datový typ | Start | Krok | Min | Max | Cache | Cyklus | Vlastněný sloupec |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `bigint` | 1 | 1 | 1 | 9223372036854775807 | 1 | False | — |

### `evidence.mar_skrine_fid_seq`

Typ: **sequence**; vlastník: `tra`.

| Datový typ | Start | Krok | Min | Max | Cache | Cyklus | Vlastněný sloupec |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `bigint` | 1 | 1 | 1 | 9223372036854775807 | 1 | False | — |

### `evidence.mistnosti_fid_seq`

Typ: **sequence**; vlastník: `tra`.

| Datový typ | Start | Krok | Min | Max | Cache | Cyklus | Vlastněný sloupec |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `bigint` | 1 | 1 | 1 | 9223372036854775807 | 1 | False | — |

### `evidence.opticke_vany_fid_seq`

Typ: **sequence**; vlastník: `tra`.

| Datový typ | Start | Krok | Min | Max | Cache | Cyklus | Vlastněný sloupec |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `bigint` | 1 | 1 | 1 | 9223372036854775807 | 1 | False | — |

### `evidence.patra_fid_seq`

Typ: **sequence**; vlastník: `tra`.

| Datový typ | Start | Krok | Min | Max | Cache | Cyklus | Vlastněný sloupec |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `bigint` | 1 | 1 | 1 | 9223372036854775807 | 1 | False | — |

### `evidence.plynomery_fid_seq`

Typ: **sequence**; vlastník: `tra`.

| Datový typ | Start | Krok | Min | Max | Cache | Cyklus | Vlastněný sloupec |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `bigint` | 1 | 1 | 1 | 9223372036854775807 | 1 | False | — |

### `evidence.plynova_zarizeni_fid_seq`

Typ: **sequence**; vlastník: `tra`.

| Datový typ | Start | Krok | Min | Max | Cache | Cyklus | Vlastněný sloupec |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `bigint` | 1 | 1 | 1 | 9223372036854775807 | 1 | False | — |

### `evidence.plynovodni_potrubi_edge_id_seq`

Typ: **sequence**; vlastník: `tra`.

| Datový typ | Start | Krok | Min | Max | Cache | Cyklus | Vlastněný sloupec |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `bigint` | 1 | 1 | 1 | 9223372036854775807 | 1 | False | — |

### `evidence.plynovodni_potrubi_fid_seq`

Typ: **sequence**; vlastník: `tra`.

| Datový typ | Start | Krok | Min | Max | Cache | Cyklus | Vlastněný sloupec |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `bigint` | 1 | 1 | 1 | 9223372036854775807 | 1 | False | `evidence.plynovodni_potrubi.fid` |

### `evidence.plynovodni_uzly_fid_seq`

Typ: **sequence**; vlastník: `tra`.

| Datový typ | Start | Krok | Min | Max | Cache | Cyklus | Vlastněný sloupec |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `bigint` | 1 | 1 | 1 | 9223372036854775807 | 1 | False | `evidence.plynovodni_uzly.fid` |

### `evidence.plynovodni_uzly_node_id_seq`

Typ: **sequence**; vlastník: `tra`.

| Datový typ | Start | Krok | Min | Max | Cache | Cyklus | Vlastněný sloupec |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `bigint` | 1 | 1 | 1 | 9223372036854775807 | 1 | False | — |

### `evidence.posuvne_dvere_fid_seq`

Typ: **sequence**; vlastník: `tra`.

| Datový typ | Start | Krok | Min | Max | Cache | Cyklus | Vlastněný sloupec |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `bigint` | 1 | 1 | 1 | 9223372036854775807 | 1 | False | `evidence.POSUVNÉ DVEŘE.fid` |

### `evidence.pozarni_rolety_fid_seq`

Typ: **sequence**; vlastník: `tra`.

| Datový typ | Start | Krok | Min | Max | Cache | Cyklus | Vlastněný sloupec |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `bigint` | 2 | 1 | 1 | 9223372036854775807 | 1 | False | — |

### `evidence.racky_fid_seq`

Typ: **sequence**; vlastník: `tra`.

| Datový typ | Start | Krok | Min | Max | Cache | Cyklus | Vlastněný sloupec |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `bigint` | 1 | 1 | 1 | 9223372036854775807 | 1 | False | — |

### `evidence.radiatory_fid_seq`

Typ: **sequence**; vlastník: `tra`.

| Datový typ | Start | Krok | Min | Max | Cache | Cyklus | Vlastněný sloupec |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `bigint` | 1 | 1 | 1 | 9223372036854775807 | 1 | False | — |

### `evidence.rozvodove_skrine_fid_seq`

Typ: **sequence**; vlastník: `tra`.

| Datový typ | Start | Krok | Min | Max | Cache | Cyklus | Vlastněný sloupec |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `bigint` | 1 | 1 | 1 | 9223372036854775807 | 1 | False | — |

### `evidence.rychlobezne_rolety_fid_seq`

Typ: **sequence**; vlastník: `tra`.

| Datový typ | Start | Krok | Min | Max | Cache | Cyklus | Vlastněný sloupec |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `bigint` | 1 | 1 | 1 | 9223372036854775807 | 1 | False | — |

### `evidence.sekcni_vrata_fid_seq`

Typ: **sequence**; vlastník: `tra`.

| Datový typ | Start | Krok | Min | Max | Cache | Cyklus | Vlastněný sloupec |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `bigint` | 1 | 1 | 1 | 9223372036854775807 | 1 | False | — |

### `evidence.spalinove_cesty_fid_seq`

Typ: **sequence**; vlastník: `tra`.

| Datový typ | Start | Krok | Min | Max | Cache | Cyklus | Vlastněný sloupec |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `bigint` | 1 | 1 | 1 | 9223372036854775807 | 1 | False | — |

### `evidence.switche_fid_seq`

Typ: **sequence**; vlastník: `tra`.

| Datový typ | Start | Krok | Min | Max | Cache | Cyklus | Vlastněný sloupec |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `bigint` | 1 | 1 | 1 | 9223372036854775807 | 1 | False | — |

### `evidence.tlakove_nadoby_fid_seq`

Typ: **sequence**; vlastník: `tra`.

| Datový typ | Start | Krok | Min | Max | Cache | Cyklus | Vlastněný sloupec |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `bigint` | 1 | 1 | 1 | 9223372036854775807 | 1 | False | — |

### `evidence.topeni_fid_seq`

Typ: **sequence**; vlastník: `tra`.

| Datový typ | Start | Krok | Min | Max | Cache | Cyklus | Vlastněný sloupec |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `bigint` | 1 | 1 | 1 | 9223372036854775807 | 1 | False | — |

### `evidence.topeni_potrubi_edge_id_seq`

Typ: **sequence**; vlastník: `tra`.

| Datový typ | Start | Krok | Min | Max | Cache | Cyklus | Vlastněný sloupec |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `bigint` | 1 | 1 | 1 | 9223372036854775807 | 1 | False | — |

### `evidence.topeni_potrubi_fid_seq`

Typ: **sequence**; vlastník: `tra`.

| Datový typ | Start | Krok | Min | Max | Cache | Cyklus | Vlastněný sloupec |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `bigint` | 1 | 1 | 1 | 9223372036854775807 | 1 | False | — |

### `evidence.topeni_uzly_fid_seq`

Typ: **sequence**; vlastník: `tra`.

| Datový typ | Start | Krok | Min | Max | Cache | Cyklus | Vlastněný sloupec |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `bigint` | 1 | 1 | 1 | 9223372036854775807 | 1 | False | `evidence.topeni_uzly.fid` |

### `evidence.topeni_uzly_node_id_seq`

Typ: **sequence**; vlastník: `tra`.

| Datový typ | Start | Krok | Min | Max | Cache | Cyklus | Vlastněný sloupec |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `bigint` | 1 | 1 | 1 | 9223372036854775807 | 1 | False | — |

### `evidence.topny_okruh_zdroje_fid_seq`

Typ: **sequence**; vlastník: `tra`.

| Datový typ | Start | Krok | Min | Max | Cache | Cyklus | Vlastněný sloupec |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `bigint` | 1 | 1 | 1 | 9223372036854775807 | 1 | False | — |

### `evidence.vodomery_fid_seq`

Typ: **sequence**; vlastník: `tra`.

| Datový typ | Start | Krok | Min | Max | Cache | Cyklus | Vlastněný sloupec |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `bigint` | 1 | 1 | 1 | 9223372036854775807 | 1 | False | — |

### `evidence.vodovodni_potrubi_edge_id_seq`

Typ: **sequence**; vlastník: `tra`.

| Datový typ | Start | Krok | Min | Max | Cache | Cyklus | Vlastněný sloupec |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `bigint` | 1 | 1 | 1 | 9223372036854775807 | 1 | False | — |

### `evidence.vodovodni_potrubi_fid_seq`

Typ: **sequence**; vlastník: `tra`.

| Datový typ | Start | Krok | Min | Max | Cache | Cyklus | Vlastněný sloupec |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `bigint` | 1 | 1 | 1 | 9223372036854775807 | 1 | False | — |

### `evidence.vodovodni_uzly_fid_seq`

Typ: **sequence**; vlastník: `tra`.

| Datový typ | Start | Krok | Min | Max | Cache | Cyklus | Vlastněný sloupec |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `bigint` | 1 | 1 | 1 | 9223372036854775807 | 1 | False | — |

### `evidence.vodovodni_uzly_node_id_seq`

Typ: **sequence**; vlastník: `tra`.

| Datový typ | Start | Krok | Min | Max | Cache | Cyklus | Vlastněný sloupec |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `bigint` | 1 | 1 | 1 | 9223372036854775807 | 1 | False | — |

### `evidence.vytahy_fid_seq`

Typ: **sequence**; vlastník: `tra`.

| Datový typ | Start | Krok | Min | Max | Cache | Cyklus | Vlastněný sloupec |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `bigint` | 1 | 1 | 1 | 9223372036854775807 | 1 | False | — |

### `evidence.vzt_fid_seq`

Typ: **sequence**; vlastník: `tra`.

| Datový typ | Start | Krok | Min | Max | Cache | Cyklus | Vlastněný sloupec |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `bigint` | 1 | 1 | 1 | 9223372036854775807 | 1 | False | — |

### `evidence.vzt_rozvody_fid_seq`

Typ: **sequence**; vlastník: `tra`.

| Datový typ | Start | Krok | Min | Max | Cache | Cyklus | Vlastněný sloupec |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `bigint` | 1 | 1 | 1 | 9223372036854775807 | 1 | False | — |

### `evidence.vzt_rozvody_uzly_fid_seq`

Typ: **sequence**; vlastník: `tra`.

| Datový typ | Start | Krok | Min | Max | Cache | Cyklus | Vlastněný sloupec |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `bigint` | 1 | 1 | 1 | 9223372036854775807 | 1 | False | `evidence.vzt_rozvody_uzly.fid` |

### `evidence.vzt_rozvody_uzly_node_id_seq`

Typ: **sequence**; vlastník: `tra`.

| Datový typ | Start | Krok | Min | Max | Cache | Cyklus | Vlastněný sloupec |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `bigint` | 1 | 1 | 1 | 9223372036854775807 | 1 | False | `evidence.vzt_rozvody_uzly.node_id` |

### `evidence.zavory_fid_seq`

Typ: **sequence**; vlastník: `tra`.

| Datový typ | Start | Krok | Min | Max | Cache | Cyklus | Vlastněný sloupec |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `bigint` | 1 | 1 | 1 | 9223372036854775807 | 1 | False | — |

### `evidence.zdroj_tepla_id_seq`

Typ: **sequence**; vlastník: `tra`.

| Datový typ | Start | Krok | Min | Max | Cache | Cyklus | Vlastněný sloupec |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `bigint` | 1 | 1 | 1 | 9223372036854775807 | 1 | False | — |

### `evidence.zdvihaci_plosiny_fid_seq`

Typ: **sequence**; vlastník: `tra`.

| Datový typ | Start | Krok | Min | Max | Cache | Cyklus | Vlastněný sloupec |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `bigint` | 1 | 1 | 1 | 9223372036854775807 | 1 | False | — |

### Typy, enumy a domény

| Název | Druh | Základní typ | Enum hodnoty | Rozšíření |
| --- | --- | --- | --- | --- |
| — | — | — | — | — |

### Funkce, procedury a agregáty

| Signatura | Druh | Vrací | Jazyk | Volatilita | SECURITY DEFINER | Vlastník | Rozšíření | Zdroj SHA-256 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `check_vodomer_node_typ()` | function | `trigger` | `plpgsql` | volatile | False | `tra` | — | `c3c17d047d7bbc4c` |
| `check_zdroje_tepla_zarizeni()` | function | `trigger` | `plpgsql` | volatile | False | `tra` | — | `390ca1eb12d39896` |
| `chladivo_konce(p evidence.chladivove_potrubi)` | function | `TABLE(a bigint, b bigint)` | `sql` | stable | False | `tra` | — | `d444505867371d20` |
| `chladivo_vysledky(okruh text)` | function | `TABLE(druh text, id bigint, bez boolean, vetev text, smer bigint)` | `sql` | stable | False | `tra` | — | `64fc165d1c06e2ea` |
| `kod_mistnosti(b text, r text)` | function | `text` | `sql` | immutable | False | `tra` | — | `01ba4719c80b6fe9` |
| `prepocet_chladiva(okruh text)` | function | `void` | `plpgsql` | volatile | False | `tra` | — | `3a2786a7e950906c` |
| `propagate_racky_location_to_mar_cpu_prevodniky()` | function | `trigger` | `plpgsql` | volatile | False | `tra` | — | `310e3611bc6c00a3` |
| `propagate_racky_location_to_opticke_vany()` | function | `trigger` | `plpgsql` | volatile | False | `tra` | — | `f8015755fae918d8` |
| `propagate_racky_location_to_switche()` | function | `trigger` | `plpgsql` | volatile | False | `tra` | — | `d8e9c0955f1699bc` |
| `recompute_hydranty()` | function | `void` | `plpgsql` | volatile | False | `tra` | — | `b574e1a86f7e4e6f` |
| `recompute_network()` | function | `void` | `plpgsql` | volatile | False | `tra` | — | `f4ca98ae64468ded` |
| `recompute_network_plyn()` | function | `void` | `plpgsql` | volatile | False | `tra` | — | `1190fa3418346edd` |
| `recompute_plynova_zarizeni_bez_plynu()` | function | `void` | `plpgsql` | volatile | False | `tra` | — | `dd1a6a9ff1d3640f` |
| `recompute_topeni_network()` | function | `void` | `plpgsql` | volatile | False | `tra` | — | `bddfcfb50157a442` |
| `refresh_hydranty_bez_vody()` | function | `void` | `plpgsql` | volatile | False | `tra` | — | `8bc259871b7406fe` |
| `refresh_stav_tuv()` | function | `void` | `plpgsql` | volatile | False | `tra` | — | `96db964f526ebdf5` |
| `set_nodes_plynovodni_potrubi()` | function | `trigger` | `plpgsql` | volatile | False | `tra` | — | `124dc17e5e43ee2e` |
| `set_nodes_vodovodni_potrubi()` | function | `trigger` | `plpgsql` | volatile | False | `tra` | — | `0df8dc39cfb1299a` |
| `sync_mar_cpu_prevodniky_location_from_rack()` | function | `trigger` | `plpgsql` | volatile | False | `tra` | — | `6fc147bcc0869796` |
| `sync_opticke_vany_location_from_rack()` | function | `trigger` | `plpgsql` | volatile | False | `tra` | — | `53bd5345e3af79cc` |
| `sync_switche_location_from_rack()` | function | `trigger` | `plpgsql` | volatile | False | `tra` | — | `53bd5345e3af79cc` |
| `sync_vodomer_geom_from_node()` | function | `trigger` | `plpgsql` | volatile | False | `tra` | — | `34278f36bcf841f1` |
| `trg_check_hydrant_node()` | function | `trigger` | `plpgsql` | volatile | False | `tra` | — | `08552d7bef679745` |
| `trg_chladivo_odvozene()` | function | `trigger` | `plpgsql` | volatile | False | `tra` | — | `261da7e583e0c539` |
| `trg_chladivo_prepocet()` | function | `trigger` | `plpgsql` | volatile | False | `tra` | — | `65daf76e4619a11b` |
| `trg_dopln_mistnost_id()` | function | `trigger` | `plpgsql` | volatile | False | `tra` | — | `ac89cbd197eaf43f` |
| `trg_fill_bojler()` | function | `trigger` | `plpgsql` | volatile | False | `tra` | — | `e094efe46fa003ae` |
| `trg_fill_radiatory()` | function | `trigger` | `plpgsql` | volatile | False | `tra` | — | `3123e883af5a0bcd` |
| `trg_fill_topeni_potrubi()` | function | `trigger` | `plpgsql` | volatile | False | `tra` | — | `65f235b9db71fce8` |
| `trg_fill_vzt()` | function | `trigger` | `plpgsql` | volatile | False | `tra` | — | `40c364548e2f6708` |
| `trg_prazdne_umisteni_na_null()` | function | `trigger` | `plpgsql` | volatile | False | `tra` | — | `0028765e53bc06b6` |
| `trg_prejmenuj_mistnost_plosiny()` | function | `trigger` | `plpgsql` | volatile | False | `tra` | — | `2aecc1bed5b6b6e5` |
| `trg_prirad_cekajici_umisteni()` | function | `trigger` | `plpgsql` | volatile | False | `tra` | — | `7267a9340fd6faf6` |
| `trg_recompute_network()` | function | `trigger` | `plpgsql` | volatile | False | `tra` | — | `d8e15c29ba3fabd6` |
| `trg_recompute_network_plyn()` | function | `trigger` | `plpgsql` | volatile | False | `tra` | — | `e72c64019237a46d` |
| `trg_recompute_plynova_zarizeni_from_uzly()` | function | `trigger` | `plpgsql` | volatile | False | `tra` | — | `e72c64019237a46d` |
| `trg_recompute_plynova_zarizeni_from_zarizeni()` | function | `trigger` | `plpgsql` | volatile | False | `tra` | — | `688bb38a686cf5ba` |
| `trg_recompute_topeni_from_bojlery()` | function | `trigger` | `plpgsql` | volatile | False | `tra` | — | `b842f3acfd6813fb` |
| `trg_recompute_topeni_network()` | function | `trigger` | `plpgsql` | volatile | False | `tra` | — | `fdbd7f36e0a01d43` |
| `trg_refresh_topeni_potrubi_from_uzly()` | function | `trigger` | `plpgsql` | volatile | False | `tra` | — | `c7729e7d77695bd4` |
| `trg_update_topeni_potrubi_otevreno_from_uzly()` | function | `trigger` | `plpgsql` | volatile | False | `tra` | — | `e32637c96d047529` |
| `trg_validate_hydrant_node_type()` | function | `trigger` | `plpgsql` | volatile | False | `tra` | — | `b66407435ced0bf7` |
| `trg_voda_bojlery()` | function | `trigger` | `plpgsql` | volatile | False | `tra` | — | `d26d36d34a6a4ce6` |
| `trg_vzt_over_pripojky_vzduchu()` | function | `trigger` | `plpgsql` | volatile | False | `tra` | — | `c23a92764a21b4c0` |
| `trg_vzt_over_zmenu_typu_uzlu()` | function | `trigger` | `plpgsql` | volatile | False | `tra` | — | `0c51c295cd7169eb` |
| `trg_zamkni_parovani_mistnosti()` | function | `trigger` | `plpgsql` | volatile | False | `tra` | — | `357d7203c44ae705` |

## Schéma `monitoring`

### `monitoring.Mereni_elektromery_vse`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `id` | `integer` | True | — | — | `4bab8bd8e90783b6` |
| `source_recid` | `bigint` | False | — | — | — |
| `identifikace` | `character varying(250)` | True | — | — | — |
| `seriove_cislo` | `bigint` | False | — | — | — |
| `date` | `timestamp without time zone` | True | — | — | — |
| `objem` | `double precision` | False | — | — | — |
| `delta` | `double precision` | False | — | — | — |
| `interval_minutes` | `integer` | True | — | — | — |
| `day_of_week` | `integer` | True | — | — | — |
| `slot` | `integer` | True | — | — | — |
| `nocni_odber` | `boolean` | True | — | — | — |
| `platne` | `boolean` | True | — | — | — |
| `gap_detected` | `boolean` | True | — | — | — |
| `synthetic` | `boolean` | True | — | — | — |
| `zdroj` | `character varying(20)` | True | — | — | — |
| `created_at` | `timestamp without time zone` | True | — | — | `28a4dae0461e17af` |
| `reset_detected` | `boolean` | True | — | — | — |
| `source_date` | `timestamp without time zone` | False | — | — | — |
| `time_utc` | `timestamp with time zone` | False | — | — | — |
| `time_basis` | `character varying(40)` | False | — | — | — |
| `source_timezone` | `character varying(64)` | False | — | — | — |
| `source_utc_offset_minutes` | `integer` | False | — | — | — |
| `time_fold` | `integer` | False | — | — | — |
| `timestamp_position` | `character varying(20)` | False | — | — | — |
| `vt` | `double precision` | False | — | — | — |
| `nt` | `double precision` | False | — | — | — |
| `total` | `double precision` | False | — | — | — |
| `delta_vt` | `double precision` | False | — | — | — |
| `delta_nt` | `double precision` | False | — | — | — |
| `delta_total` | `double precision` | False | — | — | — |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `Mereni_elektromery_vse_created_at_not_null` | NOT NULL | `created_at` | — | True | — | `2af743a020ee4a60` |
| `Mereni_elektromery_vse_date_not_null` | NOT NULL | `date` | — | True | — | `4bf4db2f2298b301` |
| `Mereni_elektromery_vse_day_of_week_not_null` | NOT NULL | `day_of_week` | — | True | — | `dffe59a4bb6f4324` |
| `Mereni_elektromery_vse_gap_detected_not_null` | NOT NULL | `gap_detected` | — | True | — | `4d6d8a7c9b289b70` |
| `Mereni_elektromery_vse_id_not_null` | NOT NULL | `id` | — | True | — | `6d7506d8233cbea9` |
| `Mereni_elektromery_vse_identifikace_not_null` | NOT NULL | `identifikace` | — | True | — | `9790c65f6a970a78` |
| `Mereni_elektromery_vse_interval_minutes_not_null` | NOT NULL | `interval_minutes` | — | True | — | `0b48c83589c51d38` |
| `Mereni_elektromery_vse_nocni_odber_not_null` | NOT NULL | `nocni_odber` | — | True | — | `a521c9502a82a897` |
| `Mereni_elektromery_vse_pkey` | PK | `id` | — | True | — | `8c8464f42472e42e` |
| `Mereni_elektromery_vse_platne_not_null` | NOT NULL | `platne` | — | True | — | `226013e289b3d4f2` |
| `Mereni_elektromery_vse_reset_detected_not_null` | NOT NULL | `reset_detected` | — | True | — | `2a5ed64e80bb0c53` |
| `Mereni_elektromery_vse_slot_not_null` | NOT NULL | `slot` | — | True | — | `916594a05090d05a` |
| `Mereni_elektromery_vse_synthetic_not_null` | NOT NULL | `synthetic` | — | True | — | `4f4df30dd697ae87` |
| `Mereni_elektromery_vse_zdroj_not_null` | NOT NULL | `zdroj` | — | True | — | `aa63d2cc4f1b3d11` |
| `uq_ele_vse_ident_date_zdroj` | UNIQUE | `identifikace, date, zdroj` | — | True | — | `fa82e5096cd35ef2` |
| `uq_ele_vse_source_recid_zdroj` | UNIQUE | `source_recid, zdroj` | — | True | — | `47adce95f9aa85e4` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `Mereni_elektromery_vse_pkey` | `btree` | `id` | True | True | True | — |
| `ix_ele_vse_date` | `btree` | `date` | False | False | True | — |
| `ix_ele_vse_ident_date` | `btree` | `identifikace, date` | False | False | True | — |
| `ix_ele_vse_ident_interval_slot` | `btree` | `identifikace, interval_minutes, day_of_week, slot` | False | False | True | — |
| `ix_ele_vse_ident_time_utc` | `btree` | `identifikace, time_utc` | False | False | True | — |
| `ix_ele_vse_time_utc` | `btree` | `time_utc` | False | False | True | — |
| `ix_monitoring_Mereni_elektromery_vse_source_recid` | `btree` | `source_recid` | False | False | True | — |
| `uq_ele_vse_ident_date_zdroj` | `btree` | `identifikace, date, zdroj` | True | False | True | — |
| `uq_ele_vse_source_recid_zdroj` | `btree` | `source_recid, zdroj` | True | False | True | — |

### `monitoring.Mereni_kalorimetry_vse`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `id` | `bigint` | True | — | — | `e1e564fdd8d91d43` |
| `source_recid` | `bigint` | False | — | — | — |
| `identifikace` | `character varying(250)` | True | — | — | — |
| `seriove_cislo` | `bigint` | False | — | — | — |
| `date` | `timestamp without time zone` | True | — | — | — |
| `source_date` | `timestamp without time zone` | False | — | — | — |
| `time_utc` | `timestamp with time zone` | False | — | — | — |
| `time_basis` | `character varying(40)` | False | — | — | — |
| `source_timezone` | `character varying(64)` | False | — | — | — |
| `source_utc_offset_minutes` | `integer` | False | — | — | — |
| `time_fold` | `integer` | False | — | — | — |
| `timestamp_position` | `character varying(20)` | False | — | — | — |
| `spotreba_energie` | `double precision` | True | — | — | — |
| `objem` | `double precision` | False | — | — | — |
| `delta` | `double precision` | False | — | — | — |
| `interval_minutes` | `integer` | True | — | — | — |
| `day_of_week` | `integer` | True | — | — | — |
| `slot` | `integer` | True | — | — | — |
| `nocni_odber` | `boolean` | True | — | — | `fcbcf165908dd18a` |
| `platne` | `boolean` | True | — | — | `b5bea41b6c623f7c` |
| `gap_detected` | `boolean` | True | — | — | `fcbcf165908dd18a` |
| `synthetic` | `boolean` | True | — | — | `fcbcf165908dd18a` |
| `zdroj` | `character varying(20)` | True | — | — | — |
| `created_at` | `timestamp without time zone` | True | — | — | `28a4dae0461e17af` |
| `reset_detected` | `boolean` | True | — | — | `fcbcf165908dd18a` |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `Mereni_kalorimetry_vse_created_at_not_null` | NOT NULL | `created_at` | — | True | — | `2af743a020ee4a60` |
| `Mereni_kalorimetry_vse_date_not_null` | NOT NULL | `date` | — | True | — | `4bf4db2f2298b301` |
| `Mereni_kalorimetry_vse_day_of_week_not_null` | NOT NULL | `day_of_week` | — | True | — | `dffe59a4bb6f4324` |
| `Mereni_kalorimetry_vse_gap_detected_not_null` | NOT NULL | `gap_detected` | — | True | — | `4d6d8a7c9b289b70` |
| `Mereni_kalorimetry_vse_id_not_null` | NOT NULL | `id` | — | True | — | `6d7506d8233cbea9` |
| `Mereni_kalorimetry_vse_identifikace_not_null` | NOT NULL | `identifikace` | — | True | — | `9790c65f6a970a78` |
| `Mereni_kalorimetry_vse_interval_minutes_not_null` | NOT NULL | `interval_minutes` | — | True | — | `0b48c83589c51d38` |
| `Mereni_kalorimetry_vse_nocni_odber_not_null` | NOT NULL | `nocni_odber` | — | True | — | `a521c9502a82a897` |
| `Mereni_kalorimetry_vse_pkey` | PK | `id` | — | True | — | `8c8464f42472e42e` |
| `Mereni_kalorimetry_vse_platne_not_null` | NOT NULL | `platne` | — | True | — | `226013e289b3d4f2` |
| `Mereni_kalorimetry_vse_reset_detected_not_null` | NOT NULL | `reset_detected` | — | True | — | `2a5ed64e80bb0c53` |
| `Mereni_kalorimetry_vse_slot_not_null` | NOT NULL | `slot` | — | True | — | `916594a05090d05a` |
| `Mereni_kalorimetry_vse_spotreba_energie_not_null` | NOT NULL | `spotreba_energie` | — | True | — | `4314c0d09b56b712` |
| `Mereni_kalorimetry_vse_synthetic_not_null` | NOT NULL | `synthetic` | — | True | — | `4f4df30dd697ae87` |
| `Mereni_kalorimetry_vse_zdroj_not_null` | NOT NULL | `zdroj` | — | True | — | `aa63d2cc4f1b3d11` |
| `uq_kalorimetry_ident_date_zdroj` | UNIQUE | `identifikace, date, zdroj` | — | True | — | `fa82e5096cd35ef2` |
| `uq_kalorimetry_source_recid_zdroj` | UNIQUE | `source_recid, zdroj` | — | True | — | `47adce95f9aa85e4` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `Mereni_kalorimetry_vse_pkey` | `btree` | `id` | True | True | True | — |
| `ix_kalorimetry_date_desc` | `btree` | `date` | False | False | True | — |
| `ix_kalorimetry_ident_date_desc` | `btree` | `identifikace, date` | False | False | True | — |
| `ix_kalorimetry_ident_interval_slot` | `btree` | `identifikace, interval_minutes, day_of_week, slot` | False | False | True | — |
| `ix_kalorimetry_vse_ident_time_utc` | `btree` | `identifikace, time_utc` | False | False | True | — |
| `ix_kalorimetry_vse_time_utc` | `btree` | `time_utc` | False | False | True | — |
| `ix_mereni_kalorimetry_vse_source_recid` | `btree` | `source_recid` | False | False | True | — |
| `uq_kalorimetry_ident_date_zdroj` | `btree` | `identifikace, date, zdroj` | True | False | True | — |
| `uq_kalorimetry_source_recid_zdroj` | `btree` | `source_recid, zdroj` | True | False | True | — |

Triggery včetně interních FK triggerů:

| Název | Čas | Událost | Úroveň | Režim | Interní | Funkce | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `RI_ConstraintTrigger_a_108149` | AFTER | DELETE | ROW | `O` | True | `pg_catalog.RI_FKey_cascade_del()` | `597ae882443e9245` |
| `RI_ConstraintTrigger_a_108150` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_noaction_upd()` | `f40eff997dab7227` |

### `monitoring.Mereni_manometry_vse`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `id` | `bigint` | True | — | — | `ec3ff8de7871794f` |
| `source_recid` | `bigint` | False | — | — | — |
| `identifikace` | `character varying(250)` | True | — | — | — |
| `seriove_cislo` | `character varying(250)` | False | — | — | — |
| `date` | `timestamp without time zone` | True | — | — | — |
| `source_date` | `timestamp without time zone` | False | — | — | — |
| `time_utc` | `timestamp with time zone` | False | — | — | — |
| `time_basis` | `character varying(40)` | False | — | — | — |
| `source_timezone` | `character varying(64)` | False | — | — | — |
| `source_utc_offset_minutes` | `integer` | False | — | — | — |
| `time_fold` | `integer` | False | — | — | — |
| `timestamp_position` | `character varying(20)` | False | — | — | — |
| `hodnota` | `double precision` | True | — | — | — |
| `platne` | `boolean` | True | — | — | `b5bea41b6c623f7c` |
| `zdroj` | `character varying(20)` | True | — | — | — |
| `created_at` | `timestamp without time zone` | True | — | — | `28a4dae0461e17af` |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `Mereni_manometry_vse_created_at_not_null` | NOT NULL | `created_at` | — | True | — | `2af743a020ee4a60` |
| `Mereni_manometry_vse_date_not_null` | NOT NULL | `date` | — | True | — | `4bf4db2f2298b301` |
| `Mereni_manometry_vse_hodnota_not_null` | NOT NULL | `hodnota` | — | True | — | `11f56006b5db07c3` |
| `Mereni_manometry_vse_id_not_null` | NOT NULL | `id` | — | True | — | `6d7506d8233cbea9` |
| `Mereni_manometry_vse_identifikace_not_null` | NOT NULL | `identifikace` | — | True | — | `9790c65f6a970a78` |
| `Mereni_manometry_vse_pkey` | PK | `id` | — | True | — | `8c8464f42472e42e` |
| `Mereni_manometry_vse_platne_not_null` | NOT NULL | `platne` | — | True | — | `226013e289b3d4f2` |
| `Mereni_manometry_vse_zdroj_not_null` | NOT NULL | `zdroj` | — | True | — | `aa63d2cc4f1b3d11` |
| `uq_manometry_ident_date_zdroj` | UNIQUE | `identifikace, date, zdroj` | — | True | — | `fa82e5096cd35ef2` |
| `uq_manometry_source_recid_zdroj` | UNIQUE | `source_recid, zdroj` | — | True | — | `47adce95f9aa85e4` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `Mereni_manometry_vse_pkey` | `btree` | `id` | True | True | True | — |
| `ix_manometry_date_desc` | `btree` | `date` | False | False | True | — |
| `ix_manometry_ident_date_desc` | `btree` | `identifikace, date` | False | False | True | — |
| `ix_manometry_vse_ident_time_utc` | `btree` | `identifikace, time_utc` | False | False | True | — |
| `ix_manometry_vse_time_utc` | `btree` | `time_utc` | False | False | True | — |
| `ix_mereni_manometry_vse_source_recid` | `btree` | `source_recid` | False | False | True | — |
| `uq_manometry_ident_date_zdroj` | `btree` | `identifikace, date, zdroj` | True | False | True | — |
| `uq_manometry_source_recid_zdroj` | `btree` | `source_recid, zdroj` | True | False | True | — |

### `monitoring.Mereni_plynomery_vse`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `id` | `integer` | True | — | — | `e909d89dbd5142b1` |
| `source_recid` | `bigint` | False | — | — | — |
| `identifikace` | `character varying(250)` | True | — | — | — |
| `seriove_cislo` | `bigint` | False | — | — | — |
| `date` | `timestamp without time zone` | True | — | — | — |
| `objem` | `double precision` | True | — | — | — |
| `delta` | `double precision` | False | — | — | — |
| `interval_minutes` | `integer` | True | — | — | — |
| `day_of_week` | `integer` | True | — | — | — |
| `slot` | `integer` | True | — | — | — |
| `nocni_odber` | `boolean` | True | — | — | — |
| `platne` | `boolean` | True | — | — | — |
| `gap_detected` | `boolean` | True | — | — | — |
| `synthetic` | `boolean` | True | — | — | — |
| `zdroj` | `character varying(20)` | True | — | — | — |
| `created_at` | `timestamp without time zone` | True | — | — | `28a4dae0461e17af` |
| `reset_detected` | `boolean` | True | — | — | — |
| `source_date` | `timestamp without time zone` | False | — | — | — |
| `time_utc` | `timestamp with time zone` | False | — | — | — |
| `time_basis` | `character varying(40)` | False | — | — | — |
| `source_timezone` | `character varying(64)` | False | — | — | — |
| `source_utc_offset_minutes` | `integer` | False | — | — | — |
| `time_fold` | `integer` | False | — | — | — |
| `timestamp_position` | `character varying(20)` | False | — | — | — |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `Mereni_plynomery_vse_created_at_not_null` | NOT NULL | `created_at` | — | True | — | `2af743a020ee4a60` |
| `Mereni_plynomery_vse_date_not_null` | NOT NULL | `date` | — | True | — | `4bf4db2f2298b301` |
| `Mereni_plynomery_vse_day_of_week_not_null` | NOT NULL | `day_of_week` | — | True | — | `dffe59a4bb6f4324` |
| `Mereni_plynomery_vse_gap_detected_not_null` | NOT NULL | `gap_detected` | — | True | — | `4d6d8a7c9b289b70` |
| `Mereni_plynomery_vse_id_not_null` | NOT NULL | `id` | — | True | — | `6d7506d8233cbea9` |
| `Mereni_plynomery_vse_identifikace_not_null` | NOT NULL | `identifikace` | — | True | — | `9790c65f6a970a78` |
| `Mereni_plynomery_vse_interval_minutes_not_null` | NOT NULL | `interval_minutes` | — | True | — | `0b48c83589c51d38` |
| `Mereni_plynomery_vse_nocni_odber_not_null` | NOT NULL | `nocni_odber` | — | True | — | `a521c9502a82a897` |
| `Mereni_plynomery_vse_objem_not_null` | NOT NULL | `objem` | — | True | — | `c3a6dee0184ef298` |
| `Mereni_plynomery_vse_pkey` | PK | `id` | — | True | — | `8c8464f42472e42e` |
| `Mereni_plynomery_vse_platne_not_null` | NOT NULL | `platne` | — | True | — | `226013e289b3d4f2` |
| `Mereni_plynomery_vse_reset_detected_not_null` | NOT NULL | `reset_detected` | — | True | — | `2a5ed64e80bb0c53` |
| `Mereni_plynomery_vse_slot_not_null` | NOT NULL | `slot` | — | True | — | `916594a05090d05a` |
| `Mereni_plynomery_vse_synthetic_not_null` | NOT NULL | `synthetic` | — | True | — | `4f4df30dd697ae87` |
| `Mereni_plynomery_vse_zdroj_not_null` | NOT NULL | `zdroj` | — | True | — | `aa63d2cc4f1b3d11` |
| `uq_plynomery_ident_date_zdroj` | UNIQUE | `identifikace, date, zdroj` | — | True | — | `fa82e5096cd35ef2` |
| `uq_plynomery_source_recid_zdroj` | UNIQUE | `source_recid, zdroj` | — | True | — | `47adce95f9aa85e4` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `Mereni_plynomery_vse_pkey` | `btree` | `id` | True | True | True | — |
| `ix_monitoring_Mereni_plynomery_vse_source_recid` | `btree` | `source_recid` | False | False | True | — |
| `ix_plynomery_date_desc` | `btree` | `date` | False | False | True | — |
| `ix_plynomery_ident_date_desc` | `btree` | `identifikace, date` | False | False | True | — |
| `ix_plynomery_ident_interval_slot` | `btree` | `identifikace, interval_minutes, day_of_week, slot` | False | False | True | — |
| `ix_plynomery_vse_ident_time_utc` | `btree` | `identifikace, time_utc` | False | False | True | — |
| `ix_plynomery_vse_time_utc` | `btree` | `time_utc` | False | False | True | — |
| `uq_plynomery_ident_date_zdroj` | `btree` | `identifikace, date, zdroj` | True | False | True | — |
| `uq_plynomery_source_recid_zdroj` | `btree` | `source_recid, zdroj` | True | False | True | — |

Triggery včetně interních FK triggerů:

| Název | Čas | Událost | Úroveň | Režim | Interní | Funkce | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `RI_ConstraintTrigger_a_66926` | AFTER | DELETE | ROW | `O` | True | `pg_catalog.RI_FKey_cascade_del()` | `b41d90c0d944cf2e` |
| `RI_ConstraintTrigger_a_66927` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_noaction_upd()` | `d26e435479af8d98` |

### `monitoring.Mereni_vodomery_vse`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `id` | `integer` | True | — | — | `798e32a4132f7837` |
| `source_recid` | `bigint` | False | — | — | — |
| `identifikace` | `character varying(250)` | True | — | — | — |
| `seriove_cislo` | `character varying(250)` | True | — | — | — |
| `date` | `timestamp without time zone` | True | — | — | — |
| `objem` | `double precision` | True | — | — | — |
| `delta` | `double precision` | False | — | — | — |
| `interval_minutes` | `integer` | True | — | — | — |
| `day_of_week` | `integer` | True | — | — | — |
| `slot` | `integer` | True | — | — | — |
| `nocni_odber` | `boolean` | True | — | — | — |
| `platne` | `boolean` | True | — | — | — |
| `gap_detected` | `boolean` | True | — | — | — |
| `synthetic` | `boolean` | True | — | — | — |
| `zdroj` | `character varying(20)` | True | — | — | — |
| `created_at` | `timestamp without time zone` | True | — | — | `28a4dae0461e17af` |
| `reset_detected` | `boolean` | True | — | — | — |
| `source_date` | `timestamp without time zone` | False | — | — | — |
| `time_utc` | `timestamp with time zone` | False | — | — | — |
| `time_basis` | `character varying(40)` | False | — | — | — |
| `source_timezone` | `character varying(64)` | False | — | — | — |
| `source_utc_offset_minutes` | `integer` | False | — | — | — |
| `time_fold` | `integer` | False | — | — | — |
| `timestamp_position` | `character varying(20)` | False | — | — | — |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `Mereni_vodomery_vse_created_at_not_null` | NOT NULL | `created_at` | — | True | — | `2af743a020ee4a60` |
| `Mereni_vodomery_vse_date_not_null` | NOT NULL | `date` | — | True | — | `4bf4db2f2298b301` |
| `Mereni_vodomery_vse_day_of_week_not_null` | NOT NULL | `day_of_week` | — | True | — | `dffe59a4bb6f4324` |
| `Mereni_vodomery_vse_gap_detected_not_null` | NOT NULL | `gap_detected` | — | True | — | `4d6d8a7c9b289b70` |
| `Mereni_vodomery_vse_id_not_null` | NOT NULL | `id` | — | True | — | `6d7506d8233cbea9` |
| `Mereni_vodomery_vse_identifikace_not_null` | NOT NULL | `identifikace` | — | True | — | `9790c65f6a970a78` |
| `Mereni_vodomery_vse_interval_minutes_not_null` | NOT NULL | `interval_minutes` | — | True | — | `0b48c83589c51d38` |
| `Mereni_vodomery_vse_nocni_odber_not_null` | NOT NULL | `nocni_odber` | — | True | — | `a521c9502a82a897` |
| `Mereni_vodomery_vse_objem_not_null` | NOT NULL | `objem` | — | True | — | `c3a6dee0184ef298` |
| `Mereni_vodomery_vse_pkey` | PK | `id` | — | True | — | `8c8464f42472e42e` |
| `Mereni_vodomery_vse_platne_not_null` | NOT NULL | `platne` | — | True | — | `226013e289b3d4f2` |
| `Mereni_vodomery_vse_reset_detected_not_null` | NOT NULL | `reset_detected` | — | True | — | `2a5ed64e80bb0c53` |
| `Mereni_vodomery_vse_seriove_cislo_not_null` | NOT NULL | `seriove_cislo` | — | True | — | `7ccc8ed73663d4e5` |
| `Mereni_vodomery_vse_slot_not_null` | NOT NULL | `slot` | — | True | — | `916594a05090d05a` |
| `Mereni_vodomery_vse_synthetic_not_null` | NOT NULL | `synthetic` | — | True | — | `4f4df30dd697ae87` |
| `Mereni_vodomery_vse_zdroj_not_null` | NOT NULL | `zdroj` | — | True | — | `aa63d2cc4f1b3d11` |
| `fk_vodomery_mereni_ident_reference` | FK | `identifikace` | `evidence.vodomery_identifikace(identifikace)` | True | DELETE RESTRICT; UPDATE RESTRICT | `c19e14accb7f9380` |
| `uq_ident_date_zdroj` | UNIQUE | `identifikace, date, zdroj` | — | True | — | `fa82e5096cd35ef2` |
| `uq_source_recid_zdroj` | UNIQUE | `source_recid, zdroj` | — | True | — | `47adce95f9aa85e4` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `Mereni_vodomery_vse_pkey` | `btree` | `id` | True | True | True | — |
| `ix_date_desc` | `btree` | `date` | False | False | True | — |
| `ix_ident_date_desc` | `btree` | `identifikace, date` | False | False | True | — |
| `ix_ident_interval_slot` | `btree` | `identifikace, interval_minutes, day_of_week, slot` | False | False | True | — |
| `ix_monitoring_Mereni_vodomery_vse_source_recid` | `btree` | `source_recid` | False | False | True | — |
| `ix_vodomery_vse_ident_time_utc` | `btree` | `identifikace, time_utc` | False | False | True | — |
| `ix_vodomery_vse_time_utc` | `btree` | `time_utc` | False | False | True | — |
| `uq_ident_date_zdroj` | `btree` | `identifikace, date, zdroj` | True | False | True | — |
| `uq_source_recid_zdroj` | `btree` | `source_recid, zdroj` | True | False | True | — |

Triggery včetně interních FK triggerů:

| Název | Čas | Událost | Úroveň | Režim | Interní | Funkce | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `RI_ConstraintTrigger_a_63267` | AFTER | DELETE | ROW | `O` | True | `pg_catalog.RI_FKey_cascade_del()` | `f1e57df22a2b6123` |
| `RI_ConstraintTrigger_a_63268` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_noaction_upd()` | `892dbd66c3b085bc` |
| `RI_ConstraintTrigger_c_166336` | AFTER | INSERT | ROW | `O` | True | `pg_catalog.RI_FKey_check_ins()` | `fda35d0c18927352` |
| `RI_ConstraintTrigger_c_166337` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_check_upd()` | `b8cf22e88e4f65e0` |

### `monitoring.elektromery_binary_config_time_repair_audit`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `audit_id` | `bigint` | True | — | — | `a778b2510d4f12e4` |
| `repair_batch` | `timestamp without time zone` | True | — | — | — |
| `source_key` | `character varying(100)` | True | — | — | — |
| `source_name` | `character varying(20)` | True | — | — | — |
| `file_name` | `character varying(255)` | True | — | — | — |
| `identifikace` | `character varying(250)` | True | — | — | — |
| `old_timestamp_offset_minutes` | `integer` | True | — | — | — |
| `new_timestamp_offset_minutes` | `integer` | True | — | — | — |
| `created_at` | `timestamp without time zone` | True | — | — | `28a4dae0461e17af` |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `elektromery_binary_config_t_new_timestamp_offset_minut_not_null` | NOT NULL | `new_timestamp_offset_minutes` | — | True | — | `c1abf82f9c2d004a` |
| `elektromery_binary_config_t_old_timestamp_offset_minut_not_null` | NOT NULL | `old_timestamp_offset_minutes` | — | True | — | `7b3b2bc533530b38` |
| `elektromery_binary_config_time_repair_aud_identifikace_not_null` | NOT NULL | `identifikace` | — | True | — | `9790c65f6a970a78` |
| `elektromery_binary_config_time_repair_aud_repair_batch_not_null` | NOT NULL | `repair_batch` | — | True | — | `c01d57d30fc1c5d0` |
| `elektromery_binary_config_time_repair_audi_source_name_not_null` | NOT NULL | `source_name` | — | True | — | `0cf466f2518fe681` |
| `elektromery_binary_config_time_repair_audit_audit_id_not_null` | NOT NULL | `audit_id` | — | True | — | `02ad468075b3a45d` |
| `elektromery_binary_config_time_repair_audit_created_at_not_null` | NOT NULL | `created_at` | — | True | — | `2af743a020ee4a60` |
| `elektromery_binary_config_time_repair_audit_file_name_not_null` | NOT NULL | `file_name` | — | True | — | `6a957198bced74c6` |
| `elektromery_binary_config_time_repair_audit_pkey` | PK | `audit_id` | — | True | — | `b6af7f96bbd7ea4a` |
| `elektromery_binary_config_time_repair_audit_source_key_not_null` | NOT NULL | `source_key` | — | True | — | `c7ee1ceb38df5bae` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `elektromery_binary_config_time_repair_audit_pkey` | `btree` | `audit_id` | True | True | True | — |

### `monitoring.elektromery_binary_time_repair_audit`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `audit_id` | `bigint` | True | — | — | `579fdd465fe7c04d` |
| `repair_batch` | `timestamp without time zone` | True | — | — | — |
| `table_name` | `character varying(40)` | True | — | — | — |
| `row_id` | `bigint` | True | — | — | — |
| `source_key` | `character varying(100)` | True | — | — | — |
| `source_name` | `character varying(20)` | True | — | — | — |
| `identifikace` | `character varying(250)` | True | — | — | — |
| `sample_index` | `bigint` | False | — | — | — |
| `old_date` | `timestamp without time zone` | True | — | — | — |
| `new_date` | `timestamp without time zone` | True | — | — | — |
| `delta` | `double precision` | False | — | — | — |
| `created_at` | `timestamp without time zone` | True | — | — | `28a4dae0461e17af` |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `elektromery_binary_time_repair_audit_audit_id_not_null` | NOT NULL | `audit_id` | — | True | — | `02ad468075b3a45d` |
| `elektromery_binary_time_repair_audit_created_at_not_null` | NOT NULL | `created_at` | — | True | — | `2af743a020ee4a60` |
| `elektromery_binary_time_repair_audit_identifikace_not_null` | NOT NULL | `identifikace` | — | True | — | `9790c65f6a970a78` |
| `elektromery_binary_time_repair_audit_new_date_not_null` | NOT NULL | `new_date` | — | True | — | `71efcc850e5435fe` |
| `elektromery_binary_time_repair_audit_old_date_not_null` | NOT NULL | `old_date` | — | True | — | `0c32c2dec710b379` |
| `elektromery_binary_time_repair_audit_pkey` | PK | `audit_id` | — | True | — | `b6af7f96bbd7ea4a` |
| `elektromery_binary_time_repair_audit_repair_batch_not_null` | NOT NULL | `repair_batch` | — | True | — | `c01d57d30fc1c5d0` |
| `elektromery_binary_time_repair_audit_row_id_not_null` | NOT NULL | `row_id` | — | True | — | `26a6b46f93761399` |
| `elektromery_binary_time_repair_audit_source_key_not_null` | NOT NULL | `source_key` | — | True | — | `c7ee1ceb38df5bae` |
| `elektromery_binary_time_repair_audit_source_name_not_null` | NOT NULL | `source_name` | — | True | — | `0cf466f2518fe681` |
| `elektromery_binary_time_repair_audit_table_name_not_null` | NOT NULL | `table_name` | — | True | — | `3de128dc578c3794` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `elektromery_binary_time_repair_audit_pkey` | `btree` | `audit_id` | True | True | True | — |

### `monitoring.elektromery_softlink_gap_delta_repair_audit`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `audit_id` | `bigint` | True | — | — | `1e39507e741e1261` |
| `repair_batch` | `timestamp without time zone` | True | — | — | `28a4dae0461e17af` |
| `measurement_id` | `integer` | True | — | — | — |
| `identifikace` | `character varying(250)` | True | — | — | — |
| `zdroj` | `character varying(20)` | True | — | — | — |
| `date` | `timestamp without time zone` | True | — | — | — |
| `prev_measurement_id` | `integer` | False | — | — | — |
| `prev_date` | `timestamp without time zone` | False | — | — | — |
| `prev_objem` | `double precision` | False | — | — | — |
| `objem` | `double precision` | False | — | — | — |
| `interval_minutes` | `integer` | False | — | — | — |
| `slot_count` | `integer` | False | — | — | — |
| `old_delta` | `double precision` | False | — | — | — |
| `new_delta` | `double precision` | False | — | — | — |
| `old_nocni_odber` | `boolean` | False | — | — | — |
| `new_nocni_odber` | `boolean` | False | — | — | — |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `elektromery_softlink_gap_delta_repair_a_measurement_id_not_null` | NOT NULL | `measurement_id` | — | True | — | `4ce24fb96de0d103` |
| `elektromery_softlink_gap_delta_repair_aud_identifikace_not_null` | NOT NULL | `identifikace` | — | True | — | `9790c65f6a970a78` |
| `elektromery_softlink_gap_delta_repair_aud_repair_batch_not_null` | NOT NULL | `repair_batch` | — | True | — | `c01d57d30fc1c5d0` |
| `elektromery_softlink_gap_delta_repair_audit_audit_id_not_null` | NOT NULL | `audit_id` | — | True | — | `02ad468075b3a45d` |
| `elektromery_softlink_gap_delta_repair_audit_date_not_null` | NOT NULL | `date` | — | True | — | `4bf4db2f2298b301` |
| `elektromery_softlink_gap_delta_repair_audit_pkey` | PK | `audit_id` | — | True | — | `b6af7f96bbd7ea4a` |
| `elektromery_softlink_gap_delta_repair_audit_zdroj_not_null` | NOT NULL | `zdroj` | — | True | — | `aa63d2cc4f1b3d11` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `elektromery_softlink_gap_delta_repair_audit_pkey` | `btree` | `audit_id` | True | True | True | — |

### `monitoring.historie_vetvi_scvk`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `id` | `bigint` | True | — | — | `84970ce5f79d72d6` |
| `branch_key` | `character varying(20)` | True | — | — | — |
| `branch_title` | `character varying(100)` | True | — | — | — |
| `identifikace` | `character varying(250)` | True | — | — | — |
| `valid_from` | `timestamp without time zone` | True | — | — | — |
| `valid_to_exclusive` | `timestamp without time zone` | False | — | — | — |
| `source_valid_to_inclusive` | `timestamp without time zone` | False | — | — | — |
| `position` | `integer` | True | — | — | — |
| `source` | `character varying(80)` | True | — | — | — |
| `source_table` | `character varying(120)` | False | — | — | — |
| `source_row_id` | `bigint` | False | — | — | — |
| `source_node_id` | `bigint` | False | — | — | — |
| `source_interval_index` | `integer` | False | — | — | — |
| `source_fingerprint` | `character varying(64)` | True | — | — | — |
| `created_at` | `timestamp with time zone` | True | — | — | `28a4dae0461e17af` |
| `created_by` | `text` | True | — | — | `4bd85f6e336fbe82` |
| `note` | `text` | False | — | — | — |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `ck_historie_vetvi_scvk_branch_key` | CHECK | `branch_key` | — | True | — | `8362ebb4e5e7e690` |
| `ck_historie_vetvi_scvk_identifikace_not_blank` | CHECK | `identifikace` | — | True | — | `81023c5aaf440625` |
| `ck_historie_vetvi_scvk_position_positive` | CHECK | `position` | — | True | — | `dfc1d74fc6622798` |
| `ck_historie_vetvi_scvk_source_not_blank` | CHECK | `source` | — | True | — | `f1ee1f45cab83807` |
| `ck_historie_vetvi_scvk_valid_range` | CHECK | `valid_to_exclusive, valid_from` | — | True | — | `e1e814b5be727a34` |
| `historie_vetvi_scvk_branch_key_not_null` | NOT NULL | `branch_key` | — | True | — | `08be101e6e4b1184` |
| `historie_vetvi_scvk_branch_title_not_null` | NOT NULL | `branch_title` | — | True | — | `6d1faa9c0ac0ce07` |
| `historie_vetvi_scvk_created_at_not_null` | NOT NULL | `created_at` | — | True | — | `2af743a020ee4a60` |
| `historie_vetvi_scvk_created_by_not_null` | NOT NULL | `created_by` | — | True | — | `9499ebb02ffa7309` |
| `historie_vetvi_scvk_id_not_null` | NOT NULL | `id` | — | True | — | `6d7506d8233cbea9` |
| `historie_vetvi_scvk_identifikace_not_null` | NOT NULL | `identifikace` | — | True | — | `9790c65f6a970a78` |
| `historie_vetvi_scvk_pkey` | PK | `id` | — | True | — | `8c8464f42472e42e` |
| `historie_vetvi_scvk_position_not_null` | NOT NULL | `position` | — | True | — | `e00193a4ee5abba8` |
| `historie_vetvi_scvk_source_fingerprint_not_null` | NOT NULL | `source_fingerprint` | — | True | — | `a140a0e883746632` |
| `historie_vetvi_scvk_source_not_null` | NOT NULL | `source` | — | True | — | `28984f0141f65d08` |
| `historie_vetvi_scvk_valid_from_not_null` | NOT NULL | `valid_from` | — | True | — | `8c207e4b3816606c` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `historie_vetvi_scvk_pkey` | `btree` | `id` | True | True | True | — |
| `ix_historie_vetvi_scvk_current` | `btree` | `branch_key, identifikace, "position"` | False | False | True | `cb46c2cb0d250e73` |
| `ix_historie_vetvi_scvk_lookup` | `btree` | `branch_key, valid_from, valid_to_exclusive, "position"` | False | False | True | — |
| `ix_historie_vetvi_scvk_meter_lookup` | `btree` | `identifikace, valid_from, valid_to_exclusive` | False | False | True | — |
| `ux_historie_vetvi_scvk_source_fingerprint` | `btree` | `source, source_fingerprint` | True | False | True | — |

### `monitoring.kalorimetry_anomaly_events`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `id` | `integer` | True | — | — | `8507dd1cd5e864fa` |
| `identifikace` | `character varying(250)` | True | — | — | — |
| `event_type` | `character varying(40)` | True | — | — | — |
| `model_version` | `integer` | True | — | — | — |
| `start_time` | `timestamp without time zone` | True | — | — | — |
| `end_time` | `timestamp without time zone` | False | — | — | — |
| `duration_minutes` | `integer` | True | — | — | — |
| `max_z_score` | `double precision` | True | — | — | — |
| `severity` | `character varying(20)` | True | — | — | — |
| `is_active` | `boolean` | True | — | — | — |
| `resolved` | `boolean` | True | — | — | — |
| `resolved_at` | `timestamp without time zone` | False | — | — | — |
| `last_score_time` | `timestamp without time zone` | True | — | — | — |
| `created_at` | `timestamp without time zone` | True | — | — | `28a4dae0461e17af` |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `ck_kalorimetry_event_type_valid` | CHECK | `event_type` | — | True | — | `594cfaa641261d28` |
| `kalorimetry_anomaly_events_created_at_not_null` | NOT NULL | `created_at` | — | True | — | `2af743a020ee4a60` |
| `kalorimetry_anomaly_events_duration_minutes_not_null` | NOT NULL | `duration_minutes` | — | True | — | `71e74e424f076915` |
| `kalorimetry_anomaly_events_event_type_not_null` | NOT NULL | `event_type` | — | True | — | `73e5d6b3bc3ae11a` |
| `kalorimetry_anomaly_events_id_not_null` | NOT NULL | `id` | — | True | — | `6d7506d8233cbea9` |
| `kalorimetry_anomaly_events_identifikace_not_null` | NOT NULL | `identifikace` | — | True | — | `9790c65f6a970a78` |
| `kalorimetry_anomaly_events_is_active_not_null` | NOT NULL | `is_active` | — | True | — | `807261921966d6a8` |
| `kalorimetry_anomaly_events_last_score_time_not_null` | NOT NULL | `last_score_time` | — | True | — | `82cf5a0cb3fcdedd` |
| `kalorimetry_anomaly_events_max_z_score_not_null` | NOT NULL | `max_z_score` | — | True | — | `0ed41e65dbcb4526` |
| `kalorimetry_anomaly_events_model_version_not_null` | NOT NULL | `model_version` | — | True | — | `7d73c393191b4b7f` |
| `kalorimetry_anomaly_events_pkey` | PK | `id` | — | True | — | `8c8464f42472e42e` |
| `kalorimetry_anomaly_events_resolved_not_null` | NOT NULL | `resolved` | — | True | — | `5da1f0176e9419d5` |
| `kalorimetry_anomaly_events_severity_not_null` | NOT NULL | `severity` | — | True | — | `ca336ff2da487c6e` |
| `kalorimetry_anomaly_events_start_time_not_null` | NOT NULL | `start_time` | — | True | — | `26a0d9cd6c2754b6` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `ix_kalorimetry_event_lookup` | `btree` | `identifikace, event_type, model_version` | False | False | True | — |
| `kalorimetry_anomaly_events_pkey` | `btree` | `id` | True | True | True | — |
| `uq_kalorimetry_event_active` | `btree` | `identifikace, event_type, model_version` | True | False | True | `1f7c2dacb8983c63` |

### `monitoring.kalorimetry_anomaly_profiles`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `id` | `integer` | True | — | — | `1316207e2345db1b` |
| `identifikace` | `character varying(250)` | True | — | — | — |
| `interval_minutes` | `integer` | True | — | — | — |
| `day_of_week` | `integer` | True | — | — | — |
| `slot` | `integer` | True | — | — | — |
| `median` | `double precision` | True | — | — | — |
| `mean` | `double precision` | True | — | — | — |
| `p10` | `double precision` | True | — | — | — |
| `p90` | `double precision` | True | — | — | — |
| `std` | `double precision` | True | — | — | — |
| `model_version` | `integer` | True | — | — | — |
| `sample_size` | `integer` | True | — | — | — |
| `created_at` | `timestamp without time zone` | True | — | — | `28a4dae0461e17af` |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `kalorimetry_anomaly_profiles_created_at_not_null` | NOT NULL | `created_at` | — | True | — | `2af743a020ee4a60` |
| `kalorimetry_anomaly_profiles_day_of_week_not_null` | NOT NULL | `day_of_week` | — | True | — | `dffe59a4bb6f4324` |
| `kalorimetry_anomaly_profiles_id_not_null` | NOT NULL | `id` | — | True | — | `6d7506d8233cbea9` |
| `kalorimetry_anomaly_profiles_identifikace_not_null` | NOT NULL | `identifikace` | — | True | — | `9790c65f6a970a78` |
| `kalorimetry_anomaly_profiles_interval_minutes_not_null` | NOT NULL | `interval_minutes` | — | True | — | `0b48c83589c51d38` |
| `kalorimetry_anomaly_profiles_mean_not_null` | NOT NULL | `mean` | — | True | — | `cd3fd9460e247282` |
| `kalorimetry_anomaly_profiles_median_not_null` | NOT NULL | `median` | — | True | — | `f0bbb68e3d0b3ede` |
| `kalorimetry_anomaly_profiles_model_version_not_null` | NOT NULL | `model_version` | — | True | — | `7d73c393191b4b7f` |
| `kalorimetry_anomaly_profiles_p10_not_null` | NOT NULL | `p10` | — | True | — | `18c1f585591dc409` |
| `kalorimetry_anomaly_profiles_p90_not_null` | NOT NULL | `p90` | — | True | — | `c835b6f0d373ff87` |
| `kalorimetry_anomaly_profiles_pkey` | PK | `id` | — | True | — | `8c8464f42472e42e` |
| `kalorimetry_anomaly_profiles_sample_size_not_null` | NOT NULL | `sample_size` | — | True | — | `a361a67648204f69` |
| `kalorimetry_anomaly_profiles_slot_not_null` | NOT NULL | `slot` | — | True | — | `916594a05090d05a` |
| `kalorimetry_anomaly_profiles_std_not_null` | NOT NULL | `std` | — | True | — | `e32cc2ab3af2b3b4` |
| `uq_kalorimetry_profile_key` | UNIQUE | `identifikace, interval_minutes, day_of_week, slot, model_version` | — | True | — | `9d075cbffe035c8c` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `ix_kalorimetry_profile_lookup` | `btree` | `identifikace, interval_minutes, day_of_week, slot` | False | False | True | — |
| `kalorimetry_anomaly_profiles_pkey` | `btree` | `id` | True | True | True | — |
| `uq_kalorimetry_profile_key` | `btree` | `identifikace, interval_minutes, day_of_week, slot, model_version` | True | False | True | — |

### `monitoring.kalorimetry_anomaly_scores`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `id` | `integer` | True | — | — | `c73fbc8c2e0810e5` |
| `measurement_id` | `integer` | True | — | — | — |
| `identifikace` | `character varying(250)` | True | — | — | — |
| `date` | `timestamp without time zone` | True | — | — | — |
| `actual_value` | `double precision` | True | — | — | — |
| `expected_mean` | `double precision` | True | — | — | — |
| `expected_std` | `double precision` | True | — | — | — |
| `expected_median` | `double precision` | False | — | — | — |
| `expected_p10` | `double precision` | False | — | — | — |
| `expected_p90` | `double precision` | False | — | — | — |
| `deviation` | `double precision` | True | — | — | — |
| `z_score` | `double precision` | True | — | — | — |
| `is_anomaly` | `boolean` | True | — | — | — |
| `severity` | `character varying(20)` | False | — | — | — |
| `model_version` | `integer` | True | — | — | — |
| `selected_model_version` | `integer` | True | — | — | — |
| `selection_snapshot_id` | `integer` | True | — | — | — |
| `profile_snapshot_id` | `bigint` | True | — | — | — |
| `created_at` | `timestamp without time zone` | True | — | — | `28a4dae0461e17af` |
| `processed` | `boolean` | True | — | — | `fcbcf165908dd18a` |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `kalorimetry_anomaly_scores_actual_value_not_null` | NOT NULL | `actual_value` | — | True | — | `17e36a81c2beb8b4` |
| `kalorimetry_anomaly_scores_created_at_not_null` | NOT NULL | `created_at` | — | True | — | `2af743a020ee4a60` |
| `kalorimetry_anomaly_scores_date_not_null` | NOT NULL | `date` | — | True | — | `4bf4db2f2298b301` |
| `kalorimetry_anomaly_scores_deviation_not_null` | NOT NULL | `deviation` | — | True | — | `72f0098ce903dbf9` |
| `kalorimetry_anomaly_scores_expected_mean_not_null` | NOT NULL | `expected_mean` | — | True | — | `2290f3acf7050f96` |
| `kalorimetry_anomaly_scores_expected_std_not_null` | NOT NULL | `expected_std` | — | True | — | `060ebc7b996caff8` |
| `kalorimetry_anomaly_scores_id_not_null` | NOT NULL | `id` | — | True | — | `6d7506d8233cbea9` |
| `kalorimetry_anomaly_scores_identifikace_not_null` | NOT NULL | `identifikace` | — | True | — | `9790c65f6a970a78` |
| `kalorimetry_anomaly_scores_is_anomaly_not_null` | NOT NULL | `is_anomaly` | — | True | — | `941fa98f6ff5d8b9` |
| `kalorimetry_anomaly_scores_measurement_id_fkey` | FK | `measurement_id` | `monitoring.Mereni_kalorimetry_vse(id)` | True | DELETE CASCADE; UPDATE NO ACTION | `beff01c917d5be30` |
| `kalorimetry_anomaly_scores_measurement_id_not_null` | NOT NULL | `measurement_id` | — | True | — | `4ce24fb96de0d103` |
| `kalorimetry_anomaly_scores_model_version_not_null` | NOT NULL | `model_version` | — | True | — | `7d73c393191b4b7f` |
| `kalorimetry_anomaly_scores_pkey` | PK | `id` | — | True | — | `8c8464f42472e42e` |
| `kalorimetry_anomaly_scores_processed_not_null` | NOT NULL | `processed` | — | True | — | `0df10ad82f8bb632` |
| `kalorimetry_anomaly_scores_profile_snapshot_id_not_null` | NOT NULL | `profile_snapshot_id` | — | True | — | `de04942e6d025a8b` |
| `kalorimetry_anomaly_scores_selected_model_version_not_null` | NOT NULL | `selected_model_version` | — | True | — | `f614b9917531766c` |
| `kalorimetry_anomaly_scores_selection_snapshot_id_not_null` | NOT NULL | `selection_snapshot_id` | — | True | — | `bf69d8dbcfc9d857` |
| `kalorimetry_anomaly_scores_z_score_not_null` | NOT NULL | `z_score` | — | True | — | `9f29ae1e99e86c6a` |
| `uq_kalorimetry_score_measurement_model` | UNIQUE | `measurement_id, model_version` | — | True | — | `c582fc898618541e` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `ix_kalorimetry_score_ident_date` | `btree` | `identifikace, date` | False | False | True | — |
| `ix_kalorimetry_score_is_anomaly` | `btree` | `is_anomaly` | False | False | True | — |
| `ix_kalorimetry_score_processed` | `btree` | `processed` | False | False | True | — |
| `ix_kalorimetry_score_profile_snapshot` | `btree` | `profile_snapshot_id` | False | False | True | — |
| `ix_kalorimetry_score_selection_snapshot` | `btree` | `selection_snapshot_id` | False | False | True | — |
| `kalorimetry_anomaly_scores_pkey` | `btree` | `id` | True | True | True | — |
| `uq_kalorimetry_score_measurement_model` | `btree` | `measurement_id, model_version` | True | False | True | — |

Triggery včetně interních FK triggerů:

| Název | Čas | Událost | Úroveň | Režim | Interní | Funkce | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `RI_ConstraintTrigger_c_108151` | AFTER | INSERT | ROW | `O` | True | `pg_catalog.RI_FKey_check_ins()` | `85f90cbe90bb2553` |
| `RI_ConstraintTrigger_c_108152` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_check_upd()` | `045bfa285a33f771` |

### `monitoring.kalorimetry_event_engine_state`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `model_version` | `integer` | True | — | — | `0f531dd75b849697` |
| `last_score_id` | `bigint` | True | — | — | — |
| `updated_at` | `timestamp without time zone` | True | — | — | `28a4dae0461e17af` |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `kalorimetry_event_engine_state_last_score_id_not_null` | NOT NULL | `last_score_id` | — | True | — | `7bb6ab267a2808ba` |
| `kalorimetry_event_engine_state_model_version_not_null` | NOT NULL | `model_version` | — | True | — | `7d73c393191b4b7f` |
| `kalorimetry_event_engine_state_pkey` | PK | `model_version` | — | True | — | `6b86795fd2ce0e26` |
| `kalorimetry_event_engine_state_updated_at_not_null` | NOT NULL | `updated_at` | — | True | — | `85acee4d0e8f8bc3` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `kalorimetry_event_engine_state_pkey` | `btree` | `model_version` | True | True | True | — |

### `monitoring.kalorimetry_event_state`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `id` | `integer` | True | — | — | `ca09c8f366bb6c5a` |
| `identifikace` | `character varying(250)` | True | — | — | — |
| `event_type` | `character varying(40)` | True | — | — | — |
| `model_version` | `integer` | True | — | — | — |
| `consecutive_count` | `integer` | True | — | — | — |
| `is_event_active` | `boolean` | True | — | — | — |
| `event_start_time` | `timestamp without time zone` | False | — | — | — |
| `max_z_score` | `double precision` | True | — | — | — |
| `last_score_time` | `timestamp without time zone` | False | — | — | — |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `kalorimetry_event_state_consecutive_count_not_null` | NOT NULL | `consecutive_count` | — | True | — | `b3255f396a82f157` |
| `kalorimetry_event_state_event_type_not_null` | NOT NULL | `event_type` | — | True | — | `73e5d6b3bc3ae11a` |
| `kalorimetry_event_state_id_not_null` | NOT NULL | `id` | — | True | — | `6d7506d8233cbea9` |
| `kalorimetry_event_state_identifikace_not_null` | NOT NULL | `identifikace` | — | True | — | `9790c65f6a970a78` |
| `kalorimetry_event_state_is_event_active_not_null` | NOT NULL | `is_event_active` | — | True | — | `a56528741d922bd3` |
| `kalorimetry_event_state_max_z_score_not_null` | NOT NULL | `max_z_score` | — | True | — | `0ed41e65dbcb4526` |
| `kalorimetry_event_state_model_version_not_null` | NOT NULL | `model_version` | — | True | — | `7d73c393191b4b7f` |
| `kalorimetry_event_state_pkey` | PK | `id` | — | True | — | `8c8464f42472e42e` |
| `uq_kalorimetry_event_state_identity` | UNIQUE | `identifikace, event_type, model_version` | — | True | — | `cc7506f543a6700a` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `kalorimetry_event_state_pkey` | `btree` | `id` | True | True | True | — |
| `uq_kalorimetry_event_state_identity` | `btree` | `identifikace, event_type, model_version` | True | False | True | — |

### `monitoring.kalorimetry_import_state`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `zdroj` | `character varying(20)` | True | — | — | — |
| `last_source_recid` | `bigint` | True | — | — | — |
| `updated_at` | `timestamp without time zone` | True | — | — | `28a4dae0461e17af` |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `kalorimetry_import_state_last_source_recid_not_null` | NOT NULL | `last_source_recid` | — | True | — | `22b503dab938c698` |
| `kalorimetry_import_state_pkey` | PK | `zdroj` | — | True | — | `0a1b884e81c086a1` |
| `kalorimetry_import_state_updated_at_not_null` | NOT NULL | `updated_at` | — | True | — | `85acee4d0e8f8bc3` |
| `kalorimetry_import_state_zdroj_not_null` | NOT NULL | `zdroj` | — | True | — | `aa63d2cc4f1b3d11` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `kalorimetry_import_state_pkey` | `btree` | `zdroj` | True | True | True | — |

### `monitoring.kalorimetry_model_selection_runs`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `id` | `integer` | True | — | — | `dae61d9452dd33b5` |
| `train_start` | `timestamp without time zone` | True | — | — | — |
| `train_end` | `timestamp without time zone` | True | — | — | — |
| `validation_start` | `timestamp without time zone` | True | — | — | — |
| `validation_end` | `timestamp without time zone` | True | — | — | — |
| `deploy_start` | `timestamp without time zone` | True | — | — | — |
| `deploy_end` | `timestamp without time zone` | True | — | — | — |
| `selected_model_version` | `integer` | True | — | — | — |
| `selected_model_name` | `character varying(100)` | True | — | — | — |
| `created_at` | `timestamp without time zone` | True | — | — | `28a4dae0461e17af` |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `kalorimetry_model_selection_run_selected_model_version_not_null` | NOT NULL | `selected_model_version` | — | True | — | `f614b9917531766c` |
| `kalorimetry_model_selection_runs_created_at_not_null` | NOT NULL | `created_at` | — | True | — | `2af743a020ee4a60` |
| `kalorimetry_model_selection_runs_deploy_end_not_null` | NOT NULL | `deploy_end` | — | True | — | `95d8c629503d7394` |
| `kalorimetry_model_selection_runs_deploy_start_not_null` | NOT NULL | `deploy_start` | — | True | — | `7182a62d02c7ce41` |
| `kalorimetry_model_selection_runs_id_not_null` | NOT NULL | `id` | — | True | — | `6d7506d8233cbea9` |
| `kalorimetry_model_selection_runs_pkey` | PK | `id` | — | True | — | `8c8464f42472e42e` |
| `kalorimetry_model_selection_runs_selected_model_name_not_null` | NOT NULL | `selected_model_name` | — | True | — | `5d14b1913b7ce9dd` |
| `kalorimetry_model_selection_runs_train_end_not_null` | NOT NULL | `train_end` | — | True | — | `92632de8a43bfb9b` |
| `kalorimetry_model_selection_runs_train_start_not_null` | NOT NULL | `train_start` | — | True | — | `54f052f89a930255` |
| `kalorimetry_model_selection_runs_validation_end_not_null` | NOT NULL | `validation_end` | — | True | — | `2dd8bdfc4addbd48` |
| `kalorimetry_model_selection_runs_validation_start_not_null` | NOT NULL | `validation_start` | — | True | — | `1a49e4a8b45d1159` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `ix_kalorimetry_model_selection_runs_created` | `btree` | `created_at` | False | False | True | — |
| `kalorimetry_model_selection_runs_pkey` | `btree` | `id` | True | True | True | — |

### `monitoring.kalorimetry_model_validation_metrics`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `id` | `integer` | True | — | — | `3871dc661fbd5668` |
| `run_id` | `integer` | True | — | — | — |
| `model_version` | `integer` | True | — | — | — |
| `identifikace` | `character varying(250)` | True | — | — | — |
| `rolling_backtest_fold_count` | `integer` | True | — | — | — |
| `matched_fold_count` | `integer` | True | — | — | — |
| `validation_total_count` | `integer` | True | — | — | — |
| `matched_validation_count` | `integer` | True | — | — | — |
| `coverage` | `double precision` | True | — | — | — |
| `mae` | `double precision` | False | — | — | — |
| `rmse` | `double precision` | False | — | — | — |
| `bias` | `double precision` | False | — | — | — |
| `wape` | `double precision` | False | — | — | — |
| `created_at` | `timestamp without time zone` | True | — | — | `28a4dae0461e17af` |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `kalorimetry_model_validatio_rolling_backtest_fold_coun_not_null` | NOT NULL | `rolling_backtest_fold_count` | — | True | — | `0999dd3f097e8435` |
| `kalorimetry_model_validation__matched_validation_count_not_null` | NOT NULL | `matched_validation_count` | — | True | — | `499222465466df36` |
| `kalorimetry_model_validation_me_validation_total_count_not_null` | NOT NULL | `validation_total_count` | — | True | — | `6e78749b899a1756` |
| `kalorimetry_model_validation_metric_matched_fold_count_not_null` | NOT NULL | `matched_fold_count` | — | True | — | `01f5e7dcf9e475b9` |
| `kalorimetry_model_validation_metrics_coverage_not_null` | NOT NULL | `coverage` | — | True | — | `d9a07e05c288e47d` |
| `kalorimetry_model_validation_metrics_created_at_not_null` | NOT NULL | `created_at` | — | True | — | `2af743a020ee4a60` |
| `kalorimetry_model_validation_metrics_id_not_null` | NOT NULL | `id` | — | True | — | `6d7506d8233cbea9` |
| `kalorimetry_model_validation_metrics_identifikace_not_null` | NOT NULL | `identifikace` | — | True | — | `9790c65f6a970a78` |
| `kalorimetry_model_validation_metrics_model_version_not_null` | NOT NULL | `model_version` | — | True | — | `7d73c393191b4b7f` |
| `kalorimetry_model_validation_metrics_pkey` | PK | `id` | — | True | — | `8c8464f42472e42e` |
| `kalorimetry_model_validation_metrics_run_id_fkey` | FK | `run_id` | `monitoring.kalorimetry_model_validation_runs(id)` | True | DELETE CASCADE; UPDATE NO ACTION | `64e8fc9b3af130a9` |
| `kalorimetry_model_validation_metrics_run_id_not_null` | NOT NULL | `run_id` | — | True | — | `ed20263d01b7a1f5` |
| `uq_kalorimetry_validation_metric_run_ident` | UNIQUE | `run_id, identifikace` | — | True | — | `1a35b15fa9d46f1c` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `ix_kalorimetry_validation_metric_model_wape` | `btree` | `model_version, wape` | False | False | True | — |
| `ix_kalorimetry_validation_metric_run` | `btree` | `run_id` | False | False | True | — |
| `kalorimetry_model_validation_metrics_pkey` | `btree` | `id` | True | True | True | — |
| `uq_kalorimetry_validation_metric_run_ident` | `btree` | `run_id, identifikace` | True | False | True | — |

Triggery včetně interních FK triggerů:

| Název | Čas | Událost | Úroveň | Režim | Interní | Funkce | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `RI_ConstraintTrigger_c_107677` | AFTER | INSERT | ROW | `O` | True | `pg_catalog.RI_FKey_check_ins()` | `f51418194c986aed` |
| `RI_ConstraintTrigger_c_107678` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_check_upd()` | `43e7dab759daa259` |

### `monitoring.kalorimetry_model_validation_runs`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `id` | `integer` | True | — | — | `c3907c44966b92f7` |
| `model_version` | `integer` | True | — | — | — |
| `model_key` | `character varying(80)` | True | — | — | — |
| `reference_end` | `timestamp without time zone` | True | — | — | — |
| `fold_count` | `integer` | True | — | — | — |
| `created_at` | `timestamp without time zone` | True | — | — | `28a4dae0461e17af` |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `kalorimetry_model_validation_runs_created_at_not_null` | NOT NULL | `created_at` | — | True | — | `2af743a020ee4a60` |
| `kalorimetry_model_validation_runs_fold_count_not_null` | NOT NULL | `fold_count` | — | True | — | `1e47d015393e159d` |
| `kalorimetry_model_validation_runs_id_not_null` | NOT NULL | `id` | — | True | — | `6d7506d8233cbea9` |
| `kalorimetry_model_validation_runs_model_key_not_null` | NOT NULL | `model_key` | — | True | — | `b593be4dadcfc6c7` |
| `kalorimetry_model_validation_runs_model_version_not_null` | NOT NULL | `model_version` | — | True | — | `7d73c393191b4b7f` |
| `kalorimetry_model_validation_runs_pkey` | PK | `id` | — | True | — | `8c8464f42472e42e` |
| `kalorimetry_model_validation_runs_reference_end_not_null` | NOT NULL | `reference_end` | — | True | — | `4fb984a12af748fe` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `ix_kalorimetry_model_validation_runs_model_reference` | `btree` | `model_version, reference_end` | False | False | True | — |
| `kalorimetry_model_validation_runs_pkey` | `btree` | `id` | True | True | True | — |

Triggery včetně interních FK triggerů:

| Název | Čas | Událost | Úroveň | Režim | Interní | Funkce | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `RI_ConstraintTrigger_a_107675` | AFTER | DELETE | ROW | `O` | True | `pg_catalog.RI_FKey_cascade_del()` | `edc467844306ce5b` |
| `RI_ConstraintTrigger_a_107676` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_noaction_upd()` | `cb7cc25cf4ff36a9` |

### `monitoring.kalorimetry_outlier_reviews`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `id` | `integer` | True | `d` | — | — |
| `identifikace` | `character varying(250)` | True | — | — | — |
| `date` | `timestamp without time zone` | True | — | — | — |
| `zdroj` | `character varying(20)` | True | — | — | — |
| `source_recid` | `bigint` | False | — | — | — |
| `seriove_cislo` | `character varying(100)` | True | — | — | — |
| `interval_minutes` | `integer` | True | — | — | — |
| `detection_kind` | `character varying(30)` | True | — | — | — |
| `current_objem` | `double precision` | True | — | — | — |
| `baseline_objem` | `double precision` | False | — | — | — |
| `baseline_date` | `timestamp without time zone` | False | — | — | — |
| `candidate_delta` | `double precision` | True | — | — | — |
| `threshold_delta` | `double precision` | False | — | — | — |
| `sample_size` | `integer` | False | — | — | — |
| `median_delta` | `double precision` | False | — | — | — |
| `p90_delta` | `double precision` | False | — | — | — |
| `p99_delta` | `double precision` | False | — | — | — |
| `std_delta` | `double precision` | False | — | — | — |
| `review_status` | `character varying(30)` | True | — | — | `41d1536a4094d362` |
| `review_note` | `text` | False | — | — | — |
| `reviewed_by` | `character varying(250)` | False | — | — | — |
| `reviewed_at` | `timestamp without time zone` | False | — | — | — |
| `created_at` | `timestamp without time zone` | True | — | — | `28a4dae0461e17af` |
| `next_baseline_objem` | `double precision` | False | — | — | — |
| `next_baseline_date` | `timestamp without time zone` | False | — | — | — |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `ck_kalorimetry_outlier_review_detection_kind_valid` | CHECK | `detection_kind` | — | True | — | `d7e24539a389401a` |
| `ck_kalorimetry_outlier_review_status_valid` | CHECK | `review_status` | — | True | — | `6630ca7d53b15028` |
| `kalorimetry_outlier_reviews_candidate_delta_not_null` | NOT NULL | `candidate_delta` | — | True | — | `ded53df5243ed22f` |
| `kalorimetry_outlier_reviews_created_at_not_null` | NOT NULL | `created_at` | — | True | — | `2af743a020ee4a60` |
| `kalorimetry_outlier_reviews_current_objem_not_null` | NOT NULL | `current_objem` | — | True | — | `21fe6fc05d92445d` |
| `kalorimetry_outlier_reviews_date_not_null` | NOT NULL | `date` | — | True | — | `4bf4db2f2298b301` |
| `kalorimetry_outlier_reviews_detection_kind_not_null` | NOT NULL | `detection_kind` | — | True | — | `2a0df71d24133e86` |
| `kalorimetry_outlier_reviews_id_not_null` | NOT NULL | `id` | — | True | — | `6d7506d8233cbea9` |
| `kalorimetry_outlier_reviews_identifikace_not_null` | NOT NULL | `identifikace` | — | True | — | `9790c65f6a970a78` |
| `kalorimetry_outlier_reviews_interval_minutes_not_null` | NOT NULL | `interval_minutes` | — | True | — | `0b48c83589c51d38` |
| `kalorimetry_outlier_reviews_pkey` | PK | `id` | — | True | — | `8c8464f42472e42e` |
| `kalorimetry_outlier_reviews_review_status_not_null` | NOT NULL | `review_status` | — | True | — | `58db041c3e4fe1f7` |
| `kalorimetry_outlier_reviews_seriove_cislo_not_null` | NOT NULL | `seriove_cislo` | — | True | — | `7ccc8ed73663d4e5` |
| `kalorimetry_outlier_reviews_zdroj_not_null` | NOT NULL | `zdroj` | — | True | — | `aa63d2cc4f1b3d11` |
| `uq_kalorimetry_outlier_review_ident_date_source` | UNIQUE | `identifikace, date, zdroj` | — | True | — | `fa82e5096cd35ef2` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `ix_kalorimetry_outlier_review_ident_date` | `btree` | `identifikace, date` | False | False | True | — |
| `ix_kalorimetry_outlier_review_status_date` | `btree` | `review_status, date` | False | False | True | — |
| `kalorimetry_outlier_reviews_pkey` | `btree` | `id` | True | True | True | — |
| `uq_kalorimetry_outlier_review_ident_date_source` | `btree` | `identifikace, date, zdroj` | True | False | True | — |

### `monitoring.kalorimetry_scoring_state`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `model_version` | `integer` | True | — | — | `1b6d33dfd3016021` |
| `last_measurement_id` | `bigint` | True | — | — | — |
| `updated_at` | `timestamp without time zone` | True | — | — | `28a4dae0461e17af` |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `kalorimetry_scoring_state_last_measurement_id_not_null` | NOT NULL | `last_measurement_id` | — | True | — | `29c041bc827fc2ac` |
| `kalorimetry_scoring_state_model_version_not_null` | NOT NULL | `model_version` | — | True | — | `7d73c393191b4b7f` |
| `kalorimetry_scoring_state_pkey` | PK | `model_version` | — | True | — | `6b86795fd2ce0e26` |
| `kalorimetry_scoring_state_updated_at_not_null` | NOT NULL | `updated_at` | — | True | — | `85acee4d0e8f8bc3` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `kalorimetry_scoring_state_pkey` | `btree` | `model_version` | True | True | True | — |

### `monitoring.kalorimetry_weather_model_profiles`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `id` | `integer` | True | — | — | `97cbba5a52e3cf62` |
| `identifikace` | `character varying(250)` | True | — | — | — |
| `interval_minutes` | `integer` | True | — | — | — |
| `day_of_week` | `integer` | True | — | — | — |
| `slot` | `integer` | True | — | — | — |
| `base_mean` | `double precision` | True | — | — | — |
| `hdd_slope` | `double precision` | True | — | — | — |
| `hdd_24h_mean` | `double precision` | True | — | — | — |
| `residual_mean` | `double precision` | True | — | — | — |
| `residual_median` | `double precision` | True | — | — | — |
| `residual_p10` | `double precision` | True | — | — | — |
| `residual_p90` | `double precision` | True | — | — | — |
| `residual_std` | `double precision` | True | — | — | — |
| `model_version` | `integer` | True | — | — | — |
| `sample_size` | `integer` | True | — | — | — |
| `created_at` | `timestamp without time zone` | True | — | — | `28a4dae0461e17af` |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `kalorimetry_weather_model_profiles_base_mean_not_null` | NOT NULL | `base_mean` | — | True | — | `91be1b10222f5a5c` |
| `kalorimetry_weather_model_profiles_created_at_not_null` | NOT NULL | `created_at` | — | True | — | `2af743a020ee4a60` |
| `kalorimetry_weather_model_profiles_day_of_week_not_null` | NOT NULL | `day_of_week` | — | True | — | `dffe59a4bb6f4324` |
| `kalorimetry_weather_model_profiles_hdd_24h_mean_not_null` | NOT NULL | `hdd_24h_mean` | — | True | — | `e80934bd78ade59b` |
| `kalorimetry_weather_model_profiles_hdd_slope_not_null` | NOT NULL | `hdd_slope` | — | True | — | `e0e619063e5d3f20` |
| `kalorimetry_weather_model_profiles_id_not_null` | NOT NULL | `id` | — | True | — | `6d7506d8233cbea9` |
| `kalorimetry_weather_model_profiles_identifikace_not_null` | NOT NULL | `identifikace` | — | True | — | `9790c65f6a970a78` |
| `kalorimetry_weather_model_profiles_interval_minutes_not_null` | NOT NULL | `interval_minutes` | — | True | — | `0b48c83589c51d38` |
| `kalorimetry_weather_model_profiles_model_version_not_null` | NOT NULL | `model_version` | — | True | — | `7d73c393191b4b7f` |
| `kalorimetry_weather_model_profiles_pkey` | PK | `id` | — | True | — | `8c8464f42472e42e` |
| `kalorimetry_weather_model_profiles_residual_mean_not_null` | NOT NULL | `residual_mean` | — | True | — | `211327dcd660ae97` |
| `kalorimetry_weather_model_profiles_residual_median_not_null` | NOT NULL | `residual_median` | — | True | — | `73d69656f5cae3eb` |
| `kalorimetry_weather_model_profiles_residual_p10_not_null` | NOT NULL | `residual_p10` | — | True | — | `8e7ab45a83f16944` |
| `kalorimetry_weather_model_profiles_residual_p90_not_null` | NOT NULL | `residual_p90` | — | True | — | `03698e29fa5ad5f8` |
| `kalorimetry_weather_model_profiles_residual_std_not_null` | NOT NULL | `residual_std` | — | True | — | `753088dbb1c6b657` |
| `kalorimetry_weather_model_profiles_sample_size_not_null` | NOT NULL | `sample_size` | — | True | — | `a361a67648204f69` |
| `kalorimetry_weather_model_profiles_slot_not_null` | NOT NULL | `slot` | — | True | — | `916594a05090d05a` |
| `uq_kalorimetry_weather_profile_key` | UNIQUE | `identifikace, interval_minutes, day_of_week, slot, model_version` | — | True | — | `9d075cbffe035c8c` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `ix_kalorimetry_weather_profile_lookup` | `btree` | `identifikace, interval_minutes, day_of_week, slot` | False | False | True | — |
| `kalorimetry_weather_model_profiles_pkey` | `btree` | `id` | True | True | True | — |
| `uq_kalorimetry_weather_profile_key` | `btree` | `identifikace, interval_minutes, day_of_week, slot, model_version` | True | False | True | — |

### `monitoring.manometry_import_state`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `zdroj` | `character varying(20)` | True | — | — | — |
| `last_source_recid` | `bigint` | True | — | — | — |
| `updated_at` | `timestamp without time zone` | True | — | — | `28a4dae0461e17af` |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `manometry_import_state_last_source_recid_not_null` | NOT NULL | `last_source_recid` | — | True | — | `22b503dab938c698` |
| `manometry_import_state_pkey` | PK | `zdroj` | — | True | — | `0a1b884e81c086a1` |
| `manometry_import_state_updated_at_not_null` | NOT NULL | `updated_at` | — | True | — | `85acee4d0e8f8bc3` |
| `manometry_import_state_zdroj_not_null` | NOT NULL | `zdroj` | — | True | — | `aa63d2cc4f1b3d11` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `manometry_import_state_pkey` | `btree` | `zdroj` | True | True | True | — |

### `monitoring.meteo_forecast_hourly`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `datetime_hour` | `timestamp without time zone` | True | — | — | — |
| `forecast_run_at` | `timestamp without time zone` | True | — | — | — |
| `temperature` | `numeric(5,2)` | True | — | — | — |
| `apparent_temperature` | `numeric(5,2)` | False | — | — | — |
| `relative_humidity` | `numeric(5,2)` | False | — | — | — |
| `precipitation` | `numeric(6,2)` | False | — | — | — |
| `snowfall` | `numeric(6,2)` | False | — | — | — |
| `cloud_cover` | `numeric(5,2)` | False | — | — | — |
| `wind_speed` | `numeric(5,2)` | False | — | — | — |
| `surface_pressure` | `numeric(7,2)` | False | — | — | — |
| `heating_degree_hours` | `numeric(5,2)` | True | — | — | — |
| `cooling_degree_hours` | `numeric(5,2)` | True | — | — | — |
| `created_at` | `timestamp without time zone` | True | — | — | `28a4dae0461e17af` |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `meteo_forecast_hourly_cooling_degree_hours_not_null` | NOT NULL | `cooling_degree_hours` | — | True | — | `3d68804141dabb22` |
| `meteo_forecast_hourly_created_at_not_null` | NOT NULL | `created_at` | — | True | — | `2af743a020ee4a60` |
| `meteo_forecast_hourly_datetime_hour_not_null` | NOT NULL | `datetime_hour` | — | True | — | `478aea3e83387f1a` |
| `meteo_forecast_hourly_forecast_run_at_not_null` | NOT NULL | `forecast_run_at` | — | True | — | `566f68f05eb1e9ac` |
| `meteo_forecast_hourly_heating_degree_hours_not_null` | NOT NULL | `heating_degree_hours` | — | True | — | `9c440d12ca944761` |
| `meteo_forecast_hourly_pkey` | PK | `forecast_run_at, datetime_hour` | — | True | — | `8f328cce6774111f` |
| `meteo_forecast_hourly_temperature_not_null` | NOT NULL | `temperature` | — | True | — | `284515f3c5b4ebd8` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `ix_meteo_forecast_hourly_run_at` | `btree` | `forecast_run_at` | False | False | True | — |
| `meteo_forecast_hourly_pkey` | `btree` | `forecast_run_at, datetime_hour` | True | True | True | — |

### `monitoring.meteo_hourly`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `datetime_hour` | `timestamp without time zone` | True | — | — | — |
| `temperature` | `numeric(5,2)` | True | — | — | — |
| `apparent_temperature` | `numeric(5,2)` | False | — | — | — |
| `relative_humidity` | `numeric(5,2)` | False | — | — | — |
| `precipitation` | `numeric(6,2)` | False | — | — | — |
| `snowfall` | `numeric(6,2)` | False | — | — | — |
| `cloud_cover` | `numeric(5,2)` | False | — | — | — |
| `wind_speed` | `numeric(5,2)` | False | — | — | — |
| `surface_pressure` | `numeric(7,2)` | False | — | — | — |
| `heating_degree_hours` | `numeric(5,2)` | True | — | — | — |
| `cooling_degree_hours` | `numeric(5,2)` | True | — | — | — |
| `created_at` | `timestamp without time zone` | True | — | — | `28a4dae0461e17af` |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `meteo_hourly_cooling_degree_hours_not_null` | NOT NULL | `cooling_degree_hours` | — | True | — | `3d68804141dabb22` |
| `meteo_hourly_created_at_not_null` | NOT NULL | `created_at` | — | True | — | `2af743a020ee4a60` |
| `meteo_hourly_datetime_hour_not_null` | NOT NULL | `datetime_hour` | — | True | — | `478aea3e83387f1a` |
| `meteo_hourly_heating_degree_hours_not_null` | NOT NULL | `heating_degree_hours` | — | True | — | `9c440d12ca944761` |
| `meteo_hourly_pkey` | PK | `datetime_hour` | — | True | — | `0c726bf09d822672` |
| `meteo_hourly_temperature_not_null` | NOT NULL | `temperature` | — | True | — | `284515f3c5b4ebd8` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `ix_meteo_hourly_datetime_hour` | `btree` | `datetime_hour` | False | False | True | — |
| `meteo_hourly_pkey` | `btree` | `datetime_hour` | True | True | True | — |

### `monitoring.plynomery_alert_deliveries`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `id` | `integer` | True | — | — | `bd366a963db85271` |
| `event_id` | `integer` | True | — | — | — |
| `rule_id` | `integer` | False | — | — | — |
| `identifikace` | `character varying(250)` | True | — | — | — |
| `event_type` | `character varying(30)` | True | — | — | — |
| `severity` | `character varying(20)` | True | — | — | — |
| `duration_minutes` | `integer` | True | — | — | — |
| `recipient_email` | `character varying(250)` | True | — | — | — |
| `alert_state` | `character varying(20)` | True | — | — | — |
| `summary_group_key` | `character varying(100)` | False | — | — | — |
| `status` | `character varying(20)` | True | — | — | `41d1536a4094d362` |
| `error_message` | `text` | False | — | — | — |
| `created_at` | `timestamp without time zone` | True | — | — | `28a4dae0461e17af` |
| `sent_at` | `timestamp without time zone` | False | — | — | — |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `ck_plynomery_alert_delivery_state_valid` | CHECK | `alert_state` | — | True | — | `da174ea8d5bfc8bc` |
| `ck_plynomery_alert_delivery_status_valid` | CHECK | `status` | — | True | — | `dd34fd270fe97a3c` |
| `plynomery_alert_deliveries_alert_state_not_null` | NOT NULL | `alert_state` | — | True | — | `76d732ce5a51752f` |
| `plynomery_alert_deliveries_created_at_not_null` | NOT NULL | `created_at` | — | True | — | `2af743a020ee4a60` |
| `plynomery_alert_deliveries_duration_minutes_not_null` | NOT NULL | `duration_minutes` | — | True | — | `71e74e424f076915` |
| `plynomery_alert_deliveries_event_id_fkey` | FK | `event_id` | `monitoring.plynomery_anomaly_events(id)` | True | DELETE CASCADE; UPDATE NO ACTION | `b6c0ca9cb9bd935b` |
| `plynomery_alert_deliveries_event_id_not_null` | NOT NULL | `event_id` | — | True | — | `515dd705842c1f73` |
| `plynomery_alert_deliveries_event_type_not_null` | NOT NULL | `event_type` | — | True | — | `73e5d6b3bc3ae11a` |
| `plynomery_alert_deliveries_id_not_null` | NOT NULL | `id` | — | True | — | `6d7506d8233cbea9` |
| `plynomery_alert_deliveries_identifikace_not_null` | NOT NULL | `identifikace` | — | True | — | `9790c65f6a970a78` |
| `plynomery_alert_deliveries_pkey` | PK | `id` | — | True | — | `8c8464f42472e42e` |
| `plynomery_alert_deliveries_recipient_email_not_null` | NOT NULL | `recipient_email` | — | True | — | `9a6d9806f60dd6fc` |
| `plynomery_alert_deliveries_rule_id_fkey` | FK | `rule_id` | `monitoring.plynomery_alert_rules(id)` | True | DELETE SET NULL; UPDATE NO ACTION | `c35eba1c37aae86a` |
| `plynomery_alert_deliveries_severity_not_null` | NOT NULL | `severity` | — | True | — | `ca336ff2da487c6e` |
| `plynomery_alert_deliveries_status_not_null` | NOT NULL | `status` | — | True | — | `777d325c7cfc2c75` |
| `uq_plynomery_alert_delivery_event_rule_state_recipient` | UNIQUE | `event_id, rule_id, alert_state, recipient_email` | — | True | — | `06e533a05abacaa5` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `ix_plynomery_alert_delivery_recipient_created` | `btree` | `recipient_email, created_at` | False | False | True | — |
| `ix_plynomery_alert_delivery_status` | `btree` | `status` | False | False | True | — |
| `plynomery_alert_deliveries_pkey` | `btree` | `id` | True | True | True | — |
| `uq_plynomery_alert_delivery_event_rule_state_recipient` | `btree` | `event_id, rule_id, alert_state, recipient_email` | True | False | True | — |

Triggery včetně interních FK triggerů:

| Název | Čas | Událost | Úroveň | Režim | Interní | Funkce | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `RI_ConstraintTrigger_c_67061` | AFTER | INSERT | ROW | `O` | True | `pg_catalog.RI_FKey_check_ins()` | `974ac201f3fa805e` |
| `RI_ConstraintTrigger_c_67062` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_check_upd()` | `7a6ac3701cf14ec9` |
| `RI_ConstraintTrigger_c_67066` | AFTER | INSERT | ROW | `O` | True | `pg_catalog.RI_FKey_check_ins()` | `4f875164dde2bfbb` |
| `RI_ConstraintTrigger_c_67067` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_check_upd()` | `61f904a4724f9709` |

### `monitoring.plynomery_alert_rules`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `id` | `integer` | True | — | — | `c06853efb8fe653f` |
| `rule_name` | `character varying(150)` | True | — | — | — |
| `identifikace` | `character varying(250)` | False | — | — | — |
| `event_type` | `character varying(30)` | False | — | — | — |
| `severity_min` | `character varying(20)` | True | — | — | `c577bf7702e6fae3` |
| `min_duration_minutes` | `integer` | True | — | — | `2abaca4911e68fa9` |
| `send_on` | `character varying(10)` | True | — | — | `e69dd045595636da` |
| `recipient_email` | `character varying(250)` | True | — | — | — |
| `enabled` | `boolean` | True | — | — | `b5bea41b6c623f7c` |
| `note` | `text` | False | — | — | — |
| `created_by` | `character varying(100)` | False | — | — | — |
| `updated_by` | `character varying(100)` | False | — | — | — |
| `created_at` | `timestamp without time zone` | True | — | — | `28a4dae0461e17af` |
| `updated_at` | `timestamp without time zone` | True | — | — | `28a4dae0461e17af` |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `ck_plynomery_alert_rule_event_type_valid` | CHECK | `event_type` | — | True | — | `a5eecb2d67837948` |
| `ck_plynomery_alert_rule_min_duration_non_negative` | CHECK | `min_duration_minutes` | — | True | — | `45a6624769ed917e` |
| `ck_plynomery_alert_rule_send_on_valid` | CHECK | `send_on` | — | True | — | `d2b0c718ee170476` |
| `ck_plynomery_alert_rule_severity_min_valid` | CHECK | `severity_min` | — | True | — | `b5173f4f464b0200` |
| `plynomery_alert_rules_created_at_not_null` | NOT NULL | `created_at` | — | True | — | `2af743a020ee4a60` |
| `plynomery_alert_rules_enabled_not_null` | NOT NULL | `enabled` | — | True | — | `e0d709bf40387214` |
| `plynomery_alert_rules_id_not_null` | NOT NULL | `id` | — | True | — | `6d7506d8233cbea9` |
| `plynomery_alert_rules_min_duration_minutes_not_null` | NOT NULL | `min_duration_minutes` | — | True | — | `9f03b6fe8ded696e` |
| `plynomery_alert_rules_pkey` | PK | `id` | — | True | — | `8c8464f42472e42e` |
| `plynomery_alert_rules_recipient_email_not_null` | NOT NULL | `recipient_email` | — | True | — | `9a6d9806f60dd6fc` |
| `plynomery_alert_rules_rule_name_not_null` | NOT NULL | `rule_name` | — | True | — | `acf2649b5e31cd05` |
| `plynomery_alert_rules_send_on_not_null` | NOT NULL | `send_on` | — | True | — | `380c7b6932e7ffeb` |
| `plynomery_alert_rules_severity_min_not_null` | NOT NULL | `severity_min` | — | True | — | `c46cafa9b4f64f88` |
| `plynomery_alert_rules_updated_at_not_null` | NOT NULL | `updated_at` | — | True | — | `85acee4d0e8f8bc3` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `ix_plynomery_alert_rule_enabled` | `btree` | `enabled` | False | False | True | — |
| `ix_plynomery_alert_rule_ident_event` | `btree` | `identifikace, event_type, enabled` | False | False | True | — |
| `plynomery_alert_rules_pkey` | `btree` | `id` | True | True | True | — |

Triggery včetně interních FK triggerů:

| Název | Čas | Událost | Úroveň | Režim | Interní | Funkce | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `RI_ConstraintTrigger_a_67064` | AFTER | DELETE | ROW | `O` | True | `pg_catalog.RI_FKey_setnull_del()` | `fe3c937799d292cf` |
| `RI_ConstraintTrigger_a_67065` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_noaction_upd()` | `bf82cf2b7cc5c2c1` |
| `RI_ConstraintTrigger_a_67914` | AFTER | DELETE | ROW | `O` | True | `pg_catalog.RI_FKey_setnull_del()` | `f11cf0c16bce8ee1` |
| `RI_ConstraintTrigger_a_67915` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_noaction_upd()` | `967aebb2ac25b37f` |

### `monitoring.plynomery_anomaly_events`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `id` | `integer` | True | — | — | `d4e5a5ff399ceeed` |
| `identifikace` | `character varying(250)` | True | — | — | — |
| `event_type` | `character varying(30)` | True | — | — | — |
| `model_version` | `integer` | True | — | — | — |
| `start_time` | `timestamp without time zone` | True | — | — | — |
| `end_time` | `timestamp without time zone` | False | — | — | — |
| `duration_minutes` | `integer` | True | — | — | — |
| `max_z_score` | `double precision` | True | — | — | — |
| `avg_z_score` | `double precision` | True | — | — | — |
| `total_deviation` | `double precision` | True | — | — | — |
| `severity` | `character varying(20)` | True | — | — | — |
| `is_active` | `boolean` | True | — | — | `b5bea41b6c623f7c` |
| `resolved` | `boolean` | True | — | — | `fcbcf165908dd18a` |
| `resolved_at` | `timestamp without time zone` | False | — | — | — |
| `last_score_time` | `timestamp without time zone` | True | — | — | — |
| `created_at` | `timestamp without time zone` | True | — | — | `28a4dae0461e17af` |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `ck_plynomery_event_type_valid` | CHECK | `event_type` | — | True | — | `82eeb20126bcef6b` |
| `plynomery_anomaly_events_avg_z_score_not_null` | NOT NULL | `avg_z_score` | — | True | — | `6dfe7e5a6196a88d` |
| `plynomery_anomaly_events_created_at_not_null` | NOT NULL | `created_at` | — | True | — | `2af743a020ee4a60` |
| `plynomery_anomaly_events_duration_minutes_not_null` | NOT NULL | `duration_minutes` | — | True | — | `71e74e424f076915` |
| `plynomery_anomaly_events_event_type_not_null` | NOT NULL | `event_type` | — | True | — | `73e5d6b3bc3ae11a` |
| `plynomery_anomaly_events_id_not_null` | NOT NULL | `id` | — | True | — | `6d7506d8233cbea9` |
| `plynomery_anomaly_events_identifikace_not_null` | NOT NULL | `identifikace` | — | True | — | `9790c65f6a970a78` |
| `plynomery_anomaly_events_is_active_not_null` | NOT NULL | `is_active` | — | True | — | `807261921966d6a8` |
| `plynomery_anomaly_events_last_score_time_not_null` | NOT NULL | `last_score_time` | — | True | — | `82cf5a0cb3fcdedd` |
| `plynomery_anomaly_events_max_z_score_not_null` | NOT NULL | `max_z_score` | — | True | — | `0ed41e65dbcb4526` |
| `plynomery_anomaly_events_model_version_not_null` | NOT NULL | `model_version` | — | True | — | `7d73c393191b4b7f` |
| `plynomery_anomaly_events_pkey` | PK | `id` | — | True | — | `8c8464f42472e42e` |
| `plynomery_anomaly_events_resolved_not_null` | NOT NULL | `resolved` | — | True | — | `5da1f0176e9419d5` |
| `plynomery_anomaly_events_severity_not_null` | NOT NULL | `severity` | — | True | — | `ca336ff2da487c6e` |
| `plynomery_anomaly_events_start_time_not_null` | NOT NULL | `start_time` | — | True | — | `26a0d9cd6c2754b6` |
| `plynomery_anomaly_events_total_deviation_not_null` | NOT NULL | `total_deviation` | — | True | — | `1ffb6a822e161c08` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `ix_plynomery_event_lookup` | `btree` | `identifikace, event_type, model_version` | False | False | True | — |
| `plynomery_anomaly_events_pkey` | `btree` | `id` | True | True | True | — |
| `uq_plynomery_event_active_true` | `btree` | `identifikace, event_type, model_version` | True | False | True | `1f7c2dacb8983c63` |

Triggery včetně interních FK triggerů:

| Název | Čas | Událost | Úroveň | Režim | Interní | Funkce | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `RI_ConstraintTrigger_a_67059` | AFTER | DELETE | ROW | `O` | True | `pg_catalog.RI_FKey_cascade_del()` | `e453e9ec0355c240` |
| `RI_ConstraintTrigger_a_67060` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_noaction_upd()` | `ef9ce1b6aceb52fa` |

### `monitoring.plynomery_anomaly_profiles`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `id` | `integer` | True | — | — | `5ada8b984ce9b23e` |
| `identifikace` | `character varying(250)` | True | — | — | — |
| `interval_minutes` | `integer` | True | — | — | — |
| `day_of_week` | `integer` | True | — | — | — |
| `slot` | `integer` | True | — | — | — |
| `median` | `double precision` | True | — | — | — |
| `mean` | `double precision` | True | — | — | — |
| `p10` | `double precision` | True | — | — | — |
| `p90` | `double precision` | True | — | — | — |
| `std` | `double precision` | True | — | — | — |
| `model_version` | `integer` | True | — | — | — |
| `created_at` | `timestamp without time zone` | True | — | — | `28a4dae0461e17af` |
| `sample_size` | `integer` | True | — | — | — |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `plynomery_anomaly_profiles_created_at_not_null` | NOT NULL | `created_at` | — | True | — | `2af743a020ee4a60` |
| `plynomery_anomaly_profiles_day_of_week_not_null` | NOT NULL | `day_of_week` | — | True | — | `dffe59a4bb6f4324` |
| `plynomery_anomaly_profiles_id_not_null` | NOT NULL | `id` | — | True | — | `6d7506d8233cbea9` |
| `plynomery_anomaly_profiles_identifikace_not_null` | NOT NULL | `identifikace` | — | True | — | `9790c65f6a970a78` |
| `plynomery_anomaly_profiles_interval_minutes_not_null` | NOT NULL | `interval_minutes` | — | True | — | `0b48c83589c51d38` |
| `plynomery_anomaly_profiles_mean_not_null` | NOT NULL | `mean` | — | True | — | `cd3fd9460e247282` |
| `plynomery_anomaly_profiles_median_not_null` | NOT NULL | `median` | — | True | — | `f0bbb68e3d0b3ede` |
| `plynomery_anomaly_profiles_model_version_not_null` | NOT NULL | `model_version` | — | True | — | `7d73c393191b4b7f` |
| `plynomery_anomaly_profiles_p10_not_null` | NOT NULL | `p10` | — | True | — | `18c1f585591dc409` |
| `plynomery_anomaly_profiles_p90_not_null` | NOT NULL | `p90` | — | True | — | `c835b6f0d373ff87` |
| `plynomery_anomaly_profiles_pkey` | PK | `id` | — | True | — | `8c8464f42472e42e` |
| `plynomery_anomaly_profiles_sample_size_not_null` | NOT NULL | `sample_size` | — | True | — | `a361a67648204f69` |
| `plynomery_anomaly_profiles_slot_not_null` | NOT NULL | `slot` | — | True | — | `916594a05090d05a` |
| `plynomery_anomaly_profiles_std_not_null` | NOT NULL | `std` | — | True | — | `e32cc2ab3af2b3b4` |
| `uq_plynomery_profile_key` | UNIQUE | `identifikace, interval_minutes, day_of_week, slot, model_version` | — | True | — | `9d075cbffe035c8c` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `ix_plynomery_profile_lookup` | `btree` | `identifikace, interval_minutes, day_of_week, slot` | False | False | True | — |
| `plynomery_anomaly_profiles_pkey` | `btree` | `id` | True | True | True | — |
| `uq_plynomery_profile_key` | `btree` | `identifikace, interval_minutes, day_of_week, slot, model_version` | True | False | True | — |

### `monitoring.plynomery_anomaly_scores`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `id` | `integer` | True | — | — | `cbc31699759e7aa2` |
| `measurement_id` | `integer` | True | — | — | — |
| `identifikace` | `character varying(250)` | True | — | — | — |
| `date` | `timestamp without time zone` | True | — | — | — |
| `actual_value` | `double precision` | True | — | — | — |
| `expected_mean` | `double precision` | True | — | — | — |
| `expected_std` | `double precision` | True | — | — | — |
| `expected_median` | `double precision` | True | — | — | — |
| `expected_p10` | `double precision` | True | — | — | — |
| `expected_p90` | `double precision` | True | — | — | — |
| `deviation` | `double precision` | True | — | — | — |
| `z_score` | `double precision` | True | — | — | — |
| `is_anomaly` | `boolean` | True | — | — | — |
| `severity` | `character varying(20)` | False | — | — | — |
| `model_version` | `integer` | True | — | — | — |
| `created_at` | `timestamp without time zone` | True | — | — | `28a4dae0461e17af` |
| `processed` | `boolean` | True | — | — | `fcbcf165908dd18a` |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `plynomery_anomaly_scores_actual_value_not_null` | NOT NULL | `actual_value` | — | True | — | `17e36a81c2beb8b4` |
| `plynomery_anomaly_scores_created_at_not_null` | NOT NULL | `created_at` | — | True | — | `2af743a020ee4a60` |
| `plynomery_anomaly_scores_date_not_null` | NOT NULL | `date` | — | True | — | `4bf4db2f2298b301` |
| `plynomery_anomaly_scores_deviation_not_null` | NOT NULL | `deviation` | — | True | — | `72f0098ce903dbf9` |
| `plynomery_anomaly_scores_expected_mean_not_null` | NOT NULL | `expected_mean` | — | True | — | `2290f3acf7050f96` |
| `plynomery_anomaly_scores_expected_median_not_null` | NOT NULL | `expected_median` | — | True | — | `61b0b4803142aece` |
| `plynomery_anomaly_scores_expected_p10_not_null` | NOT NULL | `expected_p10` | — | True | — | `23e6f38c57b2dbee` |
| `plynomery_anomaly_scores_expected_p90_not_null` | NOT NULL | `expected_p90` | — | True | — | `7ab145dc89e12298` |
| `plynomery_anomaly_scores_expected_std_not_null` | NOT NULL | `expected_std` | — | True | — | `060ebc7b996caff8` |
| `plynomery_anomaly_scores_id_not_null` | NOT NULL | `id` | — | True | — | `6d7506d8233cbea9` |
| `plynomery_anomaly_scores_identifikace_not_null` | NOT NULL | `identifikace` | — | True | — | `9790c65f6a970a78` |
| `plynomery_anomaly_scores_is_anomaly_not_null` | NOT NULL | `is_anomaly` | — | True | — | `941fa98f6ff5d8b9` |
| `plynomery_anomaly_scores_measurement_id_fkey` | FK | `measurement_id` | `monitoring.Mereni_plynomery_vse(id)` | True | DELETE CASCADE; UPDATE NO ACTION | `051d28f245f675d0` |
| `plynomery_anomaly_scores_measurement_id_not_null` | NOT NULL | `measurement_id` | — | True | — | `4ce24fb96de0d103` |
| `plynomery_anomaly_scores_model_version_not_null` | NOT NULL | `model_version` | — | True | — | `7d73c393191b4b7f` |
| `plynomery_anomaly_scores_pkey` | PK | `id` | — | True | — | `8c8464f42472e42e` |
| `plynomery_anomaly_scores_processed_not_null` | NOT NULL | `processed` | — | True | — | `0df10ad82f8bb632` |
| `plynomery_anomaly_scores_z_score_not_null` | NOT NULL | `z_score` | — | True | — | `9f29ae1e99e86c6a` |
| `uq_plynomery_score_measurement_model` | UNIQUE | `measurement_id, model_version` | — | True | — | `c582fc898618541e` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `ix_plynomery_score_ident_date` | `btree` | `identifikace, date` | False | False | True | — |
| `ix_plynomery_score_is_anomaly` | `btree` | `is_anomaly` | False | False | True | — |
| `ix_plynomery_score_processed` | `btree` | `processed` | False | False | True | — |
| `plynomery_anomaly_scores_pkey` | `btree` | `id` | True | True | True | — |
| `uq_plynomery_score_measurement_model` | `btree` | `measurement_id, model_version` | True | False | True | — |

Triggery včetně interních FK triggerů:

| Název | Čas | Událost | Úroveň | Režim | Interní | Funkce | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `RI_ConstraintTrigger_c_66928` | AFTER | INSERT | ROW | `O` | True | `pg_catalog.RI_FKey_check_ins()` | `649c41105591fe36` |
| `RI_ConstraintTrigger_c_66929` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_check_upd()` | `e2f6fef1bfd7904a` |

### `monitoring.plynomery_event_engine_state`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `id` | `integer` | True | — | — | `042a366672d29f66` |
| `model_version` | `integer` | True | — | — | — |
| `last_score_id` | `integer` | True | — | — | — |
| `updated_at` | `timestamp without time zone` | True | — | — | `28a4dae0461e17af` |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `plynomery_event_engine_state_id_not_null` | NOT NULL | `id` | — | True | — | `6d7506d8233cbea9` |
| `plynomery_event_engine_state_last_score_id_not_null` | NOT NULL | `last_score_id` | — | True | — | `7bb6ab267a2808ba` |
| `plynomery_event_engine_state_model_version_key` | UNIQUE | `model_version` | — | True | — | `b99ff34f255f6625` |
| `plynomery_event_engine_state_model_version_not_null` | NOT NULL | `model_version` | — | True | — | `7d73c393191b4b7f` |
| `plynomery_event_engine_state_pkey` | PK | `id` | — | True | — | `8c8464f42472e42e` |
| `plynomery_event_engine_state_updated_at_not_null` | NOT NULL | `updated_at` | — | True | — | `85acee4d0e8f8bc3` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `plynomery_event_engine_state_model_version_key` | `btree` | `model_version` | True | False | True | — |
| `plynomery_event_engine_state_pkey` | `btree` | `id` | True | True | True | — |

### `monitoring.plynomery_event_state`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `id` | `integer` | True | — | — | `97ef09c7dc38aac6` |
| `identifikace` | `character varying(250)` | True | — | — | — |
| `event_type` | `character varying(30)` | True | — | — | — |
| `model_version` | `integer` | True | — | — | — |
| `consecutive_count` | `integer` | True | — | — | — |
| `accumulator` | `double precision` | True | — | — | — |
| `is_event_active` | `boolean` | True | — | — | — |
| `event_start_time` | `timestamp without time zone` | False | — | — | — |
| `last_score_time` | `timestamp without time zone` | True | — | — | — |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `plynomery_event_state_accumulator_not_null` | NOT NULL | `accumulator` | — | True | — | `6991080cb20cd363` |
| `plynomery_event_state_consecutive_count_not_null` | NOT NULL | `consecutive_count` | — | True | — | `b3255f396a82f157` |
| `plynomery_event_state_event_type_not_null` | NOT NULL | `event_type` | — | True | — | `73e5d6b3bc3ae11a` |
| `plynomery_event_state_id_not_null` | NOT NULL | `id` | — | True | — | `6d7506d8233cbea9` |
| `plynomery_event_state_identifikace_not_null` | NOT NULL | `identifikace` | — | True | — | `9790c65f6a970a78` |
| `plynomery_event_state_is_event_active_not_null` | NOT NULL | `is_event_active` | — | True | — | `a56528741d922bd3` |
| `plynomery_event_state_last_score_time_not_null` | NOT NULL | `last_score_time` | — | True | — | `82cf5a0cb3fcdedd` |
| `plynomery_event_state_model_version_not_null` | NOT NULL | `model_version` | — | True | — | `7d73c393191b4b7f` |
| `plynomery_event_state_pkey` | PK | `id` | — | True | — | `8c8464f42472e42e` |
| `uq_plynomery_event_state_unique` | UNIQUE | `identifikace, event_type, model_version` | — | True | — | `cc7506f543a6700a` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `ix_plynomery_event_state_lookup` | `btree` | `identifikace, event_type, model_version` | False | False | True | — |
| `plynomery_event_state_pkey` | `btree` | `id` | True | True | True | — |
| `uq_plynomery_event_state_unique` | `btree` | `identifikace, event_type, model_version` | True | False | True | — |

### `monitoring.plynomery_expected_zero`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `identifikace` | `character varying(250)` | True | — | — | — |
| `updated_by` | `character varying(150)` | False | — | — | — |
| `created_at` | `timestamp without time zone` | True | — | — | `28a4dae0461e17af` |
| `updated_at` | `timestamp without time zone` | True | — | — | `28a4dae0461e17af` |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `plynomery_expected_zero_created_at_not_null` | NOT NULL | `created_at` | — | True | — | `2af743a020ee4a60` |
| `plynomery_expected_zero_identifikace_not_null` | NOT NULL | `identifikace` | — | True | — | `9790c65f6a970a78` |
| `plynomery_expected_zero_pkey` | PK | `identifikace` | — | True | — | `e88e07fae847a8f8` |
| `plynomery_expected_zero_updated_at_not_null` | NOT NULL | `updated_at` | — | True | — | `85acee4d0e8f8bc3` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `plynomery_expected_zero_pkey` | `btree` | `identifikace` | True | True | True | — |

### `monitoring.plynomery_fakturacni_odecty`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `id` | `integer` | True | — | — | `00d4a9f42e82867b` |
| `identifikace` | `character varying(250)` | True | — | — | — |
| `period_start` | `timestamp without time zone` | True | — | — | — |
| `period_end` | `timestamp without time zone` | True | — | — | — |
| `reading_at` | `timestamp without time zone` | True | — | — | — |
| `objem` | `double precision` | True | — | — | — |
| `source` | `character varying(40)` | True | — | — | `9e541ca62228997d` |
| `entered_by` | `character varying(250)` | False | — | — | — |
| `note` | `text` | False | — | — | — |
| `created_at` | `timestamp without time zone` | True | — | — | `28a4dae0461e17af` |
| `updated_at` | `timestamp without time zone` | True | — | — | `28a4dae0461e17af` |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `ck_plynomery_fakturacni_odecty_objem_non_negative` | CHECK | `objem` | — | True | — | `083293758466b84c` |
| `ck_plynomery_fakturacni_odecty_period_order` | CHECK | `period_end, period_start` | — | True | — | `ceed1cf27ea5377f` |
| `plynomery_fakturacni_odecty_created_at_not_null` | NOT NULL | `created_at` | — | True | — | `2af743a020ee4a60` |
| `plynomery_fakturacni_odecty_id_not_null` | NOT NULL | `id` | — | True | — | `6d7506d8233cbea9` |
| `plynomery_fakturacni_odecty_identifikace_not_null` | NOT NULL | `identifikace` | — | True | — | `9790c65f6a970a78` |
| `plynomery_fakturacni_odecty_objem_not_null` | NOT NULL | `objem` | — | True | — | `c3a6dee0184ef298` |
| `plynomery_fakturacni_odecty_period_end_not_null` | NOT NULL | `period_end` | — | True | — | `b7f624f33ffbc7a3` |
| `plynomery_fakturacni_odecty_period_start_not_null` | NOT NULL | `period_start` | — | True | — | `c172caaace47aef9` |
| `plynomery_fakturacni_odecty_pkey` | PK | `id` | — | True | — | `8c8464f42472e42e` |
| `plynomery_fakturacni_odecty_reading_at_not_null` | NOT NULL | `reading_at` | — | True | — | `3b08166facab73e1` |
| `plynomery_fakturacni_odecty_source_not_null` | NOT NULL | `source` | — | True | — | `28984f0141f65d08` |
| `plynomery_fakturacni_odecty_updated_at_not_null` | NOT NULL | `updated_at` | — | True | — | `85acee4d0e8f8bc3` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `ix_plynomery_fakturacni_odecty_ident_period_end` | `btree` | `identifikace, period_end` | False | False | True | — |
| `plynomery_fakturacni_odecty_pkey` | `btree` | `id` | True | True | True | — |

### `monitoring.plynomery_gap_terminal_delta_repair_audit`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `repair_batch` | `timestamp without time zone` | True | — | — | — |
| `row_id` | `integer` | True | — | — | — |
| `identifikace` | `character varying(250)` | True | — | — | — |
| `zdroj` | `character varying(20)` | True | — | — | — |
| `date` | `timestamp without time zone` | True | — | — | — |
| `prev_row_id` | `integer` | False | — | — | — |
| `prev_date` | `timestamp without time zone` | False | — | — | — |
| `prev_objem` | `double precision` | False | — | — | — |
| `current_objem` | `double precision` | True | — | — | — |
| `old_delta` | `double precision` | False | — | — | — |
| `new_delta` | `double precision` | True | — | — | — |
| `old_nocni_odber` | `boolean` | True | — | — | — |
| `new_nocni_odber` | `boolean` | True | — | — | — |
| `created_at` | `timestamp without time zone` | True | — | — | `28a4dae0461e17af` |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `plynomery_gap_terminal_delta_repair_au_new_nocni_odber_not_null` | NOT NULL | `new_nocni_odber` | — | True | — | `29549931bc6dcc03` |
| `plynomery_gap_terminal_delta_repair_au_old_nocni_odber_not_null` | NOT NULL | `old_nocni_odber` | — | True | — | `4b23b8adfd4b245e` |
| `plynomery_gap_terminal_delta_repair_audi_current_objem_not_null` | NOT NULL | `current_objem` | — | True | — | `21fe6fc05d92445d` |
| `plynomery_gap_terminal_delta_repair_audit_created_at_not_null` | NOT NULL | `created_at` | — | True | — | `2af743a020ee4a60` |
| `plynomery_gap_terminal_delta_repair_audit_date_not_null` | NOT NULL | `date` | — | True | — | `4bf4db2f2298b301` |
| `plynomery_gap_terminal_delta_repair_audit_identifikace_not_null` | NOT NULL | `identifikace` | — | True | — | `9790c65f6a970a78` |
| `plynomery_gap_terminal_delta_repair_audit_new_delta_not_null` | NOT NULL | `new_delta` | — | True | — | `7a6375768bc20e44` |
| `plynomery_gap_terminal_delta_repair_audit_pkey` | PK | `repair_batch, row_id` | — | True | — | `ed5ec04baae70ed7` |
| `plynomery_gap_terminal_delta_repair_audit_repair_batch_not_null` | NOT NULL | `repair_batch` | — | True | — | `c01d57d30fc1c5d0` |
| `plynomery_gap_terminal_delta_repair_audit_row_id_not_null` | NOT NULL | `row_id` | — | True | — | `26a6b46f93761399` |
| `plynomery_gap_terminal_delta_repair_audit_zdroj_not_null` | NOT NULL | `zdroj` | — | True | — | `aa63d2cc4f1b3d11` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `plynomery_gap_terminal_delta_repair_audit_pkey` | `btree` | `repair_batch, row_id` | True | True | True | — |

### `monitoring.plynomery_model_selection_candidates`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `id` | `integer` | True | — | — | `e725cf6e89eebfde` |
| `selection_run_id` | `integer` | True | — | — | — |
| `model_version` | `integer` | True | — | — | — |
| `model_name` | `character varying(100)` | True | — | — | — |
| `validation_total_count` | `integer` | True | — | — | — |
| `matched_validation_count` | `integer` | True | — | — | — |
| `coverage` | `double precision` | True | — | — | — |
| `mae` | `double precision` | False | — | — | — |
| `rmse` | `double precision` | False | — | — | — |
| `bias` | `double precision` | False | — | — | — |
| `profile_count` | `integer` | True | — | — | `5feceb66ffc86f38` |
| `selected` | `boolean` | True | — | — | `fcbcf165908dd18a` |
| `created_at` | `timestamp without time zone` | True | — | — | `28a4dae0461e17af` |
| `model_key` | `character varying(80)` | False | — | — | — |
| `training_window_months` | `integer` | False | — | — | — |
| `validation_window_months` | `integer` | False | — | — | — |
| `selection_enabled` | `boolean` | True | — | — | `b5bea41b6c623f7c` |
| `rolling_backtest_fold_count` | `integer` | True | — | — | `5feceb66ffc86f38` |
| `rolling_validation_total_count` | `integer` | False | — | — | — |
| `rolling_matched_validation_count` | `integer` | False | — | — | — |
| `rolling_coverage` | `double precision` | False | — | — | — |
| `rolling_mae` | `double precision` | False | — | — | — |
| `rolling_rmse` | `double precision` | False | — | — | — |
| `rolling_bias` | `double precision` | False | — | — | — |
| `rolling_wape` | `double precision` | False | — | — | — |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `plynomery_model_selection_c_rolling_backtest_fold_coun_not_null` | NOT NULL | `rolling_backtest_fold_count` | — | True | — | `0999dd3f097e8435` |
| `plynomery_model_selection_can_matched_validation_count_not_null` | NOT NULL | `matched_validation_count` | — | True | — | `499222465466df36` |
| `plynomery_model_selection_candi_validation_total_count_not_null` | NOT NULL | `validation_total_count` | — | True | — | `6e78749b899a1756` |
| `plynomery_model_selection_candidates_coverage_not_null` | NOT NULL | `coverage` | — | True | — | `d9a07e05c288e47d` |
| `plynomery_model_selection_candidates_created_at_not_null` | NOT NULL | `created_at` | — | True | — | `2af743a020ee4a60` |
| `plynomery_model_selection_candidates_id_not_null` | NOT NULL | `id` | — | True | — | `6d7506d8233cbea9` |
| `plynomery_model_selection_candidates_model_name_not_null` | NOT NULL | `model_name` | — | True | — | `93c2e00c34e1be41` |
| `plynomery_model_selection_candidates_model_version_not_null` | NOT NULL | `model_version` | — | True | — | `7d73c393191b4b7f` |
| `plynomery_model_selection_candidates_pkey` | PK | `id` | — | True | — | `8c8464f42472e42e` |
| `plynomery_model_selection_candidates_profile_count_not_null` | NOT NULL | `profile_count` | — | True | — | `ed0bea8009a3db24` |
| `plynomery_model_selection_candidates_selected_not_null` | NOT NULL | `selected` | — | True | — | `6fefce6b9889b5cb` |
| `plynomery_model_selection_candidates_selection_enabled_not_null` | NOT NULL | `selection_enabled` | — | True | — | `d83033db409bb41f` |
| `plynomery_model_selection_candidates_selection_run_id_fkey` | FK | `selection_run_id` | `monitoring.plynomery_model_selection_runs(id)` | True | DELETE CASCADE; UPDATE NO ACTION | `bdc2c2972c599940` |
| `plynomery_model_selection_candidates_selection_run_id_not_null` | NOT NULL | `selection_run_id` | — | True | — | `8278edae1d2341fa` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `ix_plynomery_model_selection_candidates_run` | `btree` | `selection_run_id` | False | False | True | — |
| `ix_plynomery_model_selection_candidates_selected` | `btree` | `selected` | False | False | True | — |
| `plynomery_model_selection_candidates_pkey` | `btree` | `id` | True | True | True | — |
| `uq_plynomery_model_selection_candidate_run_version` | `btree` | `selection_run_id, model_version` | True | False | True | — |

Triggery včetně interních FK triggerů:

| Název | Čas | Událost | Úroveň | Režim | Interní | Funkce | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `RI_ConstraintTrigger_c_74252` | AFTER | INSERT | ROW | `O` | True | `pg_catalog.RI_FKey_check_ins()` | `c3950184b03b5d3f` |
| `RI_ConstraintTrigger_c_74253` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_check_upd()` | `5ccecda84ddc136a` |

### `monitoring.plynomery_model_selection_runs`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `id` | `integer` | True | — | — | `02ac1b7a7af586f7` |
| `train_start` | `timestamp without time zone` | True | — | — | — |
| `train_end` | `timestamp without time zone` | True | — | — | — |
| `validation_start` | `timestamp without time zone` | True | — | — | — |
| `validation_end` | `timestamp without time zone` | True | — | — | — |
| `deploy_start` | `timestamp without time zone` | True | — | — | — |
| `deploy_end` | `timestamp without time zone` | True | — | — | — |
| `selected_model_version` | `integer` | True | — | — | — |
| `selected_model_name` | `character varying(100)` | True | — | — | — |
| `created_at` | `timestamp without time zone` | True | — | — | `28a4dae0461e17af` |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `plynomery_model_selection_runs_created_at_not_null` | NOT NULL | `created_at` | — | True | — | `2af743a020ee4a60` |
| `plynomery_model_selection_runs_deploy_end_not_null` | NOT NULL | `deploy_end` | — | True | — | `95d8c629503d7394` |
| `plynomery_model_selection_runs_deploy_start_not_null` | NOT NULL | `deploy_start` | — | True | — | `7182a62d02c7ce41` |
| `plynomery_model_selection_runs_id_not_null` | NOT NULL | `id` | — | True | — | `6d7506d8233cbea9` |
| `plynomery_model_selection_runs_pkey` | PK | `id` | — | True | — | `8c8464f42472e42e` |
| `plynomery_model_selection_runs_selected_model_name_not_null` | NOT NULL | `selected_model_name` | — | True | — | `5d14b1913b7ce9dd` |
| `plynomery_model_selection_runs_selected_model_version_not_null` | NOT NULL | `selected_model_version` | — | True | — | `f614b9917531766c` |
| `plynomery_model_selection_runs_train_end_not_null` | NOT NULL | `train_end` | — | True | — | `92632de8a43bfb9b` |
| `plynomery_model_selection_runs_train_start_not_null` | NOT NULL | `train_start` | — | True | — | `54f052f89a930255` |
| `plynomery_model_selection_runs_validation_end_not_null` | NOT NULL | `validation_end` | — | True | — | `2dd8bdfc4addbd48` |
| `plynomery_model_selection_runs_validation_start_not_null` | NOT NULL | `validation_start` | — | True | — | `1a49e4a8b45d1159` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `ix_plynomery_model_selection_runs_created` | `btree` | `created_at` | False | False | True | — |
| `plynomery_model_selection_runs_pkey` | `btree` | `id` | True | True | True | — |

Triggery včetně interních FK triggerů:

| Název | Čas | Událost | Úroveň | Režim | Interní | Funkce | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `RI_ConstraintTrigger_a_74250` | AFTER | DELETE | ROW | `O` | True | `pg_catalog.RI_FKey_cascade_del()` | `735994dd86305a99` |
| `RI_ConstraintTrigger_a_74251` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_noaction_upd()` | `2c3abe3932733343` |

### `monitoring.plynomery_outlier_email_deliveries`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `id` | `integer` | True | — | — | `fe65f93fae825944` |
| `review_id` | `integer` | True | — | — | — |
| `rule_id` | `integer` | False | — | — | — |
| `identifikace` | `character varying(250)` | True | — | — | — |
| `review_date` | `timestamp without time zone` | True | — | — | — |
| `zdroj` | `character varying(20)` | True | — | — | — |
| `severity` | `character varying(20)` | True | — | — | — |
| `detection_kind` | `character varying(20)` | True | — | — | — |
| `recipient_email` | `character varying(250)` | True | — | — | — |
| `summary_group_key` | `character varying(100)` | False | — | — | — |
| `status` | `character varying(20)` | True | — | — | `41d1536a4094d362` |
| `error_message` | `text` | False | — | — | — |
| `created_at` | `timestamp without time zone` | True | — | — | `28a4dae0461e17af` |
| `sent_at` | `timestamp without time zone` | False | — | — | — |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `ck_plynomery_outlier_email_delivery_status_valid` | CHECK | `status` | — | True | — | `dd34fd270fe97a3c` |
| `plynomery_outlier_email_deliveries_created_at_not_null` | NOT NULL | `created_at` | — | True | — | `2af743a020ee4a60` |
| `plynomery_outlier_email_deliveries_detection_kind_not_null` | NOT NULL | `detection_kind` | — | True | — | `2a0df71d24133e86` |
| `plynomery_outlier_email_deliveries_id_not_null` | NOT NULL | `id` | — | True | — | `6d7506d8233cbea9` |
| `plynomery_outlier_email_deliveries_identifikace_not_null` | NOT NULL | `identifikace` | — | True | — | `9790c65f6a970a78` |
| `plynomery_outlier_email_deliveries_pkey` | PK | `id` | — | True | — | `8c8464f42472e42e` |
| `plynomery_outlier_email_deliveries_recipient_email_not_null` | NOT NULL | `recipient_email` | — | True | — | `9a6d9806f60dd6fc` |
| `plynomery_outlier_email_deliveries_review_date_not_null` | NOT NULL | `review_date` | — | True | — | `8648c4c5c64deb06` |
| `plynomery_outlier_email_deliveries_review_id_fkey` | FK | `review_id` | `monitoring.plynomery_outlier_reviews(id)` | True | DELETE CASCADE; UPDATE NO ACTION | `9d0d259b18cff4a1` |
| `plynomery_outlier_email_deliveries_review_id_not_null` | NOT NULL | `review_id` | — | True | — | `51c5a6f20fd4f640` |
| `plynomery_outlier_email_deliveries_rule_id_fkey` | FK | `rule_id` | `monitoring.plynomery_alert_rules(id)` | True | DELETE SET NULL; UPDATE NO ACTION | `c35eba1c37aae86a` |
| `plynomery_outlier_email_deliveries_severity_not_null` | NOT NULL | `severity` | — | True | — | `ca336ff2da487c6e` |
| `plynomery_outlier_email_deliveries_status_not_null` | NOT NULL | `status` | — | True | — | `777d325c7cfc2c75` |
| `plynomery_outlier_email_deliveries_zdroj_not_null` | NOT NULL | `zdroj` | — | True | — | `aa63d2cc4f1b3d11` |
| `uq_plynomery_outlier_email_delivery_review_rule_recipient` | UNIQUE | `review_id, rule_id, recipient_email` | — | True | — | `67c8e1a43256e705` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `ix_plynomery_outlier_email_delivery_recipient_created` | `btree` | `recipient_email, created_at` | False | False | True | — |
| `ix_plynomery_outlier_email_delivery_status` | `btree` | `status` | False | False | True | — |
| `plynomery_outlier_email_deliveries_pkey` | `btree` | `id` | True | True | True | — |
| `uq_plynomery_outlier_email_delivery_review_rule_recipient` | `btree` | `review_id, rule_id, recipient_email` | True | False | True | — |

Triggery včetně interních FK triggerů:

| Název | Čas | Událost | Úroveň | Režim | Interní | Funkce | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `RI_ConstraintTrigger_c_67911` | AFTER | INSERT | ROW | `O` | True | `pg_catalog.RI_FKey_check_ins()` | `605666cca6673b3c` |
| `RI_ConstraintTrigger_c_67912` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_check_upd()` | `53cf2473f7c0399e` |
| `RI_ConstraintTrigger_c_67916` | AFTER | INSERT | ROW | `O` | True | `pg_catalog.RI_FKey_check_ins()` | `db265dcf1b85ab03` |
| `RI_ConstraintTrigger_c_67917` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_check_upd()` | `a821b6a929ee4472` |

### `monitoring.plynomery_outlier_reviews`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `id` | `integer` | True | — | — | `84eedd20f072c404` |
| `identifikace` | `character varying(250)` | True | — | — | — |
| `date` | `timestamp without time zone` | True | — | — | — |
| `zdroj` | `character varying(20)` | True | — | — | — |
| `source_recid` | `bigint` | False | — | — | — |
| `seriove_cislo` | `character varying(250)` | True | — | — | — |
| `interval_minutes` | `integer` | True | — | — | — |
| `detection_kind` | `character varying(20)` | True | — | — | — |
| `current_objem` | `double precision` | True | — | — | — |
| `baseline_objem` | `double precision` | False | — | — | — |
| `baseline_date` | `timestamp without time zone` | False | — | — | — |
| `candidate_delta` | `double precision` | True | — | — | — |
| `threshold_delta` | `double precision` | False | — | — | — |
| `sample_size` | `integer` | False | — | — | — |
| `median_delta` | `double precision` | False | — | — | — |
| `p90_delta` | `double precision` | False | — | — | — |
| `p99_delta` | `double precision` | False | — | — | — |
| `std_delta` | `double precision` | False | — | — | — |
| `review_status` | `character varying(30)` | True | — | — | `41d1536a4094d362` |
| `review_note` | `text` | False | — | — | — |
| `reviewed_by` | `character varying(100)` | False | — | — | — |
| `reviewed_at` | `timestamp without time zone` | False | — | — | — |
| `created_at` | `timestamp without time zone` | True | — | — | `28a4dae0461e17af` |
| `next_baseline_objem` | `double precision` | False | — | — | — |
| `next_baseline_date` | `timestamp without time zone` | False | — | — | — |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `ck_plynomery_outlier_review_detection_kind_valid` | CHECK | `detection_kind` | — | True | — | `d7e24539a389401a` |
| `ck_plynomery_outlier_review_status_valid` | CHECK | `review_status` | — | True | — | `6630ca7d53b15028` |
| `plynomery_outlier_reviews_candidate_delta_not_null` | NOT NULL | `candidate_delta` | — | True | — | `ded53df5243ed22f` |
| `plynomery_outlier_reviews_created_at_not_null` | NOT NULL | `created_at` | — | True | — | `2af743a020ee4a60` |
| `plynomery_outlier_reviews_current_objem_not_null` | NOT NULL | `current_objem` | — | True | — | `21fe6fc05d92445d` |
| `plynomery_outlier_reviews_date_not_null` | NOT NULL | `date` | — | True | — | `4bf4db2f2298b301` |
| `plynomery_outlier_reviews_detection_kind_not_null` | NOT NULL | `detection_kind` | — | True | — | `2a0df71d24133e86` |
| `plynomery_outlier_reviews_id_not_null` | NOT NULL | `id` | — | True | — | `6d7506d8233cbea9` |
| `plynomery_outlier_reviews_identifikace_not_null` | NOT NULL | `identifikace` | — | True | — | `9790c65f6a970a78` |
| `plynomery_outlier_reviews_interval_minutes_not_null` | NOT NULL | `interval_minutes` | — | True | — | `0b48c83589c51d38` |
| `plynomery_outlier_reviews_pkey` | PK | `id` | — | True | — | `8c8464f42472e42e` |
| `plynomery_outlier_reviews_review_status_not_null` | NOT NULL | `review_status` | — | True | — | `58db041c3e4fe1f7` |
| `plynomery_outlier_reviews_seriove_cislo_not_null` | NOT NULL | `seriove_cislo` | — | True | — | `7ccc8ed73663d4e5` |
| `plynomery_outlier_reviews_zdroj_not_null` | NOT NULL | `zdroj` | — | True | — | `aa63d2cc4f1b3d11` |
| `uq_plynomery_outlier_review_ident_date_source` | UNIQUE | `identifikace, date, zdroj` | — | True | — | `fa82e5096cd35ef2` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `ix_plynomery_outlier_review_ident_date` | `btree` | `identifikace, date` | False | False | True | — |
| `ix_plynomery_outlier_review_status_date` | `btree` | `review_status, date` | False | False | True | — |
| `plynomery_outlier_reviews_pkey` | `btree` | `id` | True | True | True | — |
| `uq_plynomery_outlier_review_ident_date_source` | `btree` | `identifikace, date, zdroj` | True | False | True | — |

Triggery včetně interních FK triggerů:

| Název | Čas | Událost | Úroveň | Režim | Interní | Funkce | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `RI_ConstraintTrigger_a_67909` | AFTER | DELETE | ROW | `O` | True | `pg_catalog.RI_FKey_cascade_del()` | `84e974a307cd6d05` |
| `RI_ConstraintTrigger_a_67910` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_noaction_upd()` | `f2244f1bdf448952` |

### `monitoring.plynomery_scoring_state`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `model_version` | `integer` | True | — | — | `3d7adbd03241c5c6` |
| `last_measurement_id` | `bigint` | True | — | — | — |
| `updated_at` | `timestamp without time zone` | True | — | — | `28a4dae0461e17af` |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `plynomery_scoring_state_last_measurement_id_not_null` | NOT NULL | `last_measurement_id` | — | True | — | `29c041bc827fc2ac` |
| `plynomery_scoring_state_model_version_not_null` | NOT NULL | `model_version` | — | True | — | `7d73c393191b4b7f` |
| `plynomery_scoring_state_pkey` | PK | `model_version` | — | True | — | `6b86795fd2ce0e26` |
| `plynomery_scoring_state_updated_at_not_null` | NOT NULL | `updated_at` | — | True | — | `85acee4d0e8f8bc3` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `plynomery_scoring_state_pkey` | `btree` | `model_version` | True | True | True | — |

### `monitoring.plynomery_weather_model_profiles`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `id` | `integer` | True | — | — | `e898cc1fd7bfc896` |
| `identifikace` | `character varying(250)` | True | — | — | — |
| `interval_minutes` | `integer` | True | — | — | — |
| `day_of_week` | `integer` | True | — | — | — |
| `slot` | `integer` | True | — | — | — |
| `base_mean` | `double precision` | True | — | — | — |
| `hdd_slope` | `double precision` | True | — | — | — |
| `hdd_24h_mean` | `double precision` | True | — | — | — |
| `residual_mean` | `double precision` | True | — | — | — |
| `residual_median` | `double precision` | True | — | — | — |
| `residual_p10` | `double precision` | True | — | — | — |
| `residual_p90` | `double precision` | True | — | — | — |
| `residual_std` | `double precision` | True | — | — | — |
| `model_version` | `integer` | True | — | — | — |
| `sample_size` | `integer` | True | — | — | — |
| `created_at` | `timestamp without time zone` | True | — | — | `28a4dae0461e17af` |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `plynomery_weather_model_profiles_base_mean_not_null` | NOT NULL | `base_mean` | — | True | — | `91be1b10222f5a5c` |
| `plynomery_weather_model_profiles_created_at_not_null` | NOT NULL | `created_at` | — | True | — | `2af743a020ee4a60` |
| `plynomery_weather_model_profiles_day_of_week_not_null` | NOT NULL | `day_of_week` | — | True | — | `dffe59a4bb6f4324` |
| `plynomery_weather_model_profiles_hdd_24h_mean_not_null` | NOT NULL | `hdd_24h_mean` | — | True | — | `e80934bd78ade59b` |
| `plynomery_weather_model_profiles_hdd_slope_not_null` | NOT NULL | `hdd_slope` | — | True | — | `e0e619063e5d3f20` |
| `plynomery_weather_model_profiles_id_not_null` | NOT NULL | `id` | — | True | — | `6d7506d8233cbea9` |
| `plynomery_weather_model_profiles_identifikace_not_null` | NOT NULL | `identifikace` | — | True | — | `9790c65f6a970a78` |
| `plynomery_weather_model_profiles_interval_minutes_not_null` | NOT NULL | `interval_minutes` | — | True | — | `0b48c83589c51d38` |
| `plynomery_weather_model_profiles_model_version_not_null` | NOT NULL | `model_version` | — | True | — | `7d73c393191b4b7f` |
| `plynomery_weather_model_profiles_pkey` | PK | `id` | — | True | — | `8c8464f42472e42e` |
| `plynomery_weather_model_profiles_residual_mean_not_null` | NOT NULL | `residual_mean` | — | True | — | `211327dcd660ae97` |
| `plynomery_weather_model_profiles_residual_median_not_null` | NOT NULL | `residual_median` | — | True | — | `73d69656f5cae3eb` |
| `plynomery_weather_model_profiles_residual_p10_not_null` | NOT NULL | `residual_p10` | — | True | — | `8e7ab45a83f16944` |
| `plynomery_weather_model_profiles_residual_p90_not_null` | NOT NULL | `residual_p90` | — | True | — | `03698e29fa5ad5f8` |
| `plynomery_weather_model_profiles_residual_std_not_null` | NOT NULL | `residual_std` | — | True | — | `753088dbb1c6b657` |
| `plynomery_weather_model_profiles_sample_size_not_null` | NOT NULL | `sample_size` | — | True | — | `a361a67648204f69` |
| `plynomery_weather_model_profiles_slot_not_null` | NOT NULL | `slot` | — | True | — | `916594a05090d05a` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `ix_plynomery_weather_profile_lookup` | `btree` | `identifikace, interval_minutes, day_of_week, slot` | False | False | True | — |
| `plynomery_weather_model_profiles_pkey` | `btree` | `id` | True | True | True | — |
| `uq_plynomery_weather_profile_key` | `btree` | `identifikace, interval_minutes, day_of_week, slot, model_version` | True | False | True | — |

### `monitoring.prediction_backfill_candidate_metrics`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `id` | `bigint` | True | — | — | `3af270aaedad2cc3` |
| `medium_key` | `character varying(40)` | True | — | — | — |
| `identifier` | `character varying(250)` | True | — | — | — |
| `forecast_period_start` | `timestamp without time zone` | True | — | — | — |
| `forecast_period_end` | `timestamp without time zone` | True | — | — | — |
| `forecast_cadence` | `character varying(20)` | True | — | — | — |
| `forecast_period_label` | `character varying(80)` | False | — | — | — |
| `archive_version` | `integer` | True | — | — | `6b86b273ff34fce1` |
| `archive_run_id` | `character varying(80)` | True | — | — | — |
| `model_version` | `integer` | True | — | — | — |
| `model_key` | `character varying(80)` | True | — | — | — |
| `model_name` | `character varying(150)` | True | — | — | — |
| `selection_enabled` | `boolean` | True | — | — | — |
| `selected` | `boolean` | True | — | — | — |
| `eligible` | `boolean` | True | — | — | — |
| `rank_by_policy` | `integer` | False | — | — | — |
| `fallback_reason` | `character varying(80)` | False | — | — | — |
| `validation_total_count` | `integer` | True | — | — | — |
| `matched_validation_count` | `integer` | True | — | — | — |
| `coverage` | `double precision` | True | — | — | — |
| `mae` | `double precision` | False | — | — | — |
| `rmse` | `double precision` | False | — | — | — |
| `bias` | `double precision` | False | — | — | — |
| `wape` | `double precision` | False | — | — | — |
| `training_window_start` | `timestamp without time zone` | False | — | — | — |
| `training_window_end` | `timestamp without time zone` | False | — | — | — |
| `validation_window_start` | `timestamp without time zone` | False | — | — | — |
| `validation_window_end` | `timestamp without time zone` | False | — | — | — |
| `metadata_json` | `text` | False | — | — | — |
| `created_at` | `timestamp without time zone` | True | — | — | `28a4dae0461e17af` |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `prediction_backfill_candidate_m_validation_total_count_not_null` | NOT NULL | `validation_total_count` | — | True | — | `6e78749b899a1756` |
| `prediction_backfill_candidate_matched_validation_count_not_null` | NOT NULL | `matched_validation_count` | — | True | — | `499222465466df36` |
| `prediction_backfill_candidate_me_forecast_period_start_not_null` | NOT NULL | `forecast_period_start` | — | True | — | `cd40ee56f9c69c7a` |
| `prediction_backfill_candidate_metr_forecast_period_end_not_null` | NOT NULL | `forecast_period_end` | — | True | — | `bc43a46055a04853` |
| `prediction_backfill_candidate_metric_selection_enabled_not_null` | NOT NULL | `selection_enabled` | — | True | — | `d83033db409bb41f` |
| `prediction_backfill_candidate_metrics_archive_run_id_not_null` | NOT NULL | `archive_run_id` | — | True | — | `a48e6800da00db26` |
| `prediction_backfill_candidate_metrics_archive_version_not_null` | NOT NULL | `archive_version` | — | True | — | `4d93bca66ac610e7` |
| `prediction_backfill_candidate_metrics_coverage_not_null` | NOT NULL | `coverage` | — | True | — | `d9a07e05c288e47d` |
| `prediction_backfill_candidate_metrics_created_at_not_null` | NOT NULL | `created_at` | — | True | — | `2af743a020ee4a60` |
| `prediction_backfill_candidate_metrics_eligible_not_null` | NOT NULL | `eligible` | — | True | — | `7ade1d5492ed51c5` |
| `prediction_backfill_candidate_metrics_forecast_cadence_not_null` | NOT NULL | `forecast_cadence` | — | True | — | `a647eb25bfea085b` |
| `prediction_backfill_candidate_metrics_id_not_null` | NOT NULL | `id` | — | True | — | `6d7506d8233cbea9` |
| `prediction_backfill_candidate_metrics_identifier_not_null` | NOT NULL | `identifier` | — | True | — | `cdece6e7f1f76d16` |
| `prediction_backfill_candidate_metrics_medium_key_not_null` | NOT NULL | `medium_key` | — | True | — | `bbb8893ccd246dc2` |
| `prediction_backfill_candidate_metrics_model_key_not_null` | NOT NULL | `model_key` | — | True | — | `b593be4dadcfc6c7` |
| `prediction_backfill_candidate_metrics_model_name_not_null` | NOT NULL | `model_name` | — | True | — | `93c2e00c34e1be41` |
| `prediction_backfill_candidate_metrics_model_version_not_null` | NOT NULL | `model_version` | — | True | — | `7d73c393191b4b7f` |
| `prediction_backfill_candidate_metrics_pkey` | PK | `id` | — | True | — | `8c8464f42472e42e` |
| `prediction_backfill_candidate_metrics_selected_not_null` | NOT NULL | `selected` | — | True | — | `6fefce6b9889b5cb` |
| `uq_prediction_backfill_candidate_metrics_identity` | UNIQUE | `medium_key, identifier, forecast_period_start, forecast_period_end, forecast_cadence, archive_version, model_version` | — | True | — | `a98f1530fe6c02dc` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `ix_prediction_backfill_candidate_metrics_lookup` | `btree` | `medium_key, identifier, forecast_period_start, forecast_period_end` | False | False | True | — |
| `ix_prediction_backfill_candidate_metrics_period` | `btree` | `medium_key, forecast_period_start, forecast_period_end` | False | False | True | — |
| `ix_prediction_backfill_candidate_metrics_run` | `btree` | `archive_version, archive_run_id` | False | False | True | — |
| `ix_prediction_backfill_candidate_metrics_selected` | `btree` | `medium_key, model_version, selected` | False | False | True | — |
| `prediction_backfill_candidate_metrics_pkey` | `btree` | `id` | True | True | True | — |
| `uq_prediction_backfill_candidate_metrics_identity` | `btree` | `medium_key, identifier, forecast_period_start, forecast_period_end, forecast_cadence, archive_version, model_version` | True | False | True | — |

### `monitoring.prediction_profile_snapshots`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `id` | `bigint` | True | — | — | `e72cdc047521e2a2` |
| `medium_key` | `character varying(40)` | True | — | — | — |
| `identifier` | `character varying(250)` | True | — | — | — |
| `forecast_period_start` | `timestamp without time zone` | True | — | — | — |
| `forecast_period_end` | `timestamp without time zone` | True | — | — | — |
| `forecast_cadence` | `character varying(20)` | True | — | — | — |
| `forecast_period_label` | `character varying(80)` | False | — | — | — |
| `archive_source` | `character varying(40)` | True | — | — | — |
| `archive_version` | `integer` | True | — | — | `6b86b273ff34fce1` |
| `selection_mode` | `character varying(20)` | True | — | — | — |
| `selection_run_id` | `integer` | False | — | — | — |
| `archive_run_id` | `character varying(80)` | False | — | — | — |
| `model_version` | `integer` | True | — | — | — |
| `model_key` | `character varying(80)` | False | — | — | — |
| `model_name` | `character varying(150)` | False | — | — | — |
| `global_model_version` | `integer` | False | — | — | — |
| `global_model_key` | `character varying(80)` | False | — | — | — |
| `global_model_name` | `character varying(150)` | False | — | — | — |
| `uses_fallback` | `boolean` | True | — | — | `fcbcf165908dd18a` |
| `fallback_reason` | `character varying(80)` | False | — | — | — |
| `interval_minutes` | `integer` | True | — | — | — |
| `day_of_week` | `integer` | True | — | — | — |
| `slot` | `integer` | True | — | — | — |
| `expected_mean` | `double precision` | True | — | — | — |
| `expected_median` | `double precision` | False | — | — | — |
| `expected_p10` | `double precision` | False | — | — | — |
| `expected_p90` | `double precision` | False | — | — | — |
| `expected_std` | `double precision` | False | — | — | — |
| `sample_size` | `integer` | False | — | — | — |
| `source_profile_created_at` | `timestamp without time zone` | False | — | — | — |
| `training_window_start` | `timestamp without time zone` | False | — | — | — |
| `training_window_end` | `timestamp without time zone` | False | — | — | — |
| `validation_window_start` | `timestamp without time zone` | False | — | — | — |
| `validation_window_end` | `timestamp without time zone` | False | — | — | — |
| `metadata_json` | `text` | False | — | — | — |
| `created_at` | `timestamp without time zone` | True | — | — | `28a4dae0461e17af` |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `prediction_profile_snapshots_archive_source_not_null` | NOT NULL | `archive_source` | — | True | — | `c65a94b8df50ebee` |
| `prediction_profile_snapshots_archive_version_not_null` | NOT NULL | `archive_version` | — | True | — | `4d93bca66ac610e7` |
| `prediction_profile_snapshots_created_at_not_null` | NOT NULL | `created_at` | — | True | — | `2af743a020ee4a60` |
| `prediction_profile_snapshots_day_of_week_not_null` | NOT NULL | `day_of_week` | — | True | — | `dffe59a4bb6f4324` |
| `prediction_profile_snapshots_expected_mean_not_null` | NOT NULL | `expected_mean` | — | True | — | `2290f3acf7050f96` |
| `prediction_profile_snapshots_forecast_cadence_not_null` | NOT NULL | `forecast_cadence` | — | True | — | `a647eb25bfea085b` |
| `prediction_profile_snapshots_forecast_period_end_not_null` | NOT NULL | `forecast_period_end` | — | True | — | `bc43a46055a04853` |
| `prediction_profile_snapshots_forecast_period_start_not_null` | NOT NULL | `forecast_period_start` | — | True | — | `cd40ee56f9c69c7a` |
| `prediction_profile_snapshots_id_not_null` | NOT NULL | `id` | — | True | — | `6d7506d8233cbea9` |
| `prediction_profile_snapshots_identifier_not_null` | NOT NULL | `identifier` | — | True | — | `cdece6e7f1f76d16` |
| `prediction_profile_snapshots_interval_minutes_not_null` | NOT NULL | `interval_minutes` | — | True | — | `0b48c83589c51d38` |
| `prediction_profile_snapshots_medium_key_not_null` | NOT NULL | `medium_key` | — | True | — | `bbb8893ccd246dc2` |
| `prediction_profile_snapshots_model_version_not_null` | NOT NULL | `model_version` | — | True | — | `7d73c393191b4b7f` |
| `prediction_profile_snapshots_pkey` | PK | `id` | — | True | — | `8c8464f42472e42e` |
| `prediction_profile_snapshots_selection_mode_not_null` | NOT NULL | `selection_mode` | — | True | — | `0fb421b87231a3a9` |
| `prediction_profile_snapshots_slot_not_null` | NOT NULL | `slot` | — | True | — | `916594a05090d05a` |
| `prediction_profile_snapshots_uses_fallback_not_null` | NOT NULL | `uses_fallback` | — | True | — | `274cbe132e0ae984` |
| `uq_prediction_profile_snapshots_identity` | UNIQUE | `medium_key, identifier, forecast_period_start, forecast_period_end, forecast_cadence, archive_source, archive_version, selection_mode, interval_minutes, day_of_week, slot` | — | True | — | `ac4eda9875a51fab` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `ix_prediction_profile_snapshots_archive_run` | `btree` | `archive_source, archive_version, archive_run_id` | False | False | True | — |
| `ix_prediction_profile_snapshots_created` | `btree` | `created_at` | False | False | True | — |
| `ix_prediction_profile_snapshots_lookup` | `btree` | `medium_key, identifier, forecast_period_start, forecast_period_end, selection_mode` | False | False | True | — |
| `ix_prediction_profile_snapshots_period` | `btree` | `medium_key, forecast_period_start, forecast_period_end` | False | False | True | — |
| `ix_prediction_profile_snapshots_selection_run` | `btree` | `medium_key, selection_run_id` | False | False | True | — |
| `prediction_profile_snapshots_pkey` | `btree` | `id` | True | True | True | — |
| `uq_prediction_profile_snapshots_identity` | `btree` | `medium_key, identifier, forecast_period_start, forecast_period_end, forecast_cadence, archive_source, archive_version, selection_mode, interval_minutes, day_of_week, slot` | True | False | True | — |

### `monitoring.prediction_selected_model_snapshots`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `id` | `integer` | True | — | — | `b1c094e89edc6b0e` |
| `medium_key` | `character varying(40)` | True | — | — | — |
| `identifier` | `character varying(250)` | True | — | — | — |
| `forecast_period_start` | `timestamp without time zone` | True | — | — | — |
| `forecast_period_end` | `timestamp without time zone` | True | — | — | — |
| `forecast_cadence` | `character varying(20)` | True | — | — | — |
| `forecast_period_label` | `character varying(80)` | False | — | — | — |
| `selection_mode` | `character varying(20)` | True | — | — | — |
| `selection_run_id` | `integer` | False | — | — | — |
| `selected_model_version` | `integer` | True | — | — | — |
| `selected_model_key` | `character varying(80)` | True | — | — | — |
| `selected_model_name` | `character varying(150)` | True | — | — | — |
| `global_model_version` | `integer` | True | — | — | — |
| `global_model_key` | `character varying(80)` | True | — | — | — |
| `global_model_name` | `character varying(150)` | True | — | — | — |
| `fallback_reason` | `character varying(80)` | True | — | — | — |
| `uses_fallback` | `boolean` | True | — | — | — |
| `validation_total_count` | `integer` | False | — | — | — |
| `matched_validation_count` | `integer` | False | — | — | — |
| `coverage` | `double precision` | False | — | — | — |
| `mae` | `double precision` | False | — | — | — |
| `rmse` | `double precision` | False | — | — | — |
| `bias` | `double precision` | False | — | — | — |
| `wape` | `double precision` | False | — | — | — |
| `metadata_json` | `text` | False | — | — | — |
| `created_at` | `timestamp without time zone` | True | — | — | `28a4dae0461e17af` |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `prediction_selected_model_snaps_selected_model_version_not_null` | NOT NULL | `selected_model_version` | — | True | — | `f614b9917531766c` |
| `prediction_selected_model_snapsh_forecast_period_start_not_null` | NOT NULL | `forecast_period_start` | — | True | — | `cd40ee56f9c69c7a` |
| `prediction_selected_model_snapsho_global_model_version_not_null` | NOT NULL | `global_model_version` | — | True | — | `133384a5d5724261` |
| `prediction_selected_model_snapshot_forecast_period_end_not_null` | NOT NULL | `forecast_period_end` | — | True | — | `bc43a46055a04853` |
| `prediction_selected_model_snapshot_selected_model_name_not_null` | NOT NULL | `selected_model_name` | — | True | — | `5d14b1913b7ce9dd` |
| `prediction_selected_model_snapshots_created_at_not_null` | NOT NULL | `created_at` | — | True | — | `2af743a020ee4a60` |
| `prediction_selected_model_snapshots_fallback_reason_not_null` | NOT NULL | `fallback_reason` | — | True | — | `2c65f53aa8389f30` |
| `prediction_selected_model_snapshots_forecast_cadence_not_null` | NOT NULL | `forecast_cadence` | — | True | — | `a647eb25bfea085b` |
| `prediction_selected_model_snapshots_global_model_key_not_null` | NOT NULL | `global_model_key` | — | True | — | `fe07375e9eb94063` |
| `prediction_selected_model_snapshots_global_model_name_not_null` | NOT NULL | `global_model_name` | — | True | — | `f4eabed057b8be5e` |
| `prediction_selected_model_snapshots_id_not_null` | NOT NULL | `id` | — | True | — | `6d7506d8233cbea9` |
| `prediction_selected_model_snapshots_identifier_not_null` | NOT NULL | `identifier` | — | True | — | `cdece6e7f1f76d16` |
| `prediction_selected_model_snapshots_medium_key_not_null` | NOT NULL | `medium_key` | — | True | — | `bbb8893ccd246dc2` |
| `prediction_selected_model_snapshots_pkey` | PK | `id` | — | True | — | `8c8464f42472e42e` |
| `prediction_selected_model_snapshots_selected_model_key_not_null` | NOT NULL | `selected_model_key` | — | True | — | `88917abfcf58fca5` |
| `prediction_selected_model_snapshots_selection_mode_not_null` | NOT NULL | `selection_mode` | — | True | — | `0fb421b87231a3a9` |
| `prediction_selected_model_snapshots_uses_fallback_not_null` | NOT NULL | `uses_fallback` | — | True | — | `274cbe132e0ae984` |
| `uq_prediction_selected_model_snapshots_identity` | UNIQUE | `medium_key, identifier, forecast_period_start, forecast_period_end, forecast_cadence, selection_mode` | — | True | — | `4c941960add5b6dc` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `ix_prediction_selected_model_snapshots_lookup` | `btree` | `medium_key, identifier, forecast_period_start, forecast_period_end, selection_mode` | False | False | True | — |
| `ix_prediction_selected_model_snapshots_period` | `btree` | `medium_key, forecast_period_start, forecast_period_end` | False | False | True | — |
| `ix_prediction_selected_model_snapshots_run` | `btree` | `medium_key, selection_run_id` | False | False | True | — |
| `prediction_selected_model_snapshots_pkey` | `btree` | `id` | True | True | True | — |
| `uq_prediction_selected_model_snapshots_identity` | `btree` | `medium_key, identifier, forecast_period_start, forecast_period_end, forecast_cadence, selection_mode` | True | False | True | — |

### `monitoring.smartfuelpass_relace`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `id_relace` | `character varying(64)` | True | — | — | — |
| `kwh` | `numeric(10,3)` | False | — | — | — |
| `tarif` | `character varying(255)` | False | — | — | — |
| `battery_status` | `integer` | False | — | — | — |
| `suma` | `numeric(12,2)` | True | — | — | — |
| `started_at` | `timestamp without time zone` | True | — | — | — |
| `ended_at` | `timestamp without time zone` | True | — | — | — |
| `lokace` | `character varying(255)` | True | — | — | — |
| `rychlost_nabijeni` | `numeric(10,3)` | False | — | — | — |
| `imported_at` | `timestamp without time zone` | True | — | — | `28a4dae0461e17af` |
| `source_started_at` | `timestamp without time zone` | False | — | — | — |
| `source_ended_at` | `timestamp without time zone` | False | — | — | — |
| `started_at_utc` | `timestamp with time zone` | False | — | — | — |
| `ended_at_utc` | `timestamp with time zone` | False | — | — | — |
| `time_basis` | `character varying(40)` | False | — | — | — |
| `source_timezone` | `character varying(64)` | False | — | — | — |
| `started_utc_offset_minutes` | `integer` | False | — | — | — |
| `ended_utc_offset_minutes` | `integer` | False | — | — | — |
| `started_time_fold` | `integer` | False | — | — | — |
| `ended_time_fold` | `integer` | False | — | — | — |
| `timestamp_position` | `character varying(20)` | False | — | — | — |
| `connector_id` | `character varying(128)` | False | — | — | — |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `smartfuelpass_relace_ended_at_not_null` | NOT NULL | `ended_at` | — | True | — | `258962245367fb62` |
| `smartfuelpass_relace_id_relace_not_null` | NOT NULL | `id_relace` | — | True | — | `1b82355678c58f98` |
| `smartfuelpass_relace_imported_at_not_null` | NOT NULL | `imported_at` | — | True | — | `1bab188d8e893e2d` |
| `smartfuelpass_relace_lokace_not_null` | NOT NULL | `lokace` | — | True | — | `bd2e095f1b8e82fa` |
| `smartfuelpass_relace_pkey` | PK | `id_relace` | — | True | — | `eff1bcc133dcb566` |
| `smartfuelpass_relace_started_at_not_null` | NOT NULL | `started_at` | — | True | — | `2eedd35fb26b5085` |
| `smartfuelpass_relace_suma_not_null` | NOT NULL | `suma` | — | True | — | `aa178be463ca8a9d` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `ix_smartfuelpass_relace_ended_at_utc` | `btree` | `ended_at_utc` | False | False | True | — |
| `ix_smartfuelpass_relace_started_at_utc` | `btree` | `started_at_utc` | False | False | True | — |
| `smartfuelpass_relace_pkey` | `btree` | `id_relace` | True | True | True | — |

### `monitoring.time_semantics_missing_backfill_audit`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `repair_batch` | `timestamp without time zone` | True | — | — | — |
| `measurement_table` | `character varying(80)` | True | — | — | — |
| `row_id` | `integer` | True | — | — | — |
| `identifikace` | `character varying(250)` | False | — | — | — |
| `zdroj` | `character varying(20)` | False | — | — | — |
| `date` | `timestamp without time zone` | False | — | — | — |
| `old_source_date` | `timestamp without time zone` | False | — | — | — |
| `old_time_utc` | `timestamp with time zone` | False | — | — | — |
| `old_time_basis` | `character varying(40)` | False | — | — | — |
| `old_source_timezone` | `character varying(64)` | False | — | — | — |
| `old_source_utc_offset_minutes` | `integer` | False | — | — | — |
| `old_time_fold` | `integer` | False | — | — | — |
| `old_timestamp_position` | `character varying(20)` | False | — | — | — |
| `new_source_date` | `timestamp without time zone` | True | — | — | — |
| `new_time_utc` | `timestamp with time zone` | True | — | — | — |
| `new_time_basis` | `character varying(40)` | True | — | — | — |
| `new_source_timezone` | `character varying(64)` | True | — | — | — |
| `new_source_utc_offset_minutes` | `integer` | False | — | — | — |
| `new_time_fold` | `integer` | False | — | — | — |
| `new_timestamp_position` | `character varying(20)` | True | — | — | — |
| `created_at` | `timestamp without time zone` | True | — | — | `28a4dae0461e17af` |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `time_semantics_missing_backfill_au_new_source_timezone_not_null` | NOT NULL | `new_source_timezone` | — | True | — | `8663ca9c4b72f482` |
| `time_semantics_missing_backfill_audi_measurement_table_not_null` | NOT NULL | `measurement_table` | — | True | — | `83b1c6dec5d1618c` |
| `time_semantics_missing_backfill_audit_created_at_not_null` | NOT NULL | `created_at` | — | True | — | `2af743a020ee4a60` |
| `time_semantics_missing_backfill_audit_new_source_date_not_null` | NOT NULL | `new_source_date` | — | True | — | `e02ae5d88bb40c6a` |
| `time_semantics_missing_backfill_audit_new_time_basis_not_null` | NOT NULL | `new_time_basis` | — | True | — | `e9be194b58c2affa` |
| `time_semantics_missing_backfill_audit_new_time_utc_not_null` | NOT NULL | `new_time_utc` | — | True | — | `bf5110d9aaaec56f` |
| `time_semantics_missing_backfill_audit_pkey` | PK | `repair_batch, measurement_table, row_id` | — | True | — | `3d4996fe94b4904f` |
| `time_semantics_missing_backfill_audit_repair_batch_not_null` | NOT NULL | `repair_batch` | — | True | — | `c01d57d30fc1c5d0` |
| `time_semantics_missing_backfill_audit_row_id_not_null` | NOT NULL | `row_id` | — | True | — | `26a6b46f93761399` |
| `time_semantics_missing_backfill_new_timestamp_position_not_null` | NOT NULL | `new_timestamp_position` | — | True | — | `7b6f0d2206c0bea1` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `time_semantics_missing_backfill_audit_pkey` | `btree` | `repair_batch, measurement_table, row_id` | True | True | True | — |

### `monitoring.vodomery_alert_deliveries`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `id` | `integer` | True | — | — | `6dc7080981e9f866` |
| `event_id` | `integer` | True | — | — | — |
| `rule_id` | `integer` | False | — | — | — |
| `identifikace` | `character varying(250)` | True | — | — | — |
| `event_type` | `character varying(30)` | True | — | — | — |
| `severity` | `character varying(20)` | True | — | — | — |
| `duration_minutes` | `integer` | True | — | — | — |
| `recipient_email` | `character varying(250)` | True | — | — | — |
| `alert_state` | `character varying(20)` | True | — | — | — |
| `summary_group_key` | `character varying(100)` | False | — | — | — |
| `status` | `character varying(20)` | True | — | — | `41d1536a4094d362` |
| `error_message` | `text` | False | — | — | — |
| `created_at` | `timestamp without time zone` | True | — | — | `28a4dae0461e17af` |
| `sent_at` | `timestamp without time zone` | False | — | — | — |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `ck_alert_delivery_state_valid` | CHECK | `alert_state` | — | True | — | `da174ea8d5bfc8bc` |
| `ck_alert_delivery_status_valid` | CHECK | `status` | — | True | — | `dd34fd270fe97a3c` |
| `uq_alert_delivery_event_rule_state_recipient` | UNIQUE | `event_id, rule_id, alert_state, recipient_email` | — | True | — | `06e533a05abacaa5` |
| `vodomery_alert_deliveries_alert_state_not_null` | NOT NULL | `alert_state` | — | True | — | `76d732ce5a51752f` |
| `vodomery_alert_deliveries_created_at_not_null` | NOT NULL | `created_at` | — | True | — | `2af743a020ee4a60` |
| `vodomery_alert_deliveries_duration_minutes_not_null` | NOT NULL | `duration_minutes` | — | True | — | `71e74e424f076915` |
| `vodomery_alert_deliveries_event_id_fkey` | FK | `event_id` | `monitoring.vodomery_anomaly_events(id)` | True | DELETE CASCADE; UPDATE NO ACTION | `4092fd872486e169` |
| `vodomery_alert_deliveries_event_id_not_null` | NOT NULL | `event_id` | — | True | — | `515dd705842c1f73` |
| `vodomery_alert_deliveries_event_type_not_null` | NOT NULL | `event_type` | — | True | — | `73e5d6b3bc3ae11a` |
| `vodomery_alert_deliveries_id_not_null` | NOT NULL | `id` | — | True | — | `6d7506d8233cbea9` |
| `vodomery_alert_deliveries_identifikace_not_null` | NOT NULL | `identifikace` | — | True | — | `9790c65f6a970a78` |
| `vodomery_alert_deliveries_pkey` | PK | `id` | — | True | — | `8c8464f42472e42e` |
| `vodomery_alert_deliveries_recipient_email_not_null` | NOT NULL | `recipient_email` | — | True | — | `9a6d9806f60dd6fc` |
| `vodomery_alert_deliveries_rule_id_fkey` | FK | `rule_id` | `monitoring.vodomery_alert_rules(id)` | True | DELETE SET NULL; UPDATE NO ACTION | `18425f218fce8b6c` |
| `vodomery_alert_deliveries_severity_not_null` | NOT NULL | `severity` | — | True | — | `ca336ff2da487c6e` |
| `vodomery_alert_deliveries_status_not_null` | NOT NULL | `status` | — | True | — | `777d325c7cfc2c75` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `ix_alert_delivery_recipient_created` | `btree` | `recipient_email, created_at` | False | False | True | — |
| `ix_alert_delivery_status` | `btree` | `status` | False | False | True | — |
| `uq_alert_delivery_event_rule_state_recipient` | `btree` | `event_id, rule_id, alert_state, recipient_email` | True | False | True | — |
| `vodomery_alert_deliveries_pkey` | `btree` | `id` | True | True | True | — |

Triggery včetně interních FK triggerů:

| Název | Čas | Událost | Úroveň | Režim | Interní | Funkce | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `RI_ConstraintTrigger_c_64463` | AFTER | INSERT | ROW | `O` | True | `pg_catalog.RI_FKey_check_ins()` | `5aebe3b7b15a071b` |
| `RI_ConstraintTrigger_c_64464` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_check_upd()` | `4c54044a978116c5` |
| `RI_ConstraintTrigger_c_64468` | AFTER | INSERT | ROW | `O` | True | `pg_catalog.RI_FKey_check_ins()` | `a0e0f7d9dd3ba375` |
| `RI_ConstraintTrigger_c_64469` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_check_upd()` | `50d3074bc0be535c` |

### `monitoring.vodomery_alert_rules`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `id` | `integer` | True | — | — | `4de03f8f91ee9e56` |
| `rule_name` | `character varying(150)` | True | — | — | — |
| `identifikace` | `character varying(250)` | False | — | — | — |
| `event_type` | `character varying(30)` | False | — | — | — |
| `severity_min` | `character varying(20)` | True | — | — | `c577bf7702e6fae3` |
| `min_duration_minutes` | `integer` | True | — | — | `2abaca4911e68fa9` |
| `send_on` | `character varying(10)` | True | — | — | `e69dd045595636da` |
| `recipient_email` | `character varying(250)` | True | — | — | — |
| `enabled` | `boolean` | True | — | — | `b5bea41b6c623f7c` |
| `note` | `text` | False | — | — | — |
| `created_by` | `character varying(100)` | False | — | — | — |
| `updated_by` | `character varying(100)` | False | — | — | — |
| `created_at` | `timestamp without time zone` | True | — | — | `28a4dae0461e17af` |
| `updated_at` | `timestamp without time zone` | True | — | — | `28a4dae0461e17af` |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `ck_alert_rule_event_type_valid` | CHECK | `event_type` | — | True | — | `ecceb5727efed174` |
| `ck_alert_rule_min_duration_non_negative` | CHECK | `min_duration_minutes` | — | True | — | `45a6624769ed917e` |
| `ck_alert_rule_send_on_valid` | CHECK | `send_on` | — | True | — | `d2b0c718ee170476` |
| `ck_alert_rule_severity_min_valid` | CHECK | `severity_min` | — | True | — | `b5173f4f464b0200` |
| `fk_vodomery_alert_rules_ident_reference` | FK | `identifikace` | `evidence.vodomery_identifikace(identifikace)` | True | DELETE RESTRICT; UPDATE RESTRICT | `c19e14accb7f9380` |
| `vodomery_alert_rules_created_at_not_null` | NOT NULL | `created_at` | — | True | — | `2af743a020ee4a60` |
| `vodomery_alert_rules_enabled_not_null` | NOT NULL | `enabled` | — | True | — | `e0d709bf40387214` |
| `vodomery_alert_rules_id_not_null` | NOT NULL | `id` | — | True | — | `6d7506d8233cbea9` |
| `vodomery_alert_rules_min_duration_minutes_not_null` | NOT NULL | `min_duration_minutes` | — | True | — | `9f03b6fe8ded696e` |
| `vodomery_alert_rules_pkey` | PK | `id` | — | True | — | `8c8464f42472e42e` |
| `vodomery_alert_rules_recipient_email_not_null` | NOT NULL | `recipient_email` | — | True | — | `9a6d9806f60dd6fc` |
| `vodomery_alert_rules_rule_name_not_null` | NOT NULL | `rule_name` | — | True | — | `acf2649b5e31cd05` |
| `vodomery_alert_rules_send_on_not_null` | NOT NULL | `send_on` | — | True | — | `380c7b6932e7ffeb` |
| `vodomery_alert_rules_severity_min_not_null` | NOT NULL | `severity_min` | — | True | — | `c46cafa9b4f64f88` |
| `vodomery_alert_rules_updated_at_not_null` | NOT NULL | `updated_at` | — | True | — | `85acee4d0e8f8bc3` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `ix_alert_rule_enabled` | `btree` | `enabled` | False | False | True | — |
| `ix_alert_rule_ident_event` | `btree` | `identifikace, event_type, enabled` | False | False | True | — |
| `vodomery_alert_rules_pkey` | `btree` | `id` | True | True | True | — |

Triggery včetně interních FK triggerů:

| Název | Čas | Událost | Úroveň | Režim | Interní | Funkce | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `RI_ConstraintTrigger_a_168495` | AFTER | DELETE | ROW | `O` | True | `pg_catalog.RI_FKey_setnull_del()` | `e4f58b82282798c4` |
| `RI_ConstraintTrigger_a_168496` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_noaction_upd()` | `654bcf00704426d4` |
| `RI_ConstraintTrigger_a_64466` | AFTER | DELETE | ROW | `O` | True | `pg_catalog.RI_FKey_setnull_del()` | `3b1b69f776d13c0e` |
| `RI_ConstraintTrigger_a_64467` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_noaction_upd()` | `b6cfdfc1da6a6733` |
| `RI_ConstraintTrigger_c_166356` | AFTER | INSERT | ROW | `O` | True | `pg_catalog.RI_FKey_check_ins()` | `f3d7e3464ffc67c8` |
| `RI_ConstraintTrigger_c_166357` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_check_upd()` | `1433dcdb146e62dd` |

### `monitoring.vodomery_anomaly_events`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `id` | `integer` | True | — | — | `29e5802a3a1ca442` |
| `identifikace` | `character varying(250)` | True | — | — | — |
| `event_type` | `character varying(30)` | True | — | — | — |
| `model_version` | `integer` | True | — | — | — |
| `start_time` | `timestamp without time zone` | True | — | — | — |
| `end_time` | `timestamp without time zone` | False | — | — | — |
| `duration_minutes` | `integer` | True | — | — | — |
| `max_z_score` | `double precision` | True | — | — | — |
| `avg_z_score` | `double precision` | True | — | — | — |
| `total_deviation` | `double precision` | True | — | — | — |
| `severity` | `character varying(20)` | True | — | — | — |
| `is_active` | `boolean` | True | — | — | `b5bea41b6c623f7c` |
| `resolved` | `boolean` | True | — | — | `fcbcf165908dd18a` |
| `resolved_at` | `timestamp without time zone` | False | — | — | — |
| `last_score_time` | `timestamp without time zone` | True | — | — | — |
| `created_at` | `timestamp without time zone` | True | — | — | `28a4dae0461e17af` |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `ck_event_type_valid` | CHECK | `event_type` | — | True | — | `d64f6641955ac7d9` |
| `fk_vodomery_events_ident_reference` | FK | `identifikace` | `evidence.vodomery_identifikace(identifikace)` | True | DELETE RESTRICT; UPDATE RESTRICT | `c19e14accb7f9380` |
| `vodomery_anomaly_events_avg_z_score_not_null` | NOT NULL | `avg_z_score` | — | True | — | `6dfe7e5a6196a88d` |
| `vodomery_anomaly_events_created_at_not_null` | NOT NULL | `created_at` | — | True | — | `2af743a020ee4a60` |
| `vodomery_anomaly_events_duration_minutes_not_null` | NOT NULL | `duration_minutes` | — | True | — | `71e74e424f076915` |
| `vodomery_anomaly_events_event_type_not_null` | NOT NULL | `event_type` | — | True | — | `73e5d6b3bc3ae11a` |
| `vodomery_anomaly_events_id_not_null` | NOT NULL | `id` | — | True | — | `6d7506d8233cbea9` |
| `vodomery_anomaly_events_identifikace_not_null` | NOT NULL | `identifikace` | — | True | — | `9790c65f6a970a78` |
| `vodomery_anomaly_events_is_active_not_null` | NOT NULL | `is_active` | — | True | — | `807261921966d6a8` |
| `vodomery_anomaly_events_last_score_time_not_null` | NOT NULL | `last_score_time` | — | True | — | `82cf5a0cb3fcdedd` |
| `vodomery_anomaly_events_max_z_score_not_null` | NOT NULL | `max_z_score` | — | True | — | `0ed41e65dbcb4526` |
| `vodomery_anomaly_events_model_version_not_null` | NOT NULL | `model_version` | — | True | — | `7d73c393191b4b7f` |
| `vodomery_anomaly_events_pkey` | PK | `id` | — | True | — | `8c8464f42472e42e` |
| `vodomery_anomaly_events_resolved_not_null` | NOT NULL | `resolved` | — | True | — | `5da1f0176e9419d5` |
| `vodomery_anomaly_events_severity_not_null` | NOT NULL | `severity` | — | True | — | `ca336ff2da487c6e` |
| `vodomery_anomaly_events_start_time_not_null` | NOT NULL | `start_time` | — | True | — | `26a0d9cd6c2754b6` |
| `vodomery_anomaly_events_total_deviation_not_null` | NOT NULL | `total_deviation` | — | True | — | `1ffb6a822e161c08` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `ix_event_lookup` | `btree` | `identifikace, event_type, model_version` | False | False | True | — |
| `uq_event_active_true` | `btree` | `identifikace, event_type, model_version` | True | False | True | `1f7c2dacb8983c63` |
| `vodomery_anomaly_events_pkey` | `btree` | `id` | True | True | True | — |

Triggery včetně interních FK triggerů:

| Název | Čas | Událost | Úroveň | Režim | Interní | Funkce | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `RI_ConstraintTrigger_a_64461` | AFTER | DELETE | ROW | `O` | True | `pg_catalog.RI_FKey_cascade_del()` | `d43ea9753b6edeeb` |
| `RI_ConstraintTrigger_a_64462` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_noaction_upd()` | `7653607ae557a7b6` |
| `RI_ConstraintTrigger_c_166346` | AFTER | INSERT | ROW | `O` | True | `pg_catalog.RI_FKey_check_ins()` | `989f533fbf89e52a` |
| `RI_ConstraintTrigger_c_166347` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_check_upd()` | `6f92d4953851c909` |

### `monitoring.vodomery_anomaly_profiles`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `id` | `integer` | True | — | — | `b8076220be1bca5d` |
| `identifikace` | `character varying(250)` | True | — | — | — |
| `interval_minutes` | `integer` | True | — | — | — |
| `day_of_week` | `integer` | True | — | — | — |
| `slot` | `integer` | True | — | — | — |
| `median` | `double precision` | True | — | — | — |
| `mean` | `double precision` | True | — | — | — |
| `p10` | `double precision` | True | — | — | — |
| `p90` | `double precision` | True | — | — | — |
| `std` | `double precision` | True | — | — | — |
| `model_version` | `integer` | True | — | — | — |
| `created_at` | `timestamp without time zone` | True | — | — | `28a4dae0461e17af` |
| `sample_size` | `integer` | True | — | — | — |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `fk_vodomery_profiles_ident_reference` | FK | `identifikace` | `evidence.vodomery_identifikace(identifikace)` | True | DELETE RESTRICT; UPDATE RESTRICT | `c19e14accb7f9380` |
| `uq_profile_key` | UNIQUE | `identifikace, interval_minutes, day_of_week, slot, model_version` | — | True | — | `9d075cbffe035c8c` |
| `vodomery_anomaly_profiles_created_at_not_null` | NOT NULL | `created_at` | — | True | — | `2af743a020ee4a60` |
| `vodomery_anomaly_profiles_day_of_week_not_null` | NOT NULL | `day_of_week` | — | True | — | `dffe59a4bb6f4324` |
| `vodomery_anomaly_profiles_id_not_null` | NOT NULL | `id` | — | True | — | `6d7506d8233cbea9` |
| `vodomery_anomaly_profiles_identifikace_not_null` | NOT NULL | `identifikace` | — | True | — | `9790c65f6a970a78` |
| `vodomery_anomaly_profiles_interval_minutes_not_null` | NOT NULL | `interval_minutes` | — | True | — | `0b48c83589c51d38` |
| `vodomery_anomaly_profiles_mean_not_null` | NOT NULL | `mean` | — | True | — | `cd3fd9460e247282` |
| `vodomery_anomaly_profiles_median_not_null` | NOT NULL | `median` | — | True | — | `f0bbb68e3d0b3ede` |
| `vodomery_anomaly_profiles_model_version_not_null` | NOT NULL | `model_version` | — | True | — | `7d73c393191b4b7f` |
| `vodomery_anomaly_profiles_p10_not_null` | NOT NULL | `p10` | — | True | — | `18c1f585591dc409` |
| `vodomery_anomaly_profiles_p90_not_null` | NOT NULL | `p90` | — | True | — | `c835b6f0d373ff87` |
| `vodomery_anomaly_profiles_pkey` | PK | `id` | — | True | — | `8c8464f42472e42e` |
| `vodomery_anomaly_profiles_sample_size_not_null` | NOT NULL | `sample_size` | — | True | — | `a361a67648204f69` |
| `vodomery_anomaly_profiles_slot_not_null` | NOT NULL | `slot` | — | True | — | `916594a05090d05a` |
| `vodomery_anomaly_profiles_std_not_null` | NOT NULL | `std` | — | True | — | `e32cc2ab3af2b3b4` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `ix_profile_lookup` | `btree` | `identifikace, interval_minutes, day_of_week, slot` | False | False | True | — |
| `uq_profile_key` | `btree` | `identifikace, interval_minutes, day_of_week, slot, model_version` | True | False | True | — |
| `vodomery_anomaly_profiles_pkey` | `btree` | `id` | True | True | True | — |

Triggery včetně interních FK triggerů:

| Název | Čas | Událost | Úroveň | Režim | Interní | Funkce | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `RI_ConstraintTrigger_c_166341` | AFTER | INSERT | ROW | `O` | True | `pg_catalog.RI_FKey_check_ins()` | `3add75aa5048238a` |
| `RI_ConstraintTrigger_c_166342` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_check_upd()` | `d69954e91dd773e1` |

### `monitoring.vodomery_anomaly_scores`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `id` | `integer` | True | — | — | `11af07d9c50fad13` |
| `measurement_id` | `integer` | True | — | — | — |
| `identifikace` | `character varying(250)` | True | — | — | — |
| `date` | `timestamp without time zone` | True | — | — | — |
| `actual_value` | `double precision` | True | — | — | — |
| `expected_mean` | `double precision` | True | — | — | — |
| `expected_std` | `double precision` | True | — | — | — |
| `expected_median` | `double precision` | True | — | — | — |
| `expected_p10` | `double precision` | True | — | — | — |
| `expected_p90` | `double precision` | True | — | — | — |
| `deviation` | `double precision` | True | — | — | — |
| `z_score` | `double precision` | True | — | — | — |
| `is_anomaly` | `boolean` | True | — | — | — |
| `severity` | `character varying(20)` | False | — | — | — |
| `model_version` | `integer` | True | — | — | — |
| `created_at` | `timestamp without time zone` | True | — | — | `28a4dae0461e17af` |
| `processed` | `boolean` | True | — | — | `fcbcf165908dd18a` |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `uq_score_measurement_model` | UNIQUE | `measurement_id, model_version` | — | True | — | `c582fc898618541e` |
| `vodomery_anomaly_scores_actual_value_not_null` | NOT NULL | `actual_value` | — | True | — | `17e36a81c2beb8b4` |
| `vodomery_anomaly_scores_created_at_not_null` | NOT NULL | `created_at` | — | True | — | `2af743a020ee4a60` |
| `vodomery_anomaly_scores_date_not_null` | NOT NULL | `date` | — | True | — | `4bf4db2f2298b301` |
| `vodomery_anomaly_scores_deviation_not_null` | NOT NULL | `deviation` | — | True | — | `72f0098ce903dbf9` |
| `vodomery_anomaly_scores_expected_mean_not_null` | NOT NULL | `expected_mean` | — | True | — | `2290f3acf7050f96` |
| `vodomery_anomaly_scores_expected_median_not_null` | NOT NULL | `expected_median` | — | True | — | `61b0b4803142aece` |
| `vodomery_anomaly_scores_expected_p10_not_null` | NOT NULL | `expected_p10` | — | True | — | `23e6f38c57b2dbee` |
| `vodomery_anomaly_scores_expected_p90_not_null` | NOT NULL | `expected_p90` | — | True | — | `7ab145dc89e12298` |
| `vodomery_anomaly_scores_expected_std_not_null` | NOT NULL | `expected_std` | — | True | — | `060ebc7b996caff8` |
| `vodomery_anomaly_scores_id_not_null` | NOT NULL | `id` | — | True | — | `6d7506d8233cbea9` |
| `vodomery_anomaly_scores_identifikace_not_null` | NOT NULL | `identifikace` | — | True | — | `9790c65f6a970a78` |
| `vodomery_anomaly_scores_is_anomaly_not_null` | NOT NULL | `is_anomaly` | — | True | — | `941fa98f6ff5d8b9` |
| `vodomery_anomaly_scores_measurement_id_fkey` | FK | `measurement_id` | `monitoring.Mereni_vodomery_vse(id)` | True | DELETE CASCADE; UPDATE NO ACTION | `42b3e0449293be20` |
| `vodomery_anomaly_scores_measurement_id_not_null` | NOT NULL | `measurement_id` | — | True | — | `4ce24fb96de0d103` |
| `vodomery_anomaly_scores_model_version_not_null` | NOT NULL | `model_version` | — | True | — | `7d73c393191b4b7f` |
| `vodomery_anomaly_scores_pkey` | PK | `id` | — | True | — | `8c8464f42472e42e` |
| `vodomery_anomaly_scores_processed_not_null` | NOT NULL | `processed` | — | True | — | `0df10ad82f8bb632` |
| `vodomery_anomaly_scores_z_score_not_null` | NOT NULL | `z_score` | — | True | — | `9f29ae1e99e86c6a` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `ix_score_ident_date` | `btree` | `identifikace, date` | False | False | True | — |
| `ix_score_is_anomaly` | `btree` | `is_anomaly` | False | False | True | — |
| `ix_score_processed` | `btree` | `processed` | False | False | True | — |
| `uq_score_measurement_model` | `btree` | `measurement_id, model_version` | True | False | True | — |
| `vodomery_anomaly_scores_pkey` | `btree` | `id` | True | True | True | — |

Triggery včetně interních FK triggerů:

| Název | Čas | Událost | Úroveň | Režim | Interní | Funkce | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `RI_ConstraintTrigger_c_63269` | AFTER | INSERT | ROW | `O` | True | `pg_catalog.RI_FKey_check_ins()` | `1d3a2d8ea4e4b71a` |
| `RI_ConstraintTrigger_c_63270` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_check_upd()` | `9856fd7d04e51080` |

### `monitoring.vodomery_daily_limit_evaluations`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `report_date` | `date` | True | — | — | — |
| `branch_key` | `character varying(40)` | True | — | — | — |
| `status` | `character varying(24)` | True | — | — | — |
| `daily_limit` | `numeric(12,3)` | False | — | — | — |
| `scvk_consumption` | `numeric(12,3)` | False | — | — | — |
| `exceedance` | `numeric(12,3)` | False | — | — | — |
| `reason_code` | `character varying(40)` | False | — | — | — |
| `evaluated_at` | `timestamp with time zone` | True | — | — | `28a4dae0461e17af` |
| `predicted_areal_consumption` | `numeric(12,3)` | False | — | — | — |
| `actual_areal_consumption` | `numeric(12,3)` | False | — | — | — |
| `prediction_absolute_error_percent` | `numeric(12,3)` | False | — | — | — |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `vodomery_daily_limit_evaluations_branch_key_not_null` | NOT NULL | `branch_key` | — | True | — | `08be101e6e4b1184` |
| `vodomery_daily_limit_evaluations_evaluated_at_not_null` | NOT NULL | `evaluated_at` | — | True | — | `8f3338e6d460de50` |
| `vodomery_daily_limit_evaluations_pkey` | PK | `report_date, branch_key` | — | True | — | `c50b69e6711ea853` |
| `vodomery_daily_limit_evaluations_report_date_not_null` | NOT NULL | `report_date` | — | True | — | `2ec0f1c83fafcdcf` |
| `vodomery_daily_limit_evaluations_status_not_null` | NOT NULL | `status` | — | True | — | `777d325c7cfc2c75` |
| `vodomery_daily_limit_nonnegative_check` | CHECK | `daily_limit` | — | True | — | `85db28d358fe02b2` |
| `vodomery_daily_limit_result_check` | CHECK | `status, exceedance, reason_code, daily_limit, scvk_consumption` | — | True | — | `48da30aeb9061134` |
| `vodomery_daily_limit_status_check` | CHECK | `status` | — | True | — | `6483ce2abcf295ba` |
| `vodomery_daily_prediction_values_check` | CHECK | `predicted_areal_consumption, actual_areal_consumption, prediction_absolute_error_percent` | — | True | — | `cb3af43c6a96a9e9` |
| `vodomery_daily_scvk_nonnegative_check` | CHECK | `scvk_consumption` | — | True | — | `9cc33a6fa1bc359b` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `vodomery_daily_limit_evaluations_pkey` | `btree` | `report_date, branch_key` | True | True | True | — |

### `monitoring.vodomery_event_engine_state`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `id` | `integer` | True | — | — | `0ceb1f1488b16c38` |
| `model_version` | `integer` | True | — | — | — |
| `last_score_id` | `integer` | True | — | — | — |
| `updated_at` | `timestamp without time zone` | True | — | — | `28a4dae0461e17af` |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `vodomery_event_engine_state_id_not_null` | NOT NULL | `id` | — | True | — | `6d7506d8233cbea9` |
| `vodomery_event_engine_state_last_score_id_not_null` | NOT NULL | `last_score_id` | — | True | — | `7bb6ab267a2808ba` |
| `vodomery_event_engine_state_model_version_key` | UNIQUE | `model_version` | — | True | — | `b99ff34f255f6625` |
| `vodomery_event_engine_state_model_version_not_null` | NOT NULL | `model_version` | — | True | — | `7d73c393191b4b7f` |
| `vodomery_event_engine_state_pkey` | PK | `id` | — | True | — | `8c8464f42472e42e` |
| `vodomery_event_engine_state_updated_at_not_null` | NOT NULL | `updated_at` | — | True | — | `85acee4d0e8f8bc3` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `vodomery_event_engine_state_model_version_key` | `btree` | `model_version` | True | False | True | — |
| `vodomery_event_engine_state_pkey` | `btree` | `id` | True | True | True | — |

### `monitoring.vodomery_event_state`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `id` | `integer` | True | — | — | `fb6c54b7c4831dc6` |
| `identifikace` | `character varying(250)` | True | — | — | — |
| `event_type` | `character varying(30)` | True | — | — | — |
| `model_version` | `integer` | True | — | — | — |
| `consecutive_count` | `integer` | True | — | — | — |
| `accumulator` | `double precision` | True | — | — | — |
| `is_event_active` | `boolean` | True | — | — | — |
| `event_start_time` | `timestamp without time zone` | False | — | — | — |
| `last_score_time` | `timestamp without time zone` | True | — | — | — |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `uq_event_state_unique` | UNIQUE | `identifikace, event_type, model_version` | — | True | — | `cc7506f543a6700a` |
| `vodomery_event_state_accumulator_not_null` | NOT NULL | `accumulator` | — | True | — | `6991080cb20cd363` |
| `vodomery_event_state_consecutive_count_not_null` | NOT NULL | `consecutive_count` | — | True | — | `b3255f396a82f157` |
| `vodomery_event_state_event_type_not_null` | NOT NULL | `event_type` | — | True | — | `73e5d6b3bc3ae11a` |
| `vodomery_event_state_id_not_null` | NOT NULL | `id` | — | True | — | `6d7506d8233cbea9` |
| `vodomery_event_state_identifikace_not_null` | NOT NULL | `identifikace` | — | True | — | `9790c65f6a970a78` |
| `vodomery_event_state_is_event_active_not_null` | NOT NULL | `is_event_active` | — | True | — | `a56528741d922bd3` |
| `vodomery_event_state_last_score_time_not_null` | NOT NULL | `last_score_time` | — | True | — | `82cf5a0cb3fcdedd` |
| `vodomery_event_state_model_version_not_null` | NOT NULL | `model_version` | — | True | — | `7d73c393191b4b7f` |
| `vodomery_event_state_pkey` | PK | `id` | — | True | — | `8c8464f42472e42e` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `ix_event_state_lookup` | `btree` | `identifikace, event_type, model_version` | False | False | True | — |
| `uq_event_state_unique` | `btree` | `identifikace, event_type, model_version` | True | False | True | — |
| `vodomery_event_state_pkey` | `btree` | `id` | True | True | True | — |

### `monitoring.vodomery_expected_zero`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `identifikace` | `character varying(250)` | True | — | — | — |
| `updated_by` | `character varying(150)` | False | — | — | — |
| `created_at` | `timestamp without time zone` | True | — | — | `28a4dae0461e17af` |
| `updated_at` | `timestamp without time zone` | True | — | — | `28a4dae0461e17af` |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `fk_vodomery_expected_zero_ident_reference` | FK | `identifikace` | `evidence.vodomery_identifikace(identifikace)` | True | DELETE RESTRICT; UPDATE RESTRICT | `c19e14accb7f9380` |
| `vodomery_expected_zero_created_at_not_null` | NOT NULL | `created_at` | — | True | — | `2af743a020ee4a60` |
| `vodomery_expected_zero_identifikace_not_null` | NOT NULL | `identifikace` | — | True | — | `9790c65f6a970a78` |
| `vodomery_expected_zero_pkey` | PK | `identifikace` | — | True | — | `e88e07fae847a8f8` |
| `vodomery_expected_zero_updated_at_not_null` | NOT NULL | `updated_at` | — | True | — | `85acee4d0e8f8bc3` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `vodomery_expected_zero_pkey` | `btree` | `identifikace` | True | True | True | — |

Triggery včetně interních FK triggerů:

| Název | Čas | Událost | Úroveň | Režim | Interní | Funkce | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `RI_ConstraintTrigger_c_166351` | AFTER | INSERT | ROW | `O` | True | `pg_catalog.RI_FKey_check_ins()` | `31c44c0fa495eb95` |
| `RI_ConstraintTrigger_c_166352` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_check_upd()` | `d7ac7d94834637c6` |

### `monitoring.vodomery_gap_terminal_delta_repair_audit`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `repair_batch` | `timestamp without time zone` | True | — | — | — |
| `row_id` | `integer` | True | — | — | — |
| `identifikace` | `character varying(250)` | True | — | — | — |
| `zdroj` | `character varying(20)` | True | — | — | — |
| `date` | `timestamp without time zone` | True | — | — | — |
| `prev_row_id` | `integer` | False | — | — | — |
| `prev_date` | `timestamp without time zone` | False | — | — | — |
| `prev_objem` | `double precision` | False | — | — | — |
| `current_objem` | `double precision` | True | — | — | — |
| `old_delta` | `double precision` | False | — | — | — |
| `new_delta` | `double precision` | True | — | — | — |
| `old_nocni_odber` | `boolean` | True | — | — | — |
| `new_nocni_odber` | `boolean` | True | — | — | — |
| `created_at` | `timestamp without time zone` | True | — | — | `28a4dae0461e17af` |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `vodomery_gap_terminal_delta_repair_aud_new_nocni_odber_not_null` | NOT NULL | `new_nocni_odber` | — | True | — | `29549931bc6dcc03` |
| `vodomery_gap_terminal_delta_repair_aud_old_nocni_odber_not_null` | NOT NULL | `old_nocni_odber` | — | True | — | `4b23b8adfd4b245e` |
| `vodomery_gap_terminal_delta_repair_audit_created_at_not_null` | NOT NULL | `created_at` | — | True | — | `2af743a020ee4a60` |
| `vodomery_gap_terminal_delta_repair_audit_current_objem_not_null` | NOT NULL | `current_objem` | — | True | — | `21fe6fc05d92445d` |
| `vodomery_gap_terminal_delta_repair_audit_date_not_null` | NOT NULL | `date` | — | True | — | `4bf4db2f2298b301` |
| `vodomery_gap_terminal_delta_repair_audit_identifikace_not_null` | NOT NULL | `identifikace` | — | True | — | `9790c65f6a970a78` |
| `vodomery_gap_terminal_delta_repair_audit_new_delta_not_null` | NOT NULL | `new_delta` | — | True | — | `7a6375768bc20e44` |
| `vodomery_gap_terminal_delta_repair_audit_pkey` | PK | `repair_batch, row_id` | — | True | — | `ed5ec04baae70ed7` |
| `vodomery_gap_terminal_delta_repair_audit_repair_batch_not_null` | NOT NULL | `repair_batch` | — | True | — | `c01d57d30fc1c5d0` |
| `vodomery_gap_terminal_delta_repair_audit_row_id_not_null` | NOT NULL | `row_id` | — | True | — | `26a6b46f93761399` |
| `vodomery_gap_terminal_delta_repair_audit_zdroj_not_null` | NOT NULL | `zdroj` | — | True | — | `aa63d2cc4f1b3d11` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `vodomery_gap_terminal_delta_repair_audit_pkey` | `btree` | `repair_batch, row_id` | True | True | True | — |

### `monitoring.vodomery_model_selection_candidates`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `id` | `integer` | True | — | — | `2a6e4e4b137983bc` |
| `selection_run_id` | `integer` | True | — | — | — |
| `model_version` | `integer` | True | — | — | — |
| `model_name` | `character varying(100)` | True | — | — | — |
| `validation_total_count` | `integer` | True | — | — | — |
| `matched_validation_count` | `integer` | True | — | — | — |
| `coverage` | `double precision` | True | — | — | — |
| `mae` | `double precision` | False | — | — | — |
| `rmse` | `double precision` | False | — | — | — |
| `bias` | `double precision` | False | — | — | — |
| `profile_count` | `integer` | True | — | — | `5feceb66ffc86f38` |
| `selected` | `boolean` | True | — | — | `fcbcf165908dd18a` |
| `created_at` | `timestamp without time zone` | True | — | — | `28a4dae0461e17af` |
| `model_key` | `character varying(80)` | False | — | — | — |
| `training_window_months` | `integer` | False | — | — | — |
| `validation_window_months` | `integer` | False | — | — | — |
| `selection_enabled` | `boolean` | True | — | — | `b5bea41b6c623f7c` |
| `rolling_backtest_fold_count` | `integer` | True | — | — | `5feceb66ffc86f38` |
| `rolling_validation_total_count` | `integer` | False | — | — | — |
| `rolling_matched_validation_count` | `integer` | False | — | — | — |
| `rolling_coverage` | `double precision` | False | — | — | — |
| `rolling_mae` | `double precision` | False | — | — | — |
| `rolling_rmse` | `double precision` | False | — | — | — |
| `rolling_bias` | `double precision` | False | — | — | — |
| `rolling_wape` | `double precision` | False | — | — | — |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `uq_model_selection_candidate_run_version` | UNIQUE | `selection_run_id, model_version` | — | True | — | `fd628b13f76f71df` |
| `vodomery_model_selection_ca_rolling_backtest_fold_coun_not_null` | NOT NULL | `rolling_backtest_fold_count` | — | True | — | `0999dd3f097e8435` |
| `vodomery_model_selection_cand_matched_validation_count_not_null` | NOT NULL | `matched_validation_count` | — | True | — | `499222465466df36` |
| `vodomery_model_selection_candid_validation_total_count_not_null` | NOT NULL | `validation_total_count` | — | True | — | `6e78749b899a1756` |
| `vodomery_model_selection_candidates_coverage_not_null` | NOT NULL | `coverage` | — | True | — | `d9a07e05c288e47d` |
| `vodomery_model_selection_candidates_created_at_not_null` | NOT NULL | `created_at` | — | True | — | `2af743a020ee4a60` |
| `vodomery_model_selection_candidates_id_not_null` | NOT NULL | `id` | — | True | — | `6d7506d8233cbea9` |
| `vodomery_model_selection_candidates_model_name_not_null` | NOT NULL | `model_name` | — | True | — | `93c2e00c34e1be41` |
| `vodomery_model_selection_candidates_model_version_not_null` | NOT NULL | `model_version` | — | True | — | `7d73c393191b4b7f` |
| `vodomery_model_selection_candidates_pkey` | PK | `id` | — | True | — | `8c8464f42472e42e` |
| `vodomery_model_selection_candidates_profile_count_not_null` | NOT NULL | `profile_count` | — | True | — | `ed0bea8009a3db24` |
| `vodomery_model_selection_candidates_selected_not_null` | NOT NULL | `selected` | — | True | — | `6fefce6b9889b5cb` |
| `vodomery_model_selection_candidates_selection_enabled_not_null` | NOT NULL | `selection_enabled` | — | True | — | `d83033db409bb41f` |
| `vodomery_model_selection_candidates_selection_run_id_fkey` | FK | `selection_run_id` | `monitoring.vodomery_model_selection_runs(id)` | True | DELETE CASCADE; UPDATE NO ACTION | `d8514f1b579fa863` |
| `vodomery_model_selection_candidates_selection_run_id_not_null` | NOT NULL | `selection_run_id` | — | True | — | `8278edae1d2341fa` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `ix_model_selection_candidates_run` | `btree` | `selection_run_id` | False | False | True | — |
| `ix_model_selection_candidates_selected` | `btree` | `selected` | False | False | True | — |
| `uq_model_selection_candidate_run_version` | `btree` | `selection_run_id, model_version` | True | False | True | — |
| `vodomery_model_selection_candidates_pkey` | `btree` | `id` | True | True | True | — |

Triggery včetně interních FK triggerů:

| Název | Čas | Událost | Úroveň | Režim | Interní | Funkce | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `RI_ConstraintTrigger_c_64880` | AFTER | INSERT | ROW | `O` | True | `pg_catalog.RI_FKey_check_ins()` | `c8cfd2354c5db896` |
| `RI_ConstraintTrigger_c_64881` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_check_upd()` | `0c05f6e2398a7eef` |

### `monitoring.vodomery_model_selection_device_candidates`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `id` | `integer` | True | — | — | `7ae75d1cf8505df9` |
| `selection_run_id` | `integer` | True | — | — | — |
| `identifikace` | `character varying(250)` | True | — | — | — |
| `model_version` | `integer` | True | — | — | — |
| `model_key` | `character varying(80)` | False | — | — | — |
| `model_name` | `character varying(100)` | True | — | — | — |
| `selection_enabled` | `boolean` | True | — | — | `b5bea41b6c623f7c` |
| `rolling_backtest_fold_count` | `integer` | True | — | — | `5feceb66ffc86f38` |
| `rolling_validation_total_count` | `integer` | True | — | — | `5feceb66ffc86f38` |
| `rolling_matched_validation_count` | `integer` | True | — | — | `5feceb66ffc86f38` |
| `rolling_coverage` | `double precision` | True | — | — | `5feceb66ffc86f38` |
| `rolling_mae` | `double precision` | False | — | — | — |
| `rolling_rmse` | `double precision` | False | — | — | — |
| `rolling_bias` | `double precision` | False | — | — | — |
| `rolling_wape` | `double precision` | False | — | — | — |
| `best_for_identifier` | `boolean` | True | — | — | `fcbcf165908dd18a` |
| `created_at` | `timestamp without time zone` | True | — | — | `28a4dae0461e17af` |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `uq_model_selection_device_candidate_run_model_ident` | UNIQUE | `selection_run_id, model_version, identifikace` | — | True | — | `6515762e9f33a276` |
| `vodomery_model_selection_de_rolling_backtest_fold_coun_not_null` | NOT NULL | `rolling_backtest_fold_count` | — | True | — | `0999dd3f097e8435` |
| `vodomery_model_selection_de_rolling_matched_validation_not_null` | NOT NULL | `rolling_matched_validation_count` | — | True | — | `02df55a51d6732b1` |
| `vodomery_model_selection_de_rolling_validation_total_c_not_null` | NOT NULL | `rolling_validation_total_count` | — | True | — | `68049a90861d968d` |
| `vodomery_model_selection_device_ca_best_for_identifier_not_null` | NOT NULL | `best_for_identifier` | — | True | — | `9a2538a180b35214` |
| `vodomery_model_selection_device_cand_selection_enabled_not_null` | NOT NULL | `selection_enabled` | — | True | — | `d83033db409bb41f` |
| `vodomery_model_selection_device_candi_rolling_coverage_not_null` | NOT NULL | `rolling_coverage` | — | True | — | `ce3e52eeb7f4e57c` |
| `vodomery_model_selection_device_candi_selection_run_id_not_null` | NOT NULL | `selection_run_id` | — | True | — | `8278edae1d2341fa` |
| `vodomery_model_selection_device_candidat_model_version_not_null` | NOT NULL | `model_version` | — | True | — | `7d73c393191b4b7f` |
| `vodomery_model_selection_device_candidate_identifikace_not_null` | NOT NULL | `identifikace` | — | True | — | `9790c65f6a970a78` |
| `vodomery_model_selection_device_candidate_selection_run_id_fkey` | FK | `selection_run_id` | `monitoring.vodomery_model_selection_runs(id)` | True | DELETE CASCADE; UPDATE NO ACTION | `d8514f1b579fa863` |
| `vodomery_model_selection_device_candidates_created_at_not_null` | NOT NULL | `created_at` | — | True | — | `2af743a020ee4a60` |
| `vodomery_model_selection_device_candidates_id_not_null` | NOT NULL | `id` | — | True | — | `6d7506d8233cbea9` |
| `vodomery_model_selection_device_candidates_model_name_not_null` | NOT NULL | `model_name` | — | True | — | `93c2e00c34e1be41` |
| `vodomery_model_selection_device_candidates_pkey` | PK | `id` | — | True | — | `8c8464f42472e42e` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `ix_model_selection_device_candidates_best` | `btree` | `selection_run_id, best_for_identifier` | False | False | True | — |
| `ix_model_selection_device_candidates_ident` | `btree` | `identifikace` | False | False | True | — |
| `ix_model_selection_device_candidates_run` | `btree` | `selection_run_id` | False | False | True | — |
| `uq_model_selection_device_candidate_run_model_ident` | `btree` | `selection_run_id, model_version, identifikace` | True | False | True | — |
| `vodomery_model_selection_device_candidates_pkey` | `btree` | `id` | True | True | True | — |

Triggery včetně interních FK triggerů:

| Název | Čas | Událost | Úroveň | Režim | Interní | Funkce | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `RI_ConstraintTrigger_c_98235` | AFTER | INSERT | ROW | `O` | True | `pg_catalog.RI_FKey_check_ins()` | `7be33fc01fd0489e` |
| `RI_ConstraintTrigger_c_98236` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_check_upd()` | `4865e35df4a915f9` |

### `monitoring.vodomery_model_selection_runs`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `id` | `integer` | True | — | — | `772fe33e6a669239` |
| `train_start` | `timestamp without time zone` | True | — | — | — |
| `train_end` | `timestamp without time zone` | True | — | — | — |
| `validation_start` | `timestamp without time zone` | True | — | — | — |
| `validation_end` | `timestamp without time zone` | True | — | — | — |
| `deploy_start` | `timestamp without time zone` | True | — | — | — |
| `deploy_end` | `timestamp without time zone` | True | — | — | — |
| `selected_model_version` | `integer` | True | — | — | — |
| `selected_model_name` | `character varying(100)` | True | — | — | — |
| `created_at` | `timestamp without time zone` | True | — | — | `28a4dae0461e17af` |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `vodomery_model_selection_runs_created_at_not_null` | NOT NULL | `created_at` | — | True | — | `2af743a020ee4a60` |
| `vodomery_model_selection_runs_deploy_end_not_null` | NOT NULL | `deploy_end` | — | True | — | `95d8c629503d7394` |
| `vodomery_model_selection_runs_deploy_start_not_null` | NOT NULL | `deploy_start` | — | True | — | `7182a62d02c7ce41` |
| `vodomery_model_selection_runs_id_not_null` | NOT NULL | `id` | — | True | — | `6d7506d8233cbea9` |
| `vodomery_model_selection_runs_pkey` | PK | `id` | — | True | — | `8c8464f42472e42e` |
| `vodomery_model_selection_runs_selected_model_name_not_null` | NOT NULL | `selected_model_name` | — | True | — | `5d14b1913b7ce9dd` |
| `vodomery_model_selection_runs_selected_model_version_not_null` | NOT NULL | `selected_model_version` | — | True | — | `f614b9917531766c` |
| `vodomery_model_selection_runs_train_end_not_null` | NOT NULL | `train_end` | — | True | — | `92632de8a43bfb9b` |
| `vodomery_model_selection_runs_train_start_not_null` | NOT NULL | `train_start` | — | True | — | `54f052f89a930255` |
| `vodomery_model_selection_runs_validation_end_not_null` | NOT NULL | `validation_end` | — | True | — | `2dd8bdfc4addbd48` |
| `vodomery_model_selection_runs_validation_start_not_null` | NOT NULL | `validation_start` | — | True | — | `1a49e4a8b45d1159` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `ix_model_selection_runs_created` | `btree` | `created_at` | False | False | True | — |
| `vodomery_model_selection_runs_pkey` | `btree` | `id` | True | True | True | — |

Triggery včetně interních FK triggerů:

| Název | Čas | Událost | Úroveň | Režim | Interní | Funkce | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `RI_ConstraintTrigger_a_64878` | AFTER | DELETE | ROW | `O` | True | `pg_catalog.RI_FKey_cascade_del()` | `451ca78bb5595beb` |
| `RI_ConstraintTrigger_a_64879` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_noaction_upd()` | `f69aa52b304885d8` |
| `RI_ConstraintTrigger_a_98233` | AFTER | DELETE | ROW | `O` | True | `pg_catalog.RI_FKey_cascade_del()` | `3c7385b959420ca2` |
| `RI_ConstraintTrigger_a_98234` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_noaction_upd()` | `68badddcd83760c5` |

### `monitoring.vodomery_model_validation_metrics`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `id` | `integer` | True | — | — | `0fc5fc3073979473` |
| `run_id` | `integer` | True | — | — | — |
| `model_version` | `integer` | True | — | — | — |
| `identifikace` | `character varying(250)` | True | — | — | — |
| `strategy_key` | `character varying(50)` | True | — | — | — |
| `validation_total_count` | `integer` | True | — | — | — |
| `matched_validation_count` | `integer` | True | — | — | — |
| `coverage` | `double precision` | True | — | — | — |
| `mae` | `double precision` | True | — | — | — |
| `rmse` | `double precision` | True | — | — | — |
| `bias` | `double precision` | True | — | — | — |
| `selected` | `boolean` | True | — | — | `fcbcf165908dd18a` |
| `created_at` | `timestamp without time zone` | True | — | — | `28a4dae0461e17af` |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `uq_validation_metric_run_ident_strategy` | UNIQUE | `run_id, identifikace, strategy_key` | — | True | — | `056d122746c5b7a8` |
| `vodomery_model_validation_met_matched_validation_count_not_null` | NOT NULL | `matched_validation_count` | — | True | — | `499222465466df36` |
| `vodomery_model_validation_metri_validation_total_count_not_null` | NOT NULL | `validation_total_count` | — | True | — | `6e78749b899a1756` |
| `vodomery_model_validation_metrics_bias_not_null` | NOT NULL | `bias` | — | True | — | `f3ec5331ab3c0566` |
| `vodomery_model_validation_metrics_coverage_not_null` | NOT NULL | `coverage` | — | True | — | `d9a07e05c288e47d` |
| `vodomery_model_validation_metrics_created_at_not_null` | NOT NULL | `created_at` | — | True | — | `2af743a020ee4a60` |
| `vodomery_model_validation_metrics_id_not_null` | NOT NULL | `id` | — | True | — | `6d7506d8233cbea9` |
| `vodomery_model_validation_metrics_identifikace_not_null` | NOT NULL | `identifikace` | — | True | — | `9790c65f6a970a78` |
| `vodomery_model_validation_metrics_mae_not_null` | NOT NULL | `mae` | — | True | — | `613d38b7b81b6ab3` |
| `vodomery_model_validation_metrics_model_version_not_null` | NOT NULL | `model_version` | — | True | — | `7d73c393191b4b7f` |
| `vodomery_model_validation_metrics_pkey` | PK | `id` | — | True | — | `8c8464f42472e42e` |
| `vodomery_model_validation_metrics_rmse_not_null` | NOT NULL | `rmse` | — | True | — | `7149714f4d1cafa8` |
| `vodomery_model_validation_metrics_run_id_fkey` | FK | `run_id` | `monitoring.vodomery_model_validation_runs(id)` | True | DELETE CASCADE; UPDATE NO ACTION | `17a208f2a39fb157` |
| `vodomery_model_validation_metrics_run_id_not_null` | NOT NULL | `run_id` | — | True | — | `ed20263d01b7a1f5` |
| `vodomery_model_validation_metrics_selected_not_null` | NOT NULL | `selected` | — | True | — | `6fefce6b9889b5cb` |
| `vodomery_model_validation_metrics_strategy_key_not_null` | NOT NULL | `strategy_key` | — | True | — | `758fe229185a0ac5` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `ix_validation_metric_model_selected` | `btree` | `model_version, selected` | False | False | True | — |
| `ix_validation_metric_run` | `btree` | `run_id` | False | False | True | — |
| `uq_validation_metric_run_ident_strategy` | `btree` | `run_id, identifikace, strategy_key` | True | False | True | — |
| `vodomery_model_validation_metrics_pkey` | `btree` | `id` | True | True | True | — |

Triggery včetně interních FK triggerů:

| Název | Čas | Událost | Úroveň | Režim | Interní | Funkce | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `RI_ConstraintTrigger_c_64832` | AFTER | INSERT | ROW | `O` | True | `pg_catalog.RI_FKey_check_ins()` | `d11b3da8c338a58f` |
| `RI_ConstraintTrigger_c_64833` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_check_upd()` | `5ef0d8c08dc987bf` |

### `monitoring.vodomery_model_validation_runs`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `id` | `integer` | True | — | — | `8c7046da8d122b49` |
| `model_version` | `integer` | True | — | — | — |
| `train_start` | `timestamp without time zone` | True | — | — | — |
| `train_end` | `timestamp without time zone` | True | — | — | — |
| `validation_start` | `timestamp without time zone` | True | — | — | — |
| `validation_end` | `timestamp without time zone` | True | — | — | — |
| `deploy_start` | `timestamp without time zone` | True | — | — | — |
| `deploy_end` | `timestamp without time zone` | True | — | — | — |
| `selected_device_count` | `integer` | True | — | — | `5feceb66ffc86f38` |
| `inserted_profile_count` | `integer` | True | — | — | `5feceb66ffc86f38` |
| `created_at` | `timestamp without time zone` | True | — | — | `28a4dae0461e17af` |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `vodomery_model_validation_runs_created_at_not_null` | NOT NULL | `created_at` | — | True | — | `2af743a020ee4a60` |
| `vodomery_model_validation_runs_deploy_end_not_null` | NOT NULL | `deploy_end` | — | True | — | `95d8c629503d7394` |
| `vodomery_model_validation_runs_deploy_start_not_null` | NOT NULL | `deploy_start` | — | True | — | `7182a62d02c7ce41` |
| `vodomery_model_validation_runs_id_not_null` | NOT NULL | `id` | — | True | — | `6d7506d8233cbea9` |
| `vodomery_model_validation_runs_inserted_profile_count_not_null` | NOT NULL | `inserted_profile_count` | — | True | — | `4ab5a32d580a5b27` |
| `vodomery_model_validation_runs_model_version_not_null` | NOT NULL | `model_version` | — | True | — | `7d73c393191b4b7f` |
| `vodomery_model_validation_runs_pkey` | PK | `id` | — | True | — | `8c8464f42472e42e` |
| `vodomery_model_validation_runs_selected_device_count_not_null` | NOT NULL | `selected_device_count` | — | True | — | `3ed4fbc4592268f2` |
| `vodomery_model_validation_runs_train_end_not_null` | NOT NULL | `train_end` | — | True | — | `92632de8a43bfb9b` |
| `vodomery_model_validation_runs_train_start_not_null` | NOT NULL | `train_start` | — | True | — | `54f052f89a930255` |
| `vodomery_model_validation_runs_validation_end_not_null` | NOT NULL | `validation_end` | — | True | — | `2dd8bdfc4addbd48` |
| `vodomery_model_validation_runs_validation_start_not_null` | NOT NULL | `validation_start` | — | True | — | `1a49e4a8b45d1159` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `ix_model_validation_runs_model_created` | `btree` | `model_version, created_at` | False | False | True | — |
| `vodomery_model_validation_runs_pkey` | `btree` | `id` | True | True | True | — |

Triggery včetně interních FK triggerů:

| Název | Čas | Událost | Úroveň | Režim | Interní | Funkce | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `RI_ConstraintTrigger_a_64830` | AFTER | DELETE | ROW | `O` | True | `pg_catalog.RI_FKey_cascade_del()` | `b78ae53a687656b8` |
| `RI_ConstraintTrigger_a_64831` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_noaction_upd()` | `02a1cd587d42ee7a` |

### `monitoring.vodomery_outlier_email_deliveries`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `id` | `integer` | True | — | — | `fc5d6c391f4da810` |
| `review_id` | `integer` | True | — | — | — |
| `identifikace` | `character varying(250)` | True | — | — | — |
| `review_date` | `timestamp without time zone` | True | — | — | — |
| `zdroj` | `character varying(20)` | True | — | — | — |
| `detection_kind` | `character varying(20)` | True | — | — | — |
| `recipient_email` | `character varying(250)` | True | — | — | — |
| `summary_group_key` | `character varying(100)` | False | — | — | — |
| `status` | `character varying(20)` | True | — | — | `41d1536a4094d362` |
| `error_message` | `text` | False | — | — | — |
| `created_at` | `timestamp without time zone` | True | — | — | `28a4dae0461e17af` |
| `sent_at` | `timestamp without time zone` | False | — | — | — |
| `rule_id` | `integer` | False | — | — | — |
| `severity` | `character varying(20)` | True | — | — | `c577bf7702e6fae3` |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `ck_outlier_email_delivery_status_valid` | CHECK | `status` | — | True | — | `dd34fd270fe97a3c` |
| `uq_outlier_email_delivery_review_rule_recipient` | UNIQUE | `review_id, rule_id, recipient_email` | — | True | — | `67c8e1a43256e705` |
| `vodomery_outlier_email_deliveries_created_at_not_null` | NOT NULL | `created_at` | — | True | — | `2af743a020ee4a60` |
| `vodomery_outlier_email_deliveries_detection_kind_not_null` | NOT NULL | `detection_kind` | — | True | — | `2a0df71d24133e86` |
| `vodomery_outlier_email_deliveries_id_not_null` | NOT NULL | `id` | — | True | — | `6d7506d8233cbea9` |
| `vodomery_outlier_email_deliveries_identifikace_not_null` | NOT NULL | `identifikace` | — | True | — | `9790c65f6a970a78` |
| `vodomery_outlier_email_deliveries_pkey` | PK | `id` | — | True | — | `8c8464f42472e42e` |
| `vodomery_outlier_email_deliveries_recipient_email_not_null` | NOT NULL | `recipient_email` | — | True | — | `9a6d9806f60dd6fc` |
| `vodomery_outlier_email_deliveries_review_date_not_null` | NOT NULL | `review_date` | — | True | — | `8648c4c5c64deb06` |
| `vodomery_outlier_email_deliveries_review_id_fkey` | FK | `review_id` | `monitoring.vodomery_outlier_reviews(id)` | True | DELETE CASCADE; UPDATE NO ACTION | `7cce73fdbb5177d1` |
| `vodomery_outlier_email_deliveries_review_id_not_null` | NOT NULL | `review_id` | — | True | — | `51c5a6f20fd4f640` |
| `vodomery_outlier_email_deliveries_rule_id_fkey` | FK | `rule_id` | `monitoring.vodomery_alert_rules(id)` | True | DELETE SET NULL; UPDATE NO ACTION | `18425f218fce8b6c` |
| `vodomery_outlier_email_deliveries_severity_not_null` | NOT NULL | `severity` | — | True | — | `ca336ff2da487c6e` |
| `vodomery_outlier_email_deliveries_status_not_null` | NOT NULL | `status` | — | True | — | `777d325c7cfc2c75` |
| `vodomery_outlier_email_deliveries_zdroj_not_null` | NOT NULL | `zdroj` | — | True | — | `aa63d2cc4f1b3d11` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `ix_outlier_email_delivery_recipient_created` | `btree` | `recipient_email, created_at` | False | False | True | — |
| `ix_outlier_email_delivery_status` | `btree` | `status` | False | False | True | — |
| `uq_outlier_email_delivery_review_rule_recipient` | `btree` | `review_id, rule_id, recipient_email` | True | False | True | — |
| `vodomery_outlier_email_deliveries_pkey` | `btree` | `id` | True | True | True | — |

Triggery včetně interních FK triggerů:

| Název | Čas | Událost | Úroveň | Režim | Interní | Funkce | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `RI_ConstraintTrigger_c_168497` | AFTER | INSERT | ROW | `O` | True | `pg_catalog.RI_FKey_check_ins()` | `6cb7c18e5a5424c6` |
| `RI_ConstraintTrigger_c_168498` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_check_upd()` | `4049ef97a1df228b` |
| `RI_ConstraintTrigger_c_65407` | AFTER | INSERT | ROW | `O` | True | `pg_catalog.RI_FKey_check_ins()` | `487cf48cd65304a1` |
| `RI_ConstraintTrigger_c_65408` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_check_upd()` | `9b01cdcc7b9bd525` |

### `monitoring.vodomery_outlier_reviews`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `id` | `integer` | True | — | — | `a5c5870270318305` |
| `identifikace` | `character varying(250)` | True | — | — | — |
| `date` | `timestamp without time zone` | True | — | — | — |
| `zdroj` | `character varying(20)` | True | — | — | — |
| `source_recid` | `bigint` | False | — | — | — |
| `seriove_cislo` | `character varying(250)` | True | — | — | — |
| `interval_minutes` | `integer` | True | — | — | — |
| `detection_kind` | `character varying(20)` | True | — | — | — |
| `current_objem` | `double precision` | True | — | — | — |
| `baseline_objem` | `double precision` | False | — | — | — |
| `baseline_date` | `timestamp without time zone` | False | — | — | — |
| `candidate_delta` | `double precision` | True | — | — | — |
| `threshold_delta` | `double precision` | False | — | — | — |
| `sample_size` | `integer` | False | — | — | — |
| `median_delta` | `double precision` | False | — | — | — |
| `p90_delta` | `double precision` | False | — | — | — |
| `p99_delta` | `double precision` | False | — | — | — |
| `std_delta` | `double precision` | False | — | — | — |
| `review_status` | `character varying(30)` | True | — | — | `41d1536a4094d362` |
| `review_note` | `text` | False | — | — | — |
| `reviewed_by` | `character varying(100)` | False | — | — | — |
| `reviewed_at` | `timestamp without time zone` | False | — | — | — |
| `created_at` | `timestamp without time zone` | True | — | — | `28a4dae0461e17af` |
| `next_baseline_objem` | `double precision` | False | — | — | — |
| `next_baseline_date` | `timestamp without time zone` | False | — | — | — |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `ck_outlier_review_detection_kind_valid` | CHECK | `detection_kind` | — | True | — | `d7e24539a389401a` |
| `ck_outlier_review_status_valid` | CHECK | `review_status` | — | True | — | `6630ca7d53b15028` |
| `uq_outlier_review_ident_date_source` | UNIQUE | `identifikace, date, zdroj` | — | True | — | `fa82e5096cd35ef2` |
| `vodomery_outlier_reviews_candidate_delta_not_null` | NOT NULL | `candidate_delta` | — | True | — | `ded53df5243ed22f` |
| `vodomery_outlier_reviews_created_at_not_null` | NOT NULL | `created_at` | — | True | — | `2af743a020ee4a60` |
| `vodomery_outlier_reviews_current_objem_not_null` | NOT NULL | `current_objem` | — | True | — | `21fe6fc05d92445d` |
| `vodomery_outlier_reviews_date_not_null` | NOT NULL | `date` | — | True | — | `4bf4db2f2298b301` |
| `vodomery_outlier_reviews_detection_kind_not_null` | NOT NULL | `detection_kind` | — | True | — | `2a0df71d24133e86` |
| `vodomery_outlier_reviews_id_not_null` | NOT NULL | `id` | — | True | — | `6d7506d8233cbea9` |
| `vodomery_outlier_reviews_identifikace_not_null` | NOT NULL | `identifikace` | — | True | — | `9790c65f6a970a78` |
| `vodomery_outlier_reviews_interval_minutes_not_null` | NOT NULL | `interval_minutes` | — | True | — | `0b48c83589c51d38` |
| `vodomery_outlier_reviews_pkey` | PK | `id` | — | True | — | `8c8464f42472e42e` |
| `vodomery_outlier_reviews_review_status_not_null` | NOT NULL | `review_status` | — | True | — | `58db041c3e4fe1f7` |
| `vodomery_outlier_reviews_seriove_cislo_not_null` | NOT NULL | `seriove_cislo` | — | True | — | `7ccc8ed73663d4e5` |
| `vodomery_outlier_reviews_zdroj_not_null` | NOT NULL | `zdroj` | — | True | — | `aa63d2cc4f1b3d11` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `ix_outlier_review_ident_date` | `btree` | `identifikace, date` | False | False | True | — |
| `ix_outlier_review_status_date` | `btree` | `review_status, date` | False | False | True | — |
| `uq_outlier_review_ident_date_source` | `btree` | `identifikace, date, zdroj` | True | False | True | — |
| `vodomery_outlier_reviews_pkey` | `btree` | `id` | True | True | True | — |

Triggery včetně interních FK triggerů:

| Název | Čas | Událost | Úroveň | Režim | Interní | Funkce | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `RI_ConstraintTrigger_a_65405` | AFTER | DELETE | ROW | `O` | True | `pg_catalog.RI_FKey_cascade_del()` | `17f8562cda3ea983` |
| `RI_ConstraintTrigger_a_65406` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_noaction_upd()` | `9fd6365db3138986` |

### `monitoring.vodomery_scoring_state`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `model_version` | `integer` | True | — | — | `dc88d51565318219` |
| `last_measurement_id` | `bigint` | True | — | — | — |
| `updated_at` | `timestamp without time zone` | True | — | — | `28a4dae0461e17af` |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `vodomery_scoring_state_last_measurement_id_not_null` | NOT NULL | `last_measurement_id` | — | True | — | `29c041bc827fc2ac` |
| `vodomery_scoring_state_model_version_not_null` | NOT NULL | `model_version` | — | True | — | `7d73c393191b4b7f` |
| `vodomery_scoring_state_pkey` | PK | `model_version` | — | True | — | `6b86795fd2ce0e26` |
| `vodomery_scoring_state_updated_at_not_null` | NOT NULL | `updated_at` | — | True | — | `85acee4d0e8f8bc3` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `vodomery_scoring_state_pkey` | `btree` | `model_version` | True | True | True | — |

### `monitoring.posledni_mereni_kalorimetry`

Typ: **view**; vlastník: `tra`; definice SQL: SHA-256 `b0c616d79a5bb1a1`; zdrojové relace: `monitoring.Mereni_kalorimetry_vse`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `id` | `bigint` | False | — | — | — |
| `date` | `timestamp without time zone` | False | — | — | — |
| `identifikace` | `character varying(250)` | False | — | — | — |
| `spotreba_energie` | `double precision` | False | — | — | — |

### `monitoring.posledni_mereni_manometry`

Typ: **view**; vlastník: `tra`; definice SQL: SHA-256 `06d854a2efc2e8ad`; zdrojové relace: `monitoring.Mereni_manometry_vse`, `mssql.Zarizeni_manometry`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `id` | `bigint` | False | — | — | — |
| `date` | `timestamp without time zone` | False | — | — | — |
| `identifikace` | `character varying(250)` | False | — | — | — |
| `hodnota` | `double precision` | False | — | — | — |

### `monitoring.posledni_mereni_plynomery`

Typ: **view**; vlastník: `tra`; definice SQL: SHA-256 `49b5e769a9ec090e`; zdrojové relace: `monitoring.Mereni_plynomery_vse`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `id` | `integer` | False | — | — | — |
| `date` | `timestamp without time zone` | False | — | — | — |
| `identifikace` | `character varying(250)` | False | — | — | — |
| `objem` | `double precision` | False | — | — | — |

### `monitoring.posledni_mereni_vodomery`

Typ: **view**; vlastník: `tra`; definice SQL: SHA-256 `d79dd00605ba5954`; zdrojové relace: `monitoring.Mereni_vodomery_vse`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `id` | `integer` | False | — | — | — |
| `date` | `timestamp without time zone` | False | — | — | — |
| `identifikace` | `character varying(250)` | False | — | — | — |
| `objem` | `double precision` | False | — | — | — |

### `monitoring.Mereni_elektromery_vse_id_seq`

Typ: **sequence**; vlastník: `tra`.

| Datový typ | Start | Krok | Min | Max | Cache | Cyklus | Vlastněný sloupec |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `integer` | 1 | 1 | 1 | 2147483647 | 1 | False | `monitoring.Mereni_elektromery_vse.id` |

### `monitoring.Mereni_kalorimetry_vse_id_seq`

Typ: **sequence**; vlastník: `tra`.

| Datový typ | Start | Krok | Min | Max | Cache | Cyklus | Vlastněný sloupec |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `bigint` | 1 | 1 | 1 | 9223372036854775807 | 1 | False | `monitoring.Mereni_kalorimetry_vse.id` |

### `monitoring.Mereni_manometry_vse_id_seq`

Typ: **sequence**; vlastník: `tra`.

| Datový typ | Start | Krok | Min | Max | Cache | Cyklus | Vlastněný sloupec |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `bigint` | 1 | 1 | 1 | 9223372036854775807 | 1 | False | `monitoring.Mereni_manometry_vse.id` |

### `monitoring.Mereni_plynomery_vse_id_seq`

Typ: **sequence**; vlastník: `tra`.

| Datový typ | Start | Krok | Min | Max | Cache | Cyklus | Vlastněný sloupec |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `integer` | 1 | 1 | 1 | 2147483647 | 1 | False | `monitoring.Mereni_plynomery_vse.id` |

### `monitoring.Mereni_vodomery_vse_id_seq`

Typ: **sequence**; vlastník: `tra`.

| Datový typ | Start | Krok | Min | Max | Cache | Cyklus | Vlastněný sloupec |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `integer` | 1 | 1 | 1 | 2147483647 | 1 | False | `monitoring.Mereni_vodomery_vse.id` |

### `monitoring.elektromery_binary_config_time_repair_audit_audit_id_seq`

Typ: **sequence**; vlastník: `tra`.

| Datový typ | Start | Krok | Min | Max | Cache | Cyklus | Vlastněný sloupec |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `bigint` | 1 | 1 | 1 | 9223372036854775807 | 1 | False | `monitoring.elektromery_binary_config_time_repair_audit.audit_id` |

### `monitoring.elektromery_binary_time_repair_audit_audit_id_seq`

Typ: **sequence**; vlastník: `tra`.

| Datový typ | Start | Krok | Min | Max | Cache | Cyklus | Vlastněný sloupec |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `bigint` | 1 | 1 | 1 | 9223372036854775807 | 1 | False | `monitoring.elektromery_binary_time_repair_audit.audit_id` |

### `monitoring.elektromery_softlink_gap_delta_repair_audit_audit_id_seq`

Typ: **sequence**; vlastník: `tra`.

| Datový typ | Start | Krok | Min | Max | Cache | Cyklus | Vlastněný sloupec |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `bigint` | 1 | 1 | 1 | 9223372036854775807 | 1 | False | `monitoring.elektromery_softlink_gap_delta_repair_audit.audit_id` |

### `monitoring.historie_vetvi_scvk_id_seq`

Typ: **sequence**; vlastník: `tra`.

| Datový typ | Start | Krok | Min | Max | Cache | Cyklus | Vlastněný sloupec |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `bigint` | 1 | 1 | 1 | 9223372036854775807 | 1 | False | `monitoring.historie_vetvi_scvk.id` |

### `monitoring.kalorimetry_anomaly_events_id_seq`

Typ: **sequence**; vlastník: `tra`.

| Datový typ | Start | Krok | Min | Max | Cache | Cyklus | Vlastněný sloupec |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `integer` | 1 | 1 | 1 | 2147483647 | 1 | False | `monitoring.kalorimetry_anomaly_events.id` |

### `monitoring.kalorimetry_anomaly_profiles_id_seq`

Typ: **sequence**; vlastník: `tra`.

| Datový typ | Start | Krok | Min | Max | Cache | Cyklus | Vlastněný sloupec |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `integer` | 1 | 1 | 1 | 2147483647 | 1 | False | `monitoring.kalorimetry_anomaly_profiles.id` |

### `monitoring.kalorimetry_anomaly_scores_id_seq`

Typ: **sequence**; vlastník: `tra`.

| Datový typ | Start | Krok | Min | Max | Cache | Cyklus | Vlastněný sloupec |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `integer` | 1 | 1 | 1 | 2147483647 | 1 | False | `monitoring.kalorimetry_anomaly_scores.id` |

### `monitoring.kalorimetry_event_engine_state_model_version_seq`

Typ: **sequence**; vlastník: `tra`.

| Datový typ | Start | Krok | Min | Max | Cache | Cyklus | Vlastněný sloupec |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `integer` | 1 | 1 | 1 | 2147483647 | 1 | False | `monitoring.kalorimetry_event_engine_state.model_version` |

### `monitoring.kalorimetry_event_state_id_seq`

Typ: **sequence**; vlastník: `tra`.

| Datový typ | Start | Krok | Min | Max | Cache | Cyklus | Vlastněný sloupec |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `integer` | 1 | 1 | 1 | 2147483647 | 1 | False | `monitoring.kalorimetry_event_state.id` |

### `monitoring.kalorimetry_model_selection_runs_id_seq`

Typ: **sequence**; vlastník: `tra`.

| Datový typ | Start | Krok | Min | Max | Cache | Cyklus | Vlastněný sloupec |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `integer` | 1 | 1 | 1 | 2147483647 | 1 | False | `monitoring.kalorimetry_model_selection_runs.id` |

### `monitoring.kalorimetry_model_validation_metrics_id_seq`

Typ: **sequence**; vlastník: `tra`.

| Datový typ | Start | Krok | Min | Max | Cache | Cyklus | Vlastněný sloupec |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `integer` | 1 | 1 | 1 | 2147483647 | 1 | False | `monitoring.kalorimetry_model_validation_metrics.id` |

### `monitoring.kalorimetry_model_validation_runs_id_seq`

Typ: **sequence**; vlastník: `tra`.

| Datový typ | Start | Krok | Min | Max | Cache | Cyklus | Vlastněný sloupec |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `integer` | 1 | 1 | 1 | 2147483647 | 1 | False | `monitoring.kalorimetry_model_validation_runs.id` |

### `monitoring.kalorimetry_outlier_reviews_id_seq`

Typ: **sequence**; vlastník: `tra`.

| Datový typ | Start | Krok | Min | Max | Cache | Cyklus | Vlastněný sloupec |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `integer` | 1 | 1 | 1 | 2147483647 | 1 | False | `monitoring.kalorimetry_outlier_reviews.id` |

### `monitoring.kalorimetry_scoring_state_model_version_seq`

Typ: **sequence**; vlastník: `tra`.

| Datový typ | Start | Krok | Min | Max | Cache | Cyklus | Vlastněný sloupec |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `integer` | 1 | 1 | 1 | 2147483647 | 1 | False | `monitoring.kalorimetry_scoring_state.model_version` |

### `monitoring.kalorimetry_weather_model_profiles_id_seq`

Typ: **sequence**; vlastník: `tra`.

| Datový typ | Start | Krok | Min | Max | Cache | Cyklus | Vlastněný sloupec |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `integer` | 1 | 1 | 1 | 2147483647 | 1 | False | `monitoring.kalorimetry_weather_model_profiles.id` |

### `monitoring.plynomery_alert_deliveries_id_seq`

Typ: **sequence**; vlastník: `tra`.

| Datový typ | Start | Krok | Min | Max | Cache | Cyklus | Vlastněný sloupec |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `integer` | 1 | 1 | 1 | 2147483647 | 1 | False | `monitoring.plynomery_alert_deliveries.id` |

### `monitoring.plynomery_alert_rules_id_seq`

Typ: **sequence**; vlastník: `tra`.

| Datový typ | Start | Krok | Min | Max | Cache | Cyklus | Vlastněný sloupec |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `integer` | 1 | 1 | 1 | 2147483647 | 1 | False | `monitoring.plynomery_alert_rules.id` |

### `monitoring.plynomery_anomaly_events_id_seq`

Typ: **sequence**; vlastník: `tra`.

| Datový typ | Start | Krok | Min | Max | Cache | Cyklus | Vlastněný sloupec |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `integer` | 1 | 1 | 1 | 2147483647 | 1 | False | `monitoring.plynomery_anomaly_events.id` |

### `monitoring.plynomery_anomaly_profiles_id_seq`

Typ: **sequence**; vlastník: `tra`.

| Datový typ | Start | Krok | Min | Max | Cache | Cyklus | Vlastněný sloupec |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `integer` | 1 | 1 | 1 | 2147483647 | 1 | False | `monitoring.plynomery_anomaly_profiles.id` |

### `monitoring.plynomery_anomaly_scores_id_seq`

Typ: **sequence**; vlastník: `tra`.

| Datový typ | Start | Krok | Min | Max | Cache | Cyklus | Vlastněný sloupec |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `integer` | 1 | 1 | 1 | 2147483647 | 1 | False | `monitoring.plynomery_anomaly_scores.id` |

### `monitoring.plynomery_event_engine_state_id_seq`

Typ: **sequence**; vlastník: `tra`.

| Datový typ | Start | Krok | Min | Max | Cache | Cyklus | Vlastněný sloupec |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `integer` | 1 | 1 | 1 | 2147483647 | 1 | False | `monitoring.plynomery_event_engine_state.id` |

### `monitoring.plynomery_event_state_id_seq`

Typ: **sequence**; vlastník: `tra`.

| Datový typ | Start | Krok | Min | Max | Cache | Cyklus | Vlastněný sloupec |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `integer` | 1 | 1 | 1 | 2147483647 | 1 | False | `monitoring.plynomery_event_state.id` |

### `monitoring.plynomery_fakturacni_odecty_id_seq`

Typ: **sequence**; vlastník: `tra`.

| Datový typ | Start | Krok | Min | Max | Cache | Cyklus | Vlastněný sloupec |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `integer` | 1 | 1 | 1 | 2147483647 | 1 | False | `monitoring.plynomery_fakturacni_odecty.id` |

### `monitoring.plynomery_model_selection_candidates_id_seq`

Typ: **sequence**; vlastník: `tra`.

| Datový typ | Start | Krok | Min | Max | Cache | Cyklus | Vlastněný sloupec |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `integer` | 1 | 1 | 1 | 2147483647 | 1 | False | `monitoring.plynomery_model_selection_candidates.id` |

### `monitoring.plynomery_model_selection_runs_id_seq`

Typ: **sequence**; vlastník: `tra`.

| Datový typ | Start | Krok | Min | Max | Cache | Cyklus | Vlastněný sloupec |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `integer` | 1 | 1 | 1 | 2147483647 | 1 | False | `monitoring.plynomery_model_selection_runs.id` |

### `monitoring.plynomery_outlier_email_deliveries_id_seq`

Typ: **sequence**; vlastník: `tra`.

| Datový typ | Start | Krok | Min | Max | Cache | Cyklus | Vlastněný sloupec |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `integer` | 1 | 1 | 1 | 2147483647 | 1 | False | `monitoring.plynomery_outlier_email_deliveries.id` |

### `monitoring.plynomery_outlier_reviews_id_seq`

Typ: **sequence**; vlastník: `tra`.

| Datový typ | Start | Krok | Min | Max | Cache | Cyklus | Vlastněný sloupec |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `integer` | 1 | 1 | 1 | 2147483647 | 1 | False | `monitoring.plynomery_outlier_reviews.id` |

### `monitoring.plynomery_scoring_state_model_version_seq`

Typ: **sequence**; vlastník: `tra`.

| Datový typ | Start | Krok | Min | Max | Cache | Cyklus | Vlastněný sloupec |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `integer` | 1 | 1 | 1 | 2147483647 | 1 | False | `monitoring.plynomery_scoring_state.model_version` |

### `monitoring.plynomery_weather_model_profiles_id_seq`

Typ: **sequence**; vlastník: `tra`.

| Datový typ | Start | Krok | Min | Max | Cache | Cyklus | Vlastněný sloupec |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `integer` | 1 | 1 | 1 | 2147483647 | 1 | False | `monitoring.plynomery_weather_model_profiles.id` |

### `monitoring.prediction_backfill_candidate_metrics_id_seq`

Typ: **sequence**; vlastník: `tra`.

| Datový typ | Start | Krok | Min | Max | Cache | Cyklus | Vlastněný sloupec |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `bigint` | 1 | 1 | 1 | 9223372036854775807 | 1 | False | `monitoring.prediction_backfill_candidate_metrics.id` |

### `monitoring.prediction_profile_snapshots_id_seq`

Typ: **sequence**; vlastník: `tra`.

| Datový typ | Start | Krok | Min | Max | Cache | Cyklus | Vlastněný sloupec |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `bigint` | 1 | 1 | 1 | 9223372036854775807 | 1 | False | `monitoring.prediction_profile_snapshots.id` |

### `monitoring.prediction_selected_model_snapshots_id_seq`

Typ: **sequence**; vlastník: `tra`.

| Datový typ | Start | Krok | Min | Max | Cache | Cyklus | Vlastněný sloupec |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `integer` | 1 | 1 | 1 | 2147483647 | 1 | False | `monitoring.prediction_selected_model_snapshots.id` |

### `monitoring.vodomery_alert_deliveries_id_seq`

Typ: **sequence**; vlastník: `tra`.

| Datový typ | Start | Krok | Min | Max | Cache | Cyklus | Vlastněný sloupec |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `integer` | 1 | 1 | 1 | 2147483647 | 1 | False | `monitoring.vodomery_alert_deliveries.id` |

### `monitoring.vodomery_alert_rules_id_seq`

Typ: **sequence**; vlastník: `tra`.

| Datový typ | Start | Krok | Min | Max | Cache | Cyklus | Vlastněný sloupec |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `integer` | 1 | 1 | 1 | 2147483647 | 1 | False | `monitoring.vodomery_alert_rules.id` |

### `monitoring.vodomery_anomaly_events_id_seq`

Typ: **sequence**; vlastník: `tra`.

| Datový typ | Start | Krok | Min | Max | Cache | Cyklus | Vlastněný sloupec |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `integer` | 1 | 1 | 1 | 2147483647 | 1 | False | `monitoring.vodomery_anomaly_events.id` |

### `monitoring.vodomery_anomaly_profiles_id_seq`

Typ: **sequence**; vlastník: `tra`.

| Datový typ | Start | Krok | Min | Max | Cache | Cyklus | Vlastněný sloupec |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `integer` | 1 | 1 | 1 | 2147483647 | 1 | False | `monitoring.vodomery_anomaly_profiles.id` |

### `monitoring.vodomery_anomaly_scores_id_seq`

Typ: **sequence**; vlastník: `tra`.

| Datový typ | Start | Krok | Min | Max | Cache | Cyklus | Vlastněný sloupec |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `integer` | 1 | 1 | 1 | 2147483647 | 1 | False | `monitoring.vodomery_anomaly_scores.id` |

### `monitoring.vodomery_event_engine_state_id_seq`

Typ: **sequence**; vlastník: `tra`.

| Datový typ | Start | Krok | Min | Max | Cache | Cyklus | Vlastněný sloupec |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `integer` | 1 | 1 | 1 | 2147483647 | 1 | False | `monitoring.vodomery_event_engine_state.id` |

### `monitoring.vodomery_event_state_id_seq`

Typ: **sequence**; vlastník: `tra`.

| Datový typ | Start | Krok | Min | Max | Cache | Cyklus | Vlastněný sloupec |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `integer` | 1 | 1 | 1 | 2147483647 | 1 | False | `monitoring.vodomery_event_state.id` |

### `monitoring.vodomery_model_selection_candidates_id_seq`

Typ: **sequence**; vlastník: `tra`.

| Datový typ | Start | Krok | Min | Max | Cache | Cyklus | Vlastněný sloupec |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `integer` | 1 | 1 | 1 | 2147483647 | 1 | False | `monitoring.vodomery_model_selection_candidates.id` |

### `monitoring.vodomery_model_selection_device_candidates_id_seq`

Typ: **sequence**; vlastník: `tra`.

| Datový typ | Start | Krok | Min | Max | Cache | Cyklus | Vlastněný sloupec |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `integer` | 1 | 1 | 1 | 2147483647 | 1 | False | `monitoring.vodomery_model_selection_device_candidates.id` |

### `monitoring.vodomery_model_selection_runs_id_seq`

Typ: **sequence**; vlastník: `tra`.

| Datový typ | Start | Krok | Min | Max | Cache | Cyklus | Vlastněný sloupec |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `integer` | 1 | 1 | 1 | 2147483647 | 1 | False | `monitoring.vodomery_model_selection_runs.id` |

### `monitoring.vodomery_model_validation_metrics_id_seq`

Typ: **sequence**; vlastník: `tra`.

| Datový typ | Start | Krok | Min | Max | Cache | Cyklus | Vlastněný sloupec |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `integer` | 1 | 1 | 1 | 2147483647 | 1 | False | `monitoring.vodomery_model_validation_metrics.id` |

### `monitoring.vodomery_model_validation_runs_id_seq`

Typ: **sequence**; vlastník: `tra`.

| Datový typ | Start | Krok | Min | Max | Cache | Cyklus | Vlastněný sloupec |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `integer` | 1 | 1 | 1 | 2147483647 | 1 | False | `monitoring.vodomery_model_validation_runs.id` |

### `monitoring.vodomery_outlier_email_deliveries_id_seq`

Typ: **sequence**; vlastník: `tra`.

| Datový typ | Start | Krok | Min | Max | Cache | Cyklus | Vlastněný sloupec |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `integer` | 1 | 1 | 1 | 2147483647 | 1 | False | `monitoring.vodomery_outlier_email_deliveries.id` |

### `monitoring.vodomery_outlier_reviews_id_seq`

Typ: **sequence**; vlastník: `tra`.

| Datový typ | Start | Krok | Min | Max | Cache | Cyklus | Vlastněný sloupec |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `integer` | 1 | 1 | 1 | 2147483647 | 1 | False | `monitoring.vodomery_outlier_reviews.id` |

### `monitoring.vodomery_scoring_state_model_version_seq`

Typ: **sequence**; vlastník: `tra`.

| Datový typ | Start | Krok | Min | Max | Cache | Cyklus | Vlastněný sloupec |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `integer` | 1 | 1 | 1 | 2147483647 | 1 | False | `monitoring.vodomery_scoring_state.model_version` |

### Typy, enumy a domény

| Název | Druh | Základní typ | Enum hodnoty | Rozšíření |
| --- | --- | --- | --- | --- |
| — | — | — | — | — |

### Funkce, procedury a agregáty

| Signatura | Druh | Vrací | Jazyk | Volatilita | SECURITY DEFINER | Vlastník | Rozšíření | Zdroj SHA-256 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| — | — | — | — | — | — | — | — | — |

## Schéma `mssql`

### `mssql.Zarizeni_elektromery`

Typ: **foreign table**; vlastník: `tra`; foreign server: `mssql_server`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `fid` | `bigint` | False | — | — | — |
| `identifikace` | `character varying(250)` | False | — | — | — |
| `seriove_cislo` | `bigint` | False | — | — | — |
| `softlink_id` | `bigint` | False | — | — | — |
| `EAN` | `bigint` | False | — | — | — |
| `pozice` | `character varying(250)` | False | — | — | — |
| `podruzny` | `character varying(250)` | False | — | — | — |
| `mistnost` | `character varying(250)` | False | — | — | — |
| `umisteni` | `character varying(250)` | False | — | — | — |
| `napaji` | `character varying(250)` | False | — | — | — |
| `koncovy_odberatel` | `character varying(250)` | False | — | — | — |
| `platnost_cejchu` | `timestamp without time zone` | False | — | — | — |
| `jistic` | `character varying(250)` | False | — | — | — |
| `typ_merice` | `character varying(250)` | False | — | — | — |
| `rozvadec` | `character varying(250)` | False | — | — | — |
| `typ_tarifu` | `character varying(250)` | False | — | — | — |
| `platnost_od` | `timestamp without time zone` | False | — | — | — |
| `platnost_do` | `timestamp without time zone` | False | — | — | — |
| `plomb` | `character varying(250)` | False | — | — | — |
| `mis_id` | `bigint` | False | — | — | — |
| `met_id` | `bigint` | False | — | — | — |
| `foto` | `character varying(550)` | False | — | — | — |

### `mssql.Zarizeni_kalorimetry`

Typ: **foreign table**; vlastník: `tra`; foreign server: `mssql_server`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `fid` | `bigint` | False | — | — | — |
| `identifikace` | `character varying(250)` | False | — | — | — |
| `seriove_cislo` | `bigint` | False | — | — | — |
| `MBUS` | `bigint` | False | — | — | — |
| `objekt` | `character varying(250)` | False | — | — | — |
| `mistnost` | `character varying(250)` | False | — | — | — |
| `umisteni` | `character varying(250)` | False | — | — | — |
| `napaji` | `character varying(250)` | False | — | — | — |
| `zdroj` | `character varying(250)` | False | — | — | — |
| `zdroj_mereni` | `character varying(250)` | False | — | — | — |
| `koncovy_odberatel` | `character varying(250)` | False | — | — | — |
| `platnost_cejchu` | `timestamp without time zone` | False | — | — | — |
| `patro` | `character varying(10)` | False | — | — | — |
| `poznamka_kalorimetry` | `character varying(250)` | False | — | — | — |
| `foto` | `character varying(550)` | False | — | — | — |
| `node_id` | `bigint` | False | — | — | — |

### `mssql.Zarizeni_manometry`

Typ: **foreign table**; vlastník: `tra`; foreign server: `mssql_server`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `fid` | `bigint` | False | — | — | — |
| `seriove_cislo` | `character varying` | False | — | — | — |
| `identifikace` | `character varying(250)` | False | — | — | — |
| `objekt` | `character varying(10)` | False | — | — | — |
| `mistnost` | `character varying(10)` | False | — | — | — |
| `foto` | `character varying(550)` | False | — | — | — |
| `patro` | `character varying(10)` | False | — | — | — |
| `vetev` | `character varying(30)` | False | — | — | — |
| `node_id` | `bigint` | False | — | — | — |

### `mssql.Zarizeni_plynomery`

Typ: **foreign table**; vlastník: `tra`; foreign server: `mssql_server`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `fid` | `bigint` | False | — | — | — |
| `identifikace` | `character varying(250)` | False | — | — | — |
| `seriove_cislo` | `character varying(250)` | False | — | — | — |
| `MBUS` | `character varying(250)` | False | — | — | — |
| `pozice` | `character varying(250)` | False | — | — | — |
| `podruzny` | `character varying(250)` | False | — | — | — |
| `mistnost` | `character varying(250)` | False | — | — | — |
| `objekt` | `character varying(50)` | False | — | — | — |
| `umisteni` | `character varying(250)` | False | — | — | — |
| `napaji` | `character varying(250)` | False | — | — | — |
| `koncovy_odberatel` | `character varying(250)` | False | — | — | — |
| `platnost_cejchu` | `timestamp without time zone` | False | — | — | — |
| `poznamka_plynomery` | `character varying(250)` | False | — | — | — |
| `patro` | `character varying(10)` | False | — | — | — |
| `foto` | `character varying(550)` | False | — | — | — |
| `node_id` | `bigint` | False | — | — | — |

### `mssql.Zarizeni_vodomery`

Typ: **foreign table**; vlastník: `tra`; foreign server: `mssql_server`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `fid` | `bigint` | False | — | — | — |
| `identifikace` | `character varying(250)` | False | — | — | — |
| `seriove_cislo` | `character varying(250)` | False | — | — | — |
| `MBUS` | `character varying(250)` | False | — | — | — |
| `pozice` | `character varying(250)` | False | — | — | — |
| `podruzny` | `character varying(250)` | False | — | — | — |
| `mistnost` | `character varying(250)` | False | — | — | — |
| `objekt` | `character varying(50)` | False | — | — | — |
| `umisteni` | `character varying(250)` | False | — | — | — |
| `napaji` | `character varying(250)` | False | — | — | — |
| `koncovy_odberatel` | `character varying(250)` | False | — | — | — |
| `platnost_cejchu` | `timestamp without time zone` | False | — | — | — |
| `redukcni_ventil` | `character varying(250)` | False | — | — | — |
| `filtr` | `character varying(250)` | False | — | — | — |
| `poznamka_vodomery` | `character varying(250)` | False | — | — | — |
| `patro` | `character varying(10)` | False | — | — | — |
| `foto` | `character varying(550)` | False | — | — | — |
| `vetev` | `character varying(100)` | False | — | — | — |
| `node_id` | `bigint` | False | — | — | — |

### Typy, enumy a domény

| Název | Druh | Základní typ | Enum hodnoty | Rozšíření |
| --- | --- | --- | --- | --- |
| — | — | — | — | — |

### Funkce, procedury a agregáty

| Signatura | Druh | Vrací | Jazyk | Volatilita | SECURITY DEFINER | Vlastník | Rozšíření | Zdroj SHA-256 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `ogr_fdw_drivers()` | function | `text[]` | `c` | immutable | False | `postadmin` | `ogr_fdw` | `35f76f3f02bea0f4` |
| `ogr_fdw_handler()` | function | `fdw_handler` | `c` | volatile | False | `postadmin` | `ogr_fdw` | `6ef8cf56c850be90` |
| `ogr_fdw_validator(text[], oid)` | function | `void` | `c` | volatile | False | `postadmin` | `ogr_fdw` | `fbe2c4986c66da75` |
| `ogr_fdw_version()` | function | `text` | `c` | immutable | False | `postadmin` | `ogr_fdw` | `09ac1e19526cf34e` |

## Schéma `postgis`

### `postgis.spatial_ref_sys`

Typ: **table**; vlastník: `postadmin`; rozšíření: `postgis`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `srid` | `integer` | True | — | — | — |
| `auth_name` | `character varying(256)` | False | — | — | — |
| `auth_srid` | `integer` | False | — | — | — |
| `srtext` | `character varying(2048)` | False | — | — | — |
| `proj4text` | `character varying(2048)` | False | — | — | — |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `spatial_ref_sys_pkey` | PK | `srid` | — | True | — | `cf5b74f9b513f70e` |
| `spatial_ref_sys_srid_check` | CHECK | `srid` | — | True | — | `122106330e99994a` |
| `spatial_ref_sys_srid_not_null` | NOT NULL | `srid` | — | True | — | `ec490e842165e463` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `spatial_ref_sys_pkey` | `btree` | `srid` | True | True | True | — |

### `postgis.geography_columns`

Typ: **view**; vlastník: `postadmin`; rozšíření: `postgis`; definice SQL: SHA-256 `ed8cb0641edebc89`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `f_table_catalog` | `name` | False | — | — | — |
| `f_table_schema` | `name` | False | — | — | — |
| `f_table_name` | `name` | False | — | — | — |
| `f_geography_column` | `name` | False | — | — | — |
| `coord_dimension` | `integer` | False | — | — | — |
| `srid` | `integer` | False | — | — | — |
| `type` | `text` | False | — | — | — |

### `postgis.geometry_columns`

Typ: **view**; vlastník: `postadmin`; rozšíření: `postgis`; definice SQL: SHA-256 `eeaa81cb3f4447f1`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `f_table_catalog` | `character varying(256)` | False | — | — | — |
| `f_table_schema` | `name` | False | — | — | — |
| `f_table_name` | `name` | False | — | — | — |
| `f_geometry_column` | `name` | False | — | — | — |
| `coord_dimension` | `integer` | False | — | — | — |
| `srid` | `integer` | False | — | — | — |
| `type` | `character varying(30)` | False | — | — | — |

Custom rules:

| Název | DDL SHA-256 |
| --- | --- |
| `geometry_columns_delete` | `d340008a6ef06c7b` |
| `geometry_columns_insert` | `8016410aa1ff4bd0` |
| `geometry_columns_update` | `cf0f83802ba31779` |

### Typy, enumy a domény

| Název | Druh | Základní typ | Enum hodnoty | Rozšíření |
| --- | --- | --- | --- | --- |
| `box2d` | `b` | — | — | `postgis` |
| `box2df` | `b` | — | — | `postgis` |
| `box3d` | `b` | — | — | `postgis` |
| `geography` | `b` | — | — | `postgis` |
| `geometry` | `b` | — | — | `postgis` |
| `gidx` | `b` | — | — | `postgis` |
| `spheroid` | `b` | — | — | `postgis` |

### Funkce, procedury a agregáty

| Signatura | Druh | Vrací | Jazyk | Volatilita | SECURITY DEFINER | Vlastník | Rozšíření | Zdroj SHA-256 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `_postgis_deprecate(oldname text, newname text, version text)` | function | `void` | `plpgsql` | immutable | False | `postadmin` | `postgis` | `bbd95f5c2e499367` |
| `_postgis_index_extent(tbl regclass, col text)` | function | `postgis.box2d` | `c` | stable | False | `postadmin` | `postgis` | `6f1f9171d995175f` |
| `_postgis_join_selectivity(regclass, text, regclass, text, text)` | function | `double precision` | `c` | volatile | False | `postadmin` | `postgis` | `1141bfd4a49ab8f2` |
| `_postgis_pgsql_version()` | function | `text` | `sql` | stable | False | `postadmin` | `postgis` | `740cbec21b5ed744` |
| `_postgis_scripts_pgsql_version()` | function | `text` | `sql` | immutable | False | `postadmin` | `postgis` | `b8c2330878086ae7` |
| `_postgis_selectivity(tbl regclass, att_name text, geom postgis.geometry, mode text)` | function | `double precision` | `c` | volatile | False | `postadmin` | `postgis` | `9c0095eb182ba667` |
| `_postgis_stats(tbl regclass, att_name text, text)` | function | `text` | `c` | volatile | False | `postadmin` | `postgis` | `6a2635c2eb54f84f` |
| `_st_3ddfullywithin(geom1 postgis.geometry, geom2 postgis.geometry, double precision)` | function | `boolean` | `c` | immutable | False | `postadmin` | `postgis` | `eb4f93b8f6f98054` |
| `_st_3ddwithin(geom1 postgis.geometry, geom2 postgis.geometry, double precision)` | function | `boolean` | `c` | immutable | False | `postadmin` | `postgis` | `d57ae5539d254ce8` |
| `_st_3dintersects(geom1 postgis.geometry, geom2 postgis.geometry)` | function | `boolean` | `c` | immutable | False | `postadmin` | `postgis` | `f7647147d832c1ae` |
| `_st_asgml(integer, postgis.geometry, integer, integer, text, text)` | function | `text` | `c` | immutable | False | `postadmin` | `postgis` | `a723edca1dad976f` |
| `_st_asx3d(integer, postgis.geometry, integer, integer, text)` | function | `text` | `c` | immutable | False | `postadmin` | `postgis` | `a8646c28d47e549a` |
| `_st_bestsrid(postgis.geography)` | function | `integer` | `c` | immutable | False | `postadmin` | `postgis` | `dbf4388309ceb159` |
| `_st_bestsrid(postgis.geography, postgis.geography)` | function | `integer` | `c` | immutable | False | `postadmin` | `postgis` | `dbf4388309ceb159` |
| `_st_contains(geom1 postgis.geometry, geom2 postgis.geometry)` | function | `boolean` | `c` | immutable | False | `postadmin` | `postgis` | `05284e5438b45a46` |
| `_st_containsproperly(geom1 postgis.geometry, geom2 postgis.geometry)` | function | `boolean` | `c` | immutable | False | `postadmin` | `postgis` | `62d2ba844c6efdf9` |
| `_st_coveredby(geog1 postgis.geography, geog2 postgis.geography)` | function | `boolean` | `c` | immutable | False | `postadmin` | `postgis` | `33347cf2e70df400` |
| `_st_coveredby(geom1 postgis.geometry, geom2 postgis.geometry)` | function | `boolean` | `c` | immutable | False | `postadmin` | `postgis` | `00d21fd20db33010` |
| `_st_covers(geog1 postgis.geography, geog2 postgis.geography)` | function | `boolean` | `c` | immutable | False | `postadmin` | `postgis` | `2585a6a24bc321c1` |
| `_st_covers(geom1 postgis.geometry, geom2 postgis.geometry)` | function | `boolean` | `c` | immutable | False | `postadmin` | `postgis` | `b7a8b863d8bbabe3` |
| `_st_crosses(geom1 postgis.geometry, geom2 postgis.geometry)` | function | `boolean` | `c` | immutable | False | `postadmin` | `postgis` | `514fa022bd224f13` |
| `_st_dfullywithin(geom1 postgis.geometry, geom2 postgis.geometry, double precision)` | function | `boolean` | `c` | immutable | False | `postadmin` | `postgis` | `e778056eb35b1123` |
| `_st_distancetree(postgis.geography, postgis.geography)` | function | `double precision` | `sql` | immutable | False | `postadmin` | `postgis` | `54186997f8d4644a` |
| `_st_distancetree(postgis.geography, postgis.geography, double precision, boolean)` | function | `double precision` | `c` | immutable | False | `postadmin` | `postgis` | `ca1f03d82de9bfb0` |
| `_st_distanceuncached(postgis.geography, postgis.geography)` | function | `double precision` | `sql` | immutable | False | `postadmin` | `postgis` | `68886ce5c560fd34` |
| `_st_distanceuncached(postgis.geography, postgis.geography, boolean)` | function | `double precision` | `sql` | immutable | False | `postadmin` | `postgis` | `0c8f4fd5aa3e912f` |
| `_st_distanceuncached(postgis.geography, postgis.geography, double precision, boolean)` | function | `double precision` | `c` | immutable | False | `postadmin` | `postgis` | `aad162377873d593` |
| `_st_dwithin(geog1 postgis.geography, geog2 postgis.geography, tolerance double precision, use_spheroid boolean)` | function | `boolean` | `c` | immutable | False | `postadmin` | `postgis` | `2dfdac6ce294b4db` |
| `_st_dwithin(geom1 postgis.geometry, geom2 postgis.geometry, double precision)` | function | `boolean` | `c` | immutable | False | `postadmin` | `postgis` | `106d7321850ab098` |
| `_st_dwithinuncached(postgis.geography, postgis.geography, double precision)` | function | `boolean` | `sql` | immutable | False | `postadmin` | `postgis` | `0f013df2a8f8d710` |
| `_st_dwithinuncached(postgis.geography, postgis.geography, double precision, boolean)` | function | `boolean` | `c` | immutable | False | `postadmin` | `postgis` | `3945bbefb7fe4778` |
| `_st_equals(geom1 postgis.geometry, geom2 postgis.geometry)` | function | `boolean` | `c` | immutable | False | `postadmin` | `postgis` | `b4d93ab05d2cd87c` |
| `_st_expand(postgis.geography, double precision)` | function | `postgis.geography` | `c` | immutable | False | `postadmin` | `postgis` | `b048fc0e1915bc38` |
| `_st_geomfromgml(text, integer)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `711a7d5c9b712a86` |
| `_st_intersects(geom1 postgis.geometry, geom2 postgis.geometry)` | function | `boolean` | `c` | immutable | False | `postadmin` | `postgis` | `d9761bc02320220d` |
| `_st_linecrossingdirection(line1 postgis.geometry, line2 postgis.geometry)` | function | `integer` | `c` | immutable | False | `postadmin` | `postgis` | `b38167cf441dc59d` |
| `_st_longestline(geom1 postgis.geometry, geom2 postgis.geometry)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `d1da637f9ae439f7` |
| `_st_maxdistance(geom1 postgis.geometry, geom2 postgis.geometry)` | function | `double precision` | `c` | immutable | False | `postadmin` | `postgis` | `896c37b668181a75` |
| `_st_orderingequals(geom1 postgis.geometry, geom2 postgis.geometry)` | function | `boolean` | `c` | immutable | False | `postadmin` | `postgis` | `c598f26e429af09a` |
| `_st_overlaps(geom1 postgis.geometry, geom2 postgis.geometry)` | function | `boolean` | `c` | immutable | False | `postadmin` | `postgis` | `4bf21bf747dcea17` |
| `_st_pointoutside(postgis.geography)` | function | `postgis.geography` | `c` | immutable | False | `postadmin` | `postgis` | `94b08ec7a8f6341f` |
| `_st_sortablehash(geom postgis.geometry)` | function | `bigint` | `c` | immutable | False | `postadmin` | `postgis` | `ac6394a94f603233` |
| `_st_touches(geom1 postgis.geometry, geom2 postgis.geometry)` | function | `boolean` | `c` | immutable | False | `postadmin` | `postgis` | `6e80bd6ec6d7a214` |
| `_st_voronoi(g1 postgis.geometry, clip postgis.geometry, tolerance double precision, return_polygons boolean)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `f401b222fadd4312` |
| `_st_within(geom1 postgis.geometry, geom2 postgis.geometry)` | function | `boolean` | `sql` | immutable | False | `postadmin` | `postgis` | `d6031df0cfc4eb47` |
| `addgeometrycolumn(catalog_name character varying, schema_name character varying, table_name character varying, column_name character varying, new_srid_in integer, new_type character varying, new_dim integer, use_typmod boolean)` | function | `text` | `plpgsql` | volatile | False | `postadmin` | `postgis` | `0e1e2cc325c5a0d6` |
| `addgeometrycolumn(schema_name character varying, table_name character varying, column_name character varying, new_srid integer, new_type character varying, new_dim integer, use_typmod boolean)` | function | `text` | `plpgsql` | stable | False | `postadmin` | `postgis` | `26e85a85fe98a22d` |
| `addgeometrycolumn(table_name character varying, column_name character varying, new_srid integer, new_type character varying, new_dim integer, use_typmod boolean)` | function | `text` | `plpgsql` | volatile | False | `postadmin` | `postgis` | `bc934a65cdafc1b7` |
| `box(postgis.box3d)` | function | `box` | `c` | immutable | False | `postadmin` | `postgis` | `4f5f20183852dd9a` |
| `box(postgis.geometry)` | function | `box` | `c` | immutable | False | `postadmin` | `postgis` | `032905c8c5578196` |
| `box2d(postgis.box3d)` | function | `postgis.box2d` | `c` | immutable | False | `postadmin` | `postgis` | `03b3702ad51bf4ae` |
| `box2d(postgis.geometry)` | function | `postgis.box2d` | `c` | immutable | False | `postadmin` | `postgis` | `e9676939942da821` |
| `box2d_in(cstring)` | function | `postgis.box2d` | `c` | immutable | False | `postadmin` | `postgis` | `3e5c228388e6409e` |
| `box2d_out(postgis.box2d)` | function | `cstring` | `c` | immutable | False | `postadmin` | `postgis` | `8e7600cc30aae0f1` |
| `box2df_in(cstring)` | function | `postgis.box2df` | `c` | immutable | False | `postadmin` | `postgis` | `c8dc536eb95f5d15` |
| `box2df_out(postgis.box2df)` | function | `cstring` | `c` | immutable | False | `postadmin` | `postgis` | `e7d9a7fa7b049f5d` |
| `box3d(postgis.box2d)` | function | `postgis.box3d` | `c` | immutable | False | `postadmin` | `postgis` | `8316bec437c29531` |
| `box3d(postgis.geometry)` | function | `postgis.box3d` | `c` | immutable | False | `postadmin` | `postgis` | `51e8d52ab85cb45a` |
| `box3d_in(cstring)` | function | `postgis.box3d` | `c` | immutable | False | `postadmin` | `postgis` | `8fb5eb823cc56e20` |
| `box3d_out(postgis.box3d)` | function | `cstring` | `c` | immutable | False | `postadmin` | `postgis` | `232a533b5f80ab4f` |
| `box3dtobox(postgis.box3d)` | function | `box` | `c` | immutable | False | `postadmin` | `postgis` | `4f5f20183852dd9a` |
| `bytea(postgis.geography)` | function | `bytea` | `c` | immutable | False | `postadmin` | `postgis` | `d92952c42be87a3c` |
| `bytea(postgis.geometry)` | function | `bytea` | `c` | immutable | False | `postadmin` | `postgis` | `d92952c42be87a3c` |
| `contains_2d(postgis.box2df, postgis.box2df)` | function | `boolean` | `c` | immutable | False | `postadmin` | `postgis` | `560c9b8422ba800d` |
| `contains_2d(postgis.box2df, postgis.geometry)` | function | `boolean` | `c` | immutable | False | `postadmin` | `postgis` | `82e169f311cd3e9e` |
| `contains_2d(postgis.geometry, postgis.box2df)` | function | `boolean` | `sql` | immutable | False | `postadmin` | `postgis` | `993df10bf915b6e2` |
| `dropgeometrycolumn(catalog_name character varying, schema_name character varying, table_name character varying, column_name character varying)` | function | `text` | `plpgsql` | volatile | False | `postadmin` | `postgis` | `3cb8a2255e9d71ee` |
| `dropgeometrycolumn(schema_name character varying, table_name character varying, column_name character varying)` | function | `text` | `plpgsql` | volatile | False | `postadmin` | `postgis` | `ec29d153910ff70b` |
| `dropgeometrycolumn(table_name character varying, column_name character varying)` | function | `text` | `plpgsql` | volatile | False | `postadmin` | `postgis` | `73265fb0f93ea014` |
| `dropgeometrytable(catalog_name character varying, schema_name character varying, table_name character varying)` | function | `text` | `plpgsql` | volatile | False | `postadmin` | `postgis` | `83c7191f609fdab5` |
| `dropgeometrytable(schema_name character varying, table_name character varying)` | function | `text` | `sql` | volatile | False | `postadmin` | `postgis` | `1b8d7e7f41d8d8bf` |
| `dropgeometrytable(table_name character varying)` | function | `text` | `sql` | volatile | False | `postadmin` | `postgis` | `081484cc7df42476` |
| `equals(geom1 postgis.geometry, geom2 postgis.geometry)` | function | `boolean` | `c` | immutable | False | `postadmin` | `postgis` | `b4d93ab05d2cd87c` |
| `find_srid(character varying, character varying, character varying)` | function | `integer` | `plpgsql` | stable | False | `postadmin` | `postgis` | `8d1414050789672a` |
| `geog_brin_inclusion_add_value(internal, internal, internal, internal)` | function | `boolean` | `c` | volatile | False | `postadmin` | `postgis` | `b3d411fdb8811540` |
| `geog_brin_inclusion_merge(internal, internal)` | function | `internal` | `c` | volatile | False | `postadmin` | `postgis` | `bea798b0f8a268c9` |
| `geography(bytea)` | function | `postgis.geography` | `c` | immutable | False | `postadmin` | `postgis` | `a41ba368ec869b89` |
| `geography(postgis.geography, integer, boolean)` | function | `postgis.geography` | `c` | immutable | False | `postadmin` | `postgis` | `d99f489763ccbd35` |
| `geography(postgis.geometry)` | function | `postgis.geography` | `c` | immutable | False | `postadmin` | `postgis` | `befcdb2adf620a2e` |
| `geography_analyze(internal)` | function | `boolean` | `c` | volatile | False | `postadmin` | `postgis` | `9f048ccb0a66d549` |
| `geography_cmp(postgis.geography, postgis.geography)` | function | `integer` | `c` | immutable | False | `postadmin` | `postgis` | `030a7bd0feae27a7` |
| `geography_distance_knn(postgis.geography, postgis.geography)` | function | `double precision` | `c` | immutable | False | `postadmin` | `postgis` | `7c98a312e820fbe9` |
| `geography_eq(postgis.geography, postgis.geography)` | function | `boolean` | `c` | immutable | False | `postadmin` | `postgis` | `c3a0941e720920d1` |
| `geography_ge(postgis.geography, postgis.geography)` | function | `boolean` | `c` | immutable | False | `postadmin` | `postgis` | `31d56b56ef51a8e0` |
| `geography_gist_compress(internal)` | function | `internal` | `c` | volatile | False | `postadmin` | `postgis` | `859a2092b6b53ff2` |
| `geography_gist_consistent(internal, postgis.geography, integer)` | function | `boolean` | `c` | volatile | False | `postadmin` | `postgis` | `5e8c2b431e32d8d7` |
| `geography_gist_decompress(internal)` | function | `internal` | `c` | volatile | False | `postadmin` | `postgis` | `aa5b7b3da482e689` |
| `geography_gist_distance(internal, postgis.geography, integer)` | function | `double precision` | `c` | volatile | False | `postadmin` | `postgis` | `de36bc905e067cbf` |
| `geography_gist_penalty(internal, internal, internal)` | function | `internal` | `c` | volatile | False | `postadmin` | `postgis` | `2e9c7df273f9db9c` |
| `geography_gist_picksplit(internal, internal)` | function | `internal` | `c` | volatile | False | `postadmin` | `postgis` | `b060886316343565` |
| `geography_gist_same(postgis.box2d, postgis.box2d, internal)` | function | `internal` | `c` | volatile | False | `postadmin` | `postgis` | `a6e8b14c4cb81f79` |
| `geography_gist_union(bytea, internal)` | function | `internal` | `c` | volatile | False | `postadmin` | `postgis` | `de5944af396760bd` |
| `geography_gt(postgis.geography, postgis.geography)` | function | `boolean` | `c` | immutable | False | `postadmin` | `postgis` | `759503ad537c9a2a` |
| `geography_in(cstring, oid, integer)` | function | `postgis.geography` | `c` | immutable | False | `postadmin` | `postgis` | `1f82a9fce32c4c3b` |
| `geography_le(postgis.geography, postgis.geography)` | function | `boolean` | `c` | immutable | False | `postadmin` | `postgis` | `25dfd6451df4513d` |
| `geography_lt(postgis.geography, postgis.geography)` | function | `boolean` | `c` | immutable | False | `postadmin` | `postgis` | `d1c968060606ea77` |
| `geography_out(postgis.geography)` | function | `cstring` | `c` | immutable | False | `postadmin` | `postgis` | `0de0222f7de9721d` |
| `geography_overlaps(postgis.geography, postgis.geography)` | function | `boolean` | `c` | immutable | False | `postadmin` | `postgis` | `cf922fafc8e6e04b` |
| `geography_recv(internal, oid, integer)` | function | `postgis.geography` | `c` | immutable | False | `postadmin` | `postgis` | `d0e435daca01394e` |
| `geography_send(postgis.geography)` | function | `bytea` | `c` | immutable | False | `postadmin` | `postgis` | `5a2d31338b7444ae` |
| `geography_spgist_choose_nd(internal, internal)` | function | `void` | `c` | immutable | False | `postadmin` | `postgis` | `c5ca829d209e1f2d` |
| `geography_spgist_compress_nd(internal)` | function | `internal` | `c` | immutable | False | `postadmin` | `postgis` | `77c7218d498a9c9e` |
| `geography_spgist_config_nd(internal, internal)` | function | `void` | `c` | immutable | False | `postadmin` | `postgis` | `c68f010f4552794b` |
| `geography_spgist_inner_consistent_nd(internal, internal)` | function | `void` | `c` | immutable | False | `postadmin` | `postgis` | `dba78080db933187` |
| `geography_spgist_leaf_consistent_nd(internal, internal)` | function | `boolean` | `c` | immutable | False | `postadmin` | `postgis` | `a08cbac5afb315d7` |
| `geography_spgist_picksplit_nd(internal, internal)` | function | `void` | `c` | immutable | False | `postadmin` | `postgis` | `4752dddfea8db0ca` |
| `geography_typmod_in(cstring[])` | function | `integer` | `c` | immutable | False | `postadmin` | `postgis` | `85167822bfcc70d1` |
| `geography_typmod_out(integer)` | function | `cstring` | `c` | immutable | False | `postadmin` | `postgis` | `466f90c8d63f2ebe` |
| `geom2d_brin_inclusion_add_value(internal, internal, internal, internal)` | function | `boolean` | `c` | volatile | False | `postadmin` | `postgis` | `332a01a437e27541` |
| `geom2d_brin_inclusion_merge(internal, internal)` | function | `internal` | `c` | volatile | False | `postadmin` | `postgis` | `479e8a4405bb2512` |
| `geom3d_brin_inclusion_add_value(internal, internal, internal, internal)` | function | `boolean` | `c` | volatile | False | `postadmin` | `postgis` | `17fcee3146fb2920` |
| `geom3d_brin_inclusion_merge(internal, internal)` | function | `internal` | `c` | volatile | False | `postadmin` | `postgis` | `081cc358c1bec0e1` |
| `geom4d_brin_inclusion_add_value(internal, internal, internal, internal)` | function | `boolean` | `c` | volatile | False | `postadmin` | `postgis` | `fe40a2b5b8d0b021` |
| `geom4d_brin_inclusion_merge(internal, internal)` | function | `internal` | `c` | volatile | False | `postadmin` | `postgis` | `df88d2d24974b5d2` |
| `geometry(bytea)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `00298e075b840520` |
| `geometry(path)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `5559fc0e2828e28d` |
| `geometry(point)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `cacde89dffde4153` |
| `geometry(polygon)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `cc0d693413d2530a` |
| `geometry(postgis.box2d)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `36b42d22492bfa60` |
| `geometry(postgis.box3d)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `17b67a1fac9b7db9` |
| `geometry(postgis.geography)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `2b75e30b0c94c6f2` |
| `geometry(postgis.geometry, integer, boolean)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `1f48f7565efa0bb1` |
| `geometry(text)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `0ff8bdfedc8d5e5c` |
| `geometry_above(geom1 postgis.geometry, geom2 postgis.geometry)` | function | `boolean` | `c` | immutable | False | `postadmin` | `postgis` | `62a109656cf6293e` |
| `geometry_analyze(internal)` | function | `boolean` | `c` | volatile | False | `postadmin` | `postgis` | `9f048ccb0a66d549` |
| `geometry_below(geom1 postgis.geometry, geom2 postgis.geometry)` | function | `boolean` | `c` | immutable | False | `postadmin` | `postgis` | `e929083e6b0e2f4d` |
| `geometry_cmp(geom1 postgis.geometry, geom2 postgis.geometry)` | function | `integer` | `c` | immutable | False | `postadmin` | `postgis` | `8b4a0e2608374650` |
| `geometry_contained_3d(geom1 postgis.geometry, geom2 postgis.geometry)` | function | `boolean` | `c` | immutable | False | `postadmin` | `postgis` | `d68696a2d313734a` |
| `geometry_contains(geom1 postgis.geometry, geom2 postgis.geometry)` | function | `boolean` | `c` | immutable | False | `postadmin` | `postgis` | `2a7dad8323295609` |
| `geometry_contains_3d(geom1 postgis.geometry, geom2 postgis.geometry)` | function | `boolean` | `c` | immutable | False | `postadmin` | `postgis` | `3c66f66bc5669fc3` |
| `geometry_contains_nd(postgis.geometry, postgis.geometry)` | function | `boolean` | `c` | immutable | False | `postadmin` | `postgis` | `6867f2a8b1fdbc98` |
| `geometry_distance_box(geom1 postgis.geometry, geom2 postgis.geometry)` | function | `double precision` | `c` | immutable | False | `postadmin` | `postgis` | `d4c9c8031042ab35` |
| `geometry_distance_centroid(geom1 postgis.geometry, geom2 postgis.geometry)` | function | `double precision` | `c` | immutable | False | `postadmin` | `postgis` | `dadcf0010419e5d2` |
| `geometry_distance_centroid_nd(postgis.geometry, postgis.geometry)` | function | `double precision` | `c` | immutable | False | `postadmin` | `postgis` | `3579c7efff118cbb` |
| `geometry_distance_cpa(postgis.geometry, postgis.geometry)` | function | `double precision` | `c` | immutable | False | `postadmin` | `postgis` | `8fd98eef5ca4f179` |
| `geometry_eq(geom1 postgis.geometry, geom2 postgis.geometry)` | function | `boolean` | `c` | immutable | False | `postadmin` | `postgis` | `eac4bc8af353f703` |
| `geometry_ge(geom1 postgis.geometry, geom2 postgis.geometry)` | function | `boolean` | `c` | immutable | False | `postadmin` | `postgis` | `60c3ab30bfd54bc8` |
| `geometry_gist_compress_2d(internal)` | function | `internal` | `c` | volatile | False | `postadmin` | `postgis` | `6542552c6ffd5aa4` |
| `geometry_gist_compress_nd(internal)` | function | `internal` | `c` | volatile | False | `postadmin` | `postgis` | `859a2092b6b53ff2` |
| `geometry_gist_consistent_2d(internal, postgis.geometry, integer)` | function | `boolean` | `c` | volatile | False | `postadmin` | `postgis` | `c8ff79c38dfcd003` |
| `geometry_gist_consistent_nd(internal, postgis.geometry, integer)` | function | `boolean` | `c` | volatile | False | `postadmin` | `postgis` | `5e8c2b431e32d8d7` |
| `geometry_gist_decompress_2d(internal)` | function | `internal` | `c` | volatile | False | `postadmin` | `postgis` | `c6705d289922bb8d` |
| `geometry_gist_decompress_nd(internal)` | function | `internal` | `c` | volatile | False | `postadmin` | `postgis` | `aa5b7b3da482e689` |
| `geometry_gist_distance_2d(internal, postgis.geometry, integer)` | function | `double precision` | `c` | volatile | False | `postadmin` | `postgis` | `b7a94e1d70a04fbb` |
| `geometry_gist_distance_nd(internal, postgis.geometry, integer)` | function | `double precision` | `c` | volatile | False | `postadmin` | `postgis` | `a80e59c74aac6e31` |
| `geometry_gist_penalty_2d(internal, internal, internal)` | function | `internal` | `c` | volatile | False | `postadmin` | `postgis` | `04c9d5f2f4513671` |
| `geometry_gist_penalty_nd(internal, internal, internal)` | function | `internal` | `c` | volatile | False | `postadmin` | `postgis` | `2e9c7df273f9db9c` |
| `geometry_gist_picksplit_2d(internal, internal)` | function | `internal` | `c` | volatile | False | `postadmin` | `postgis` | `b55f44dfcd269521` |
| `geometry_gist_picksplit_nd(internal, internal)` | function | `internal` | `c` | volatile | False | `postadmin` | `postgis` | `b060886316343565` |
| `geometry_gist_same_2d(geom1 postgis.geometry, geom2 postgis.geometry, internal)` | function | `internal` | `c` | volatile | False | `postadmin` | `postgis` | `f404273535092528` |
| `geometry_gist_same_nd(postgis.geometry, postgis.geometry, internal)` | function | `internal` | `c` | volatile | False | `postadmin` | `postgis` | `a6e8b14c4cb81f79` |
| `geometry_gist_sortsupport_2d(internal)` | function | `void` | `c` | volatile | False | `postadmin` | `postgis` | `876a412dc4a3122a` |
| `geometry_gist_union_2d(bytea, internal)` | function | `internal` | `c` | volatile | False | `postadmin` | `postgis` | `ca7aa06df336178e` |
| `geometry_gist_union_nd(bytea, internal)` | function | `internal` | `c` | volatile | False | `postadmin` | `postgis` | `de5944af396760bd` |
| `geometry_gt(geom1 postgis.geometry, geom2 postgis.geometry)` | function | `boolean` | `c` | immutable | False | `postadmin` | `postgis` | `9b98ed5df79162b5` |
| `geometry_hash(postgis.geometry)` | function | `integer` | `c` | immutable | False | `postadmin` | `postgis` | `6b89691a4cc1e9c7` |
| `geometry_in(cstring)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `75c590c11afe1345` |
| `geometry_le(geom1 postgis.geometry, geom2 postgis.geometry)` | function | `boolean` | `c` | immutable | False | `postadmin` | `postgis` | `36bdcd8ec96a947e` |
| `geometry_left(geom1 postgis.geometry, geom2 postgis.geometry)` | function | `boolean` | `c` | immutable | False | `postadmin` | `postgis` | `d5eeee6cb301f439` |
| `geometry_lt(geom1 postgis.geometry, geom2 postgis.geometry)` | function | `boolean` | `c` | immutable | False | `postadmin` | `postgis` | `2b0ccebfa3c44d09` |
| `geometry_neq(geom1 postgis.geometry, geom2 postgis.geometry)` | function | `boolean` | `c` | immutable | False | `postadmin` | `postgis` | `950e83d88baa7f5f` |
| `geometry_out(postgis.geometry)` | function | `cstring` | `c` | immutable | False | `postadmin` | `postgis` | `81f8dff002213539` |
| `geometry_overabove(geom1 postgis.geometry, geom2 postgis.geometry)` | function | `boolean` | `c` | immutable | False | `postadmin` | `postgis` | `312734cf7f72480a` |
| `geometry_overbelow(geom1 postgis.geometry, geom2 postgis.geometry)` | function | `boolean` | `c` | immutable | False | `postadmin` | `postgis` | `d9289cadf903ffb7` |
| `geometry_overlaps(geom1 postgis.geometry, geom2 postgis.geometry)` | function | `boolean` | `c` | immutable | False | `postadmin` | `postgis` | `29246b979b583866` |
| `geometry_overlaps_3d(geom1 postgis.geometry, geom2 postgis.geometry)` | function | `boolean` | `c` | immutable | False | `postadmin` | `postgis` | `b8fad91f14cf3cc7` |
| `geometry_overlaps_nd(postgis.geometry, postgis.geometry)` | function | `boolean` | `c` | immutable | False | `postadmin` | `postgis` | `cf922fafc8e6e04b` |
| `geometry_overleft(geom1 postgis.geometry, geom2 postgis.geometry)` | function | `boolean` | `c` | immutable | False | `postadmin` | `postgis` | `0a726c39fcb16b62` |
| `geometry_overright(geom1 postgis.geometry, geom2 postgis.geometry)` | function | `boolean` | `c` | immutable | False | `postadmin` | `postgis` | `d66f51fcf8f2dccd` |
| `geometry_recv(internal)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `51f7371a8189e8bc` |
| `geometry_right(geom1 postgis.geometry, geom2 postgis.geometry)` | function | `boolean` | `c` | immutable | False | `postadmin` | `postgis` | `e1b5527e3c466547` |
| `geometry_same(geom1 postgis.geometry, geom2 postgis.geometry)` | function | `boolean` | `c` | immutable | False | `postadmin` | `postgis` | `56eb9d49868a0048` |
| `geometry_same_3d(geom1 postgis.geometry, geom2 postgis.geometry)` | function | `boolean` | `c` | immutable | False | `postadmin` | `postgis` | `08e7ea512a9cba16` |
| `geometry_same_nd(postgis.geometry, postgis.geometry)` | function | `boolean` | `c` | immutable | False | `postadmin` | `postgis` | `c4a53f442793cb98` |
| `geometry_send(postgis.geometry)` | function | `bytea` | `c` | immutable | False | `postadmin` | `postgis` | `08e8b1501f2d2784` |
| `geometry_sortsupport(internal)` | function | `void` | `c` | immutable | False | `postadmin` | `postgis` | `2daa1cce7eb835bc` |
| `geometry_spgist_choose_2d(internal, internal)` | function | `void` | `c` | immutable | False | `postadmin` | `postgis` | `186c32f141367e9c` |
| `geometry_spgist_choose_3d(internal, internal)` | function | `void` | `c` | immutable | False | `postadmin` | `postgis` | `17ee7ca96efb007f` |
| `geometry_spgist_choose_nd(internal, internal)` | function | `void` | `c` | immutable | False | `postadmin` | `postgis` | `c5ca829d209e1f2d` |
| `geometry_spgist_compress_2d(internal)` | function | `internal` | `c` | immutable | False | `postadmin` | `postgis` | `59f367179c694d0f` |
| `geometry_spgist_compress_3d(internal)` | function | `internal` | `c` | immutable | False | `postadmin` | `postgis` | `7e3f0a359c05704c` |
| `geometry_spgist_compress_nd(internal)` | function | `internal` | `c` | immutable | False | `postadmin` | `postgis` | `77c7218d498a9c9e` |
| `geometry_spgist_config_2d(internal, internal)` | function | `void` | `c` | immutable | False | `postadmin` | `postgis` | `2a67f281426bb973` |
| `geometry_spgist_config_3d(internal, internal)` | function | `void` | `c` | immutable | False | `postadmin` | `postgis` | `877ab3687b2cd7f2` |
| `geometry_spgist_config_nd(internal, internal)` | function | `void` | `c` | immutable | False | `postadmin` | `postgis` | `c68f010f4552794b` |
| `geometry_spgist_inner_consistent_2d(internal, internal)` | function | `void` | `c` | immutable | False | `postadmin` | `postgis` | `c77c791e46cb94d7` |
| `geometry_spgist_inner_consistent_3d(internal, internal)` | function | `void` | `c` | immutable | False | `postadmin` | `postgis` | `479b13edf67c4b66` |
| `geometry_spgist_inner_consistent_nd(internal, internal)` | function | `void` | `c` | immutable | False | `postadmin` | `postgis` | `dba78080db933187` |
| `geometry_spgist_leaf_consistent_2d(internal, internal)` | function | `boolean` | `c` | immutable | False | `postadmin` | `postgis` | `1d48f3a3940f7eba` |
| `geometry_spgist_leaf_consistent_3d(internal, internal)` | function | `boolean` | `c` | immutable | False | `postadmin` | `postgis` | `373a6bb168a28ca0` |
| `geometry_spgist_leaf_consistent_nd(internal, internal)` | function | `boolean` | `c` | immutable | False | `postadmin` | `postgis` | `a08cbac5afb315d7` |
| `geometry_spgist_picksplit_2d(internal, internal)` | function | `void` | `c` | immutable | False | `postadmin` | `postgis` | `4f9a69df3e5c9606` |
| `geometry_spgist_picksplit_3d(internal, internal)` | function | `void` | `c` | immutable | False | `postadmin` | `postgis` | `62ddec9634623f1a` |
| `geometry_spgist_picksplit_nd(internal, internal)` | function | `void` | `c` | immutable | False | `postadmin` | `postgis` | `4752dddfea8db0ca` |
| `geometry_typmod_in(cstring[])` | function | `integer` | `c` | immutable | False | `postadmin` | `postgis` | `43edd05e7730c513` |
| `geometry_typmod_out(integer)` | function | `cstring` | `c` | immutable | False | `postadmin` | `postgis` | `466f90c8d63f2ebe` |
| `geometry_within(geom1 postgis.geometry, geom2 postgis.geometry)` | function | `boolean` | `c` | immutable | False | `postadmin` | `postgis` | `33cdd6ecab2352ab` |
| `geometry_within_nd(postgis.geometry, postgis.geometry)` | function | `boolean` | `c` | immutable | False | `postadmin` | `postgis` | `89fe1d538984dfc1` |
| `geometrytype(postgis.geography)` | function | `text` | `c` | immutable | False | `postadmin` | `postgis` | `795c9f213a446cc1` |
| `geometrytype(postgis.geometry)` | function | `text` | `c` | immutable | False | `postadmin` | `postgis` | `795c9f213a446cc1` |
| `geomfromewkb(bytea)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `2243a120b6e7d6e4` |
| `geomfromewkt(text)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `0ff8bdfedc8d5e5c` |
| `get_proj4_from_srid(integer)` | function | `text` | `plpgsql` | immutable | False | `postadmin` | `postgis` | `1390ea52af5e9d84` |
| `gidx_in(cstring)` | function | `postgis.gidx` | `c` | immutable | False | `postadmin` | `postgis` | `7c913234ebd6d1a5` |
| `gidx_out(postgis.gidx)` | function | `cstring` | `c` | immutable | False | `postadmin` | `postgis` | `c6850796b6ceeef9` |
| `gserialized_gist_joinsel_2d(internal, oid, internal, smallint)` | function | `double precision` | `c` | volatile | False | `postadmin` | `postgis` | `499a4bc72f5d873b` |
| `gserialized_gist_joinsel_nd(internal, oid, internal, smallint)` | function | `double precision` | `c` | volatile | False | `postadmin` | `postgis` | `15956560e39def5e` |
| `gserialized_gist_sel_2d(internal, oid, internal, integer)` | function | `double precision` | `c` | volatile | False | `postadmin` | `postgis` | `4b2f58d886beed27` |
| `gserialized_gist_sel_nd(internal, oid, internal, integer)` | function | `double precision` | `c` | volatile | False | `postadmin` | `postgis` | `ccdecab3c5682a30` |
| `is_contained_2d(postgis.box2df, postgis.box2df)` | function | `boolean` | `c` | immutable | False | `postadmin` | `postgis` | `560c9b8422ba800d` |
| `is_contained_2d(postgis.box2df, postgis.geometry)` | function | `boolean` | `c` | immutable | False | `postadmin` | `postgis` | `dd94b14737b47e49` |
| `is_contained_2d(postgis.geometry, postgis.box2df)` | function | `boolean` | `sql` | immutable | False | `postadmin` | `postgis` | `53eb89f1455dc22b` |
| `json(postgis.geometry)` | function | `json` | `c` | immutable | False | `postadmin` | `postgis` | `a309c6e35dd761e1` |
| `jsonb(postgis.geometry)` | function | `jsonb` | `c` | immutable | False | `postadmin` | `postgis` | `d3401d031c74a89a` |
| `overlaps_2d(postgis.box2df, postgis.box2df)` | function | `boolean` | `c` | immutable | False | `postadmin` | `postgis` | `560c9b8422ba800d` |
| `overlaps_2d(postgis.box2df, postgis.geometry)` | function | `boolean` | `c` | immutable | False | `postadmin` | `postgis` | `49ae26f33b9e08c9` |
| `overlaps_2d(postgis.geometry, postgis.box2df)` | function | `boolean` | `sql` | immutable | False | `postadmin` | `postgis` | `e4f66dbd515659ae` |
| `overlaps_geog(postgis.geography, postgis.gidx)` | function | `boolean` | `sql` | immutable | False | `postadmin` | `postgis` | `e4f66dbd515659ae` |
| `overlaps_geog(postgis.gidx, postgis.geography)` | function | `boolean` | `c` | immutable | False | `postadmin` | `postgis` | `8b2d8fb3898cbfb5` |
| `overlaps_geog(postgis.gidx, postgis.gidx)` | function | `boolean` | `c` | immutable | False | `postadmin` | `postgis` | `13895e292055caff` |
| `overlaps_nd(postgis.geometry, postgis.gidx)` | function | `boolean` | `sql` | immutable | False | `postadmin` | `postgis` | `a78661d11757560f` |
| `overlaps_nd(postgis.gidx, postgis.geometry)` | function | `boolean` | `c` | immutable | False | `postadmin` | `postgis` | `3461a597469174f4` |
| `overlaps_nd(postgis.gidx, postgis.gidx)` | function | `boolean` | `c` | immutable | False | `postadmin` | `postgis` | `13895e292055caff` |
| `path(postgis.geometry)` | function | `path` | `c` | immutable | False | `postadmin` | `postgis` | `698e72183e5f9791` |
| `pgis_asflatgeobuf_finalfn(internal)` | function | `bytea` | `c` | immutable | False | `postadmin` | `postgis` | `ddd3b373c4db581d` |
| `pgis_asflatgeobuf_transfn(internal, anyelement)` | function | `internal` | `c` | immutable | False | `postadmin` | `postgis` | `ba91c745543e95f8` |
| `pgis_asflatgeobuf_transfn(internal, anyelement, boolean)` | function | `internal` | `c` | immutable | False | `postadmin` | `postgis` | `ba91c745543e95f8` |
| `pgis_asflatgeobuf_transfn(internal, anyelement, boolean, text)` | function | `internal` | `c` | immutable | False | `postadmin` | `postgis` | `ba91c745543e95f8` |
| `pgis_asgeobuf_finalfn(internal)` | function | `bytea` | `c` | immutable | False | `postadmin` | `postgis` | `98a7edee6b6db699` |
| `pgis_asgeobuf_transfn(internal, anyelement)` | function | `internal` | `c` | immutable | False | `postadmin` | `postgis` | `72d46b37ccf39a2d` |
| `pgis_asgeobuf_transfn(internal, anyelement, text)` | function | `internal` | `c` | immutable | False | `postadmin` | `postgis` | `72d46b37ccf39a2d` |
| `pgis_asmvt_combinefn(internal, internal)` | function | `internal` | `c` | immutable | False | `postadmin` | `postgis` | `de9bab9b2fca99f3` |
| `pgis_asmvt_deserialfn(bytea, internal)` | function | `internal` | `c` | immutable | False | `postadmin` | `postgis` | `0912b13174ac54d5` |
| `pgis_asmvt_finalfn(internal)` | function | `bytea` | `c` | immutable | False | `postadmin` | `postgis` | `e1e26232695ce52f` |
| `pgis_asmvt_serialfn(internal)` | function | `bytea` | `c` | immutable | False | `postadmin` | `postgis` | `ee7fc8bcd293d216` |
| `pgis_asmvt_transfn(internal, anyelement)` | function | `internal` | `c` | immutable | False | `postadmin` | `postgis` | `144ceace4fa8a4ca` |
| `pgis_asmvt_transfn(internal, anyelement, text)` | function | `internal` | `c` | immutable | False | `postadmin` | `postgis` | `144ceace4fa8a4ca` |
| `pgis_asmvt_transfn(internal, anyelement, text, integer)` | function | `internal` | `c` | immutable | False | `postadmin` | `postgis` | `144ceace4fa8a4ca` |
| `pgis_asmvt_transfn(internal, anyelement, text, integer, text)` | function | `internal` | `c` | immutable | False | `postadmin` | `postgis` | `144ceace4fa8a4ca` |
| `pgis_asmvt_transfn(internal, anyelement, text, integer, text, text)` | function | `internal` | `c` | immutable | False | `postadmin` | `postgis` | `144ceace4fa8a4ca` |
| `pgis_geometry_accum_transfn(internal, postgis.geometry)` | function | `internal` | `c` | volatile | False | `postadmin` | `postgis` | `528e3175236e15d1` |
| `pgis_geometry_accum_transfn(internal, postgis.geometry, double precision)` | function | `internal` | `c` | volatile | False | `postadmin` | `postgis` | `528e3175236e15d1` |
| `pgis_geometry_accum_transfn(internal, postgis.geometry, double precision, integer)` | function | `internal` | `c` | volatile | False | `postadmin` | `postgis` | `528e3175236e15d1` |
| `pgis_geometry_clusterintersecting_finalfn(internal)` | function | `postgis.geometry[]` | `c` | volatile | False | `postadmin` | `postgis` | `fe7b051500da1485` |
| `pgis_geometry_clusterwithin_finalfn(internal)` | function | `postgis.geometry[]` | `c` | volatile | False | `postadmin` | `postgis` | `a737ce3fa717c016` |
| `pgis_geometry_collect_finalfn(internal)` | function | `postgis.geometry` | `c` | volatile | False | `postadmin` | `postgis` | `58ce78cf4302f0ba` |
| `pgis_geometry_coverageunion_finalfn(internal)` | function | `postgis.geometry` | `c` | volatile | False | `postadmin` | `postgis` | `a88b6f0efc8a17a9` |
| `pgis_geometry_makeline_finalfn(internal)` | function | `postgis.geometry` | `c` | volatile | False | `postadmin` | `postgis` | `2e6e6c25190ae015` |
| `pgis_geometry_polygonize_finalfn(internal)` | function | `postgis.geometry` | `c` | volatile | False | `postadmin` | `postgis` | `c11b60eb089d4e4a` |
| `pgis_geometry_union_parallel_combinefn(internal, internal)` | function | `internal` | `c` | immutable | False | `postadmin` | `postgis` | `9ad2b54b54ff08d5` |
| `pgis_geometry_union_parallel_deserialfn(bytea, internal)` | function | `internal` | `c` | immutable | False | `postadmin` | `postgis` | `5d0ff9f57cd67e5b` |
| `pgis_geometry_union_parallel_finalfn(internal)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `c7703aaaeaff5a3e` |
| `pgis_geometry_union_parallel_serialfn(internal)` | function | `bytea` | `c` | immutable | False | `postadmin` | `postgis` | `291bd40d7cb9f1ce` |
| `pgis_geometry_union_parallel_transfn(internal, postgis.geometry)` | function | `internal` | `c` | immutable | False | `postadmin` | `postgis` | `260f509a335a4615` |
| `pgis_geometry_union_parallel_transfn(internal, postgis.geometry, double precision)` | function | `internal` | `c` | immutable | False | `postadmin` | `postgis` | `260f509a335a4615` |
| `point(postgis.geometry)` | function | `point` | `c` | immutable | False | `postadmin` | `postgis` | `9ed2e97c0da0a2b3` |
| `polygon(postgis.geometry)` | function | `polygon` | `c` | immutable | False | `postadmin` | `postgis` | `e3b90f4b3b0cae0e` |
| `populate_geometry_columns(tbl_oid oid, use_typmod boolean)` | function | `integer` | `plpgsql` | volatile | False | `postadmin` | `postgis` | `dadfb69c8c83414a` |
| `populate_geometry_columns(use_typmod boolean)` | function | `text` | `plpgsql` | volatile | False | `postadmin` | `postgis` | `f4b3ddcb72584ef7` |
| `postgis_addbbox(postgis.geometry)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `517e5a9f98bc3253` |
| `postgis_cache_bbox()` | function | `trigger` | `c` | volatile | False | `postadmin` | `postgis` | `71d480046b46e271` |
| `postgis_constraint_dims(geomschema text, geomtable text, geomcolumn text)` | function | `integer` | `sql` | stable | False | `postadmin` | `postgis` | `cfd31a1307fb55ff` |
| `postgis_constraint_srid(geomschema text, geomtable text, geomcolumn text)` | function | `integer` | `sql` | stable | False | `postadmin` | `postgis` | `796157ea3969a14c` |
| `postgis_constraint_type(geomschema text, geomtable text, geomcolumn text)` | function | `character varying` | `sql` | stable | False | `postadmin` | `postgis` | `74b09eb8e8ab1376` |
| `postgis_dropbbox(postgis.geometry)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `32bca4fe0d3cb30d` |
| `postgis_extensions_upgrade(target_version text)` | function | `text` | `plpgsql` | volatile | False | `postadmin` | `postgis` | `72fc497574980274` |
| `postgis_full_version()` | function | `text` | `plpgsql` | immutable | False | `postadmin` | `postgis` | `28935b9fac1e50c7` |
| `postgis_geos_compiled_version()` | function | `text` | `c` | immutable | False | `postadmin` | `postgis` | `ba424f166bed6914` |
| `postgis_geos_noop(postgis.geometry)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `18a9b914e80c591a` |
| `postgis_geos_version()` | function | `text` | `c` | immutable | False | `postadmin` | `postgis` | `61b675ae95110b36` |
| `postgis_getbbox(postgis.geometry)` | function | `postgis.box2d` | `c` | immutable | False | `postadmin` | `postgis` | `006b48fdcb2e85c7` |
| `postgis_hasbbox(postgis.geometry)` | function | `boolean` | `c` | immutable | False | `postadmin` | `postgis` | `fbb7116393a3242a` |
| `postgis_index_supportfn(internal)` | function | `internal` | `c` | volatile | False | `postadmin` | `postgis` | `fd5866de2486d4a7` |
| `postgis_lib_build_date()` | function | `text` | `c` | immutable | False | `postadmin` | `postgis` | `308da33da8821f5d` |
| `postgis_lib_revision()` | function | `text` | `c` | immutable | False | `postadmin` | `postgis` | `fffbddd1e4a637ec` |
| `postgis_lib_version()` | function | `text` | `c` | immutable | False | `postadmin` | `postgis` | `e6896fa5c8091073` |
| `postgis_libjson_version()` | function | `text` | `c` | immutable | False | `postadmin` | `postgis` | `1c20820d1ce8f3d4` |
| `postgis_liblwgeom_version()` | function | `text` | `c` | immutable | False | `postadmin` | `postgis` | `a34c25ed11ad1b00` |
| `postgis_libprotobuf_version()` | function | `text` | `c` | immutable | False | `postadmin` | `postgis` | `ca4611f827641c2c` |
| `postgis_libxml_version()` | function | `text` | `c` | immutable | False | `postadmin` | `postgis` | `7d3ac7861cf1887a` |
| `postgis_noop(postgis.geometry)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `4fd4f35c5c50bd07` |
| `postgis_proj_compiled_version()` | function | `text` | `c` | immutable | False | `postadmin` | `postgis` | `950d0b729505923d` |
| `postgis_proj_version()` | function | `text` | `c` | immutable | False | `postadmin` | `postgis` | `f260ef6027c10af8` |
| `postgis_scripts_build_date()` | function | `text` | `sql` | immutable | False | `postadmin` | `postgis` | `9f31c55517b95485` |
| `postgis_scripts_installed()` | function | `text` | `sql` | immutable | False | `postadmin` | `postgis` | `30c7e03a7ae76e26` |
| `postgis_scripts_released()` | function | `text` | `c` | immutable | False | `postadmin` | `postgis` | `f87cefac17908e71` |
| `postgis_srs(auth_name text, auth_srid text)` | function | `TABLE(auth_name text, auth_srid text, srname text, srtext text, proj4text text, point_sw postgis.geometry, point_ne postgis.geometry)` | `c` | immutable | False | `postadmin` | `postgis` | `c6c2ddb39044bddb` |
| `postgis_srs_all()` | function | `TABLE(auth_name text, auth_srid text, srname text, srtext text, proj4text text, point_sw postgis.geometry, point_ne postgis.geometry)` | `c` | immutable | False | `postadmin` | `postgis` | `eed3e3ddeffbacc2` |
| `postgis_srs_codes(auth_name text)` | function | `SETOF text` | `c` | immutable | False | `postadmin` | `postgis` | `166b90a33cde9070` |
| `postgis_srs_search(bounds postgis.geometry, authname text)` | function | `TABLE(auth_name text, auth_srid text, srname text, srtext text, proj4text text, point_sw postgis.geometry, point_ne postgis.geometry)` | `c` | immutable | False | `postadmin` | `postgis` | `09a4e6ed9c974090` |
| `postgis_svn_version()` | function | `text` | `sql` | immutable | False | `postadmin` | `postgis` | `6b1df62da170c3cd` |
| `postgis_transform_geometry(geom postgis.geometry, text, text, integer)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `2a14c5af3b4699aa` |
| `postgis_transform_pipeline_geometry(geom postgis.geometry, pipeline text, forward boolean, to_srid integer)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `5bac85cd63c13c9c` |
| `postgis_type_name(geomname character varying, coord_dimension integer, use_new_name boolean)` | function | `character varying` | `sql` | immutable | False | `postadmin` | `postgis` | `63dd9fcfc00b41e8` |
| `postgis_typmod_dims(integer)` | function | `integer` | `c` | immutable | False | `postadmin` | `postgis` | `0c192c5fa926fc89` |
| `postgis_typmod_srid(integer)` | function | `integer` | `c` | immutable | False | `postadmin` | `postgis` | `a2bb55427112d76a` |
| `postgis_typmod_type(integer)` | function | `text` | `c` | immutable | False | `postadmin` | `postgis` | `83d0abbfe0593f9a` |
| `postgis_version()` | function | `text` | `c` | immutable | False | `postadmin` | `postgis` | `9d86f2e22d2a3d57` |
| `postgis_wagyu_version()` | function | `text` | `c` | immutable | False | `postadmin` | `postgis` | `33b33ad652e981cd` |
| `spheroid_in(cstring)` | function | `postgis.spheroid` | `c` | immutable | False | `postadmin` | `postgis` | `1ab551c179d2a83e` |
| `spheroid_out(postgis.spheroid)` | function | `cstring` | `c` | immutable | False | `postadmin` | `postgis` | `defc21c11da4203c` |
| `st_3dclosestpoint(geom1 postgis.geometry, geom2 postgis.geometry)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `4edea342158f0769` |
| `st_3ddfullywithin(geom1 postgis.geometry, geom2 postgis.geometry, double precision)` | function | `boolean` | `c` | immutable | False | `postadmin` | `postgis` | `eb4f93b8f6f98054` |
| `st_3ddistance(geom1 postgis.geometry, geom2 postgis.geometry)` | function | `double precision` | `c` | immutable | False | `postadmin` | `postgis` | `902f1aba67395797` |
| `st_3ddwithin(geom1 postgis.geometry, geom2 postgis.geometry, double precision)` | function | `boolean` | `c` | immutable | False | `postadmin` | `postgis` | `d57ae5539d254ce8` |
| `st_3dextent(postgis.geometry)` | aggregate | `postgis.box3d` | `internal` | immutable | False | `postadmin` | `postgis` | `b91a54886cd0669a` |
| `st_3dintersects(geom1 postgis.geometry, geom2 postgis.geometry)` | function | `boolean` | `c` | immutable | False | `postadmin` | `postgis` | `f7647147d832c1ae` |
| `st_3dlength(postgis.geometry)` | function | `double precision` | `c` | immutable | False | `postadmin` | `postgis` | `d40547aa62053208` |
| `st_3dlineinterpolatepoint(postgis.geometry, double precision)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `eef00dd8a161ff21` |
| `st_3dlongestline(geom1 postgis.geometry, geom2 postgis.geometry)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `9c45941e7daffc77` |
| `st_3dmakebox(geom1 postgis.geometry, geom2 postgis.geometry)` | function | `postgis.box3d` | `c` | immutable | False | `postadmin` | `postgis` | `6bfb6e8c94e118af` |
| `st_3dmaxdistance(geom1 postgis.geometry, geom2 postgis.geometry)` | function | `double precision` | `c` | immutable | False | `postadmin` | `postgis` | `75304fd1697ef461` |
| `st_3dperimeter(postgis.geometry)` | function | `double precision` | `c` | immutable | False | `postadmin` | `postgis` | `691ec0ebc9edc260` |
| `st_3dshortestline(geom1 postgis.geometry, geom2 postgis.geometry)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `bd796d5e0d1d408b` |
| `st_addmeasure(postgis.geometry, double precision, double precision)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `3fc566f3081cc771` |
| `st_addpoint(geom1 postgis.geometry, geom2 postgis.geometry)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `75c1657d08a38d74` |
| `st_addpoint(geom1 postgis.geometry, geom2 postgis.geometry, integer)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `75c1657d08a38d74` |
| `st_affine(postgis.geometry, double precision, double precision, double precision, double precision, double precision, double precision)` | function | `postgis.geometry` | `sql` | immutable | False | `postadmin` | `postgis` | `6dd7be46b904053d` |
| `st_affine(postgis.geometry, double precision, double precision, double precision, double precision, double precision, double precision, double precision, double precision, double precision, double precision, double precision, double precision)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `75ad2d3a13a9e478` |
| `st_angle(line1 postgis.geometry, line2 postgis.geometry)` | function | `double precision` | `sql` | immutable | False | `postadmin` | `postgis` | `a89bea0e0329cd0f` |
| `st_angle(pt1 postgis.geometry, pt2 postgis.geometry, pt3 postgis.geometry, pt4 postgis.geometry)` | function | `double precision` | `c` | immutable | False | `postadmin` | `postgis` | `729e17ef97102558` |
| `st_area(geog postgis.geography, use_spheroid boolean)` | function | `double precision` | `c` | immutable | False | `postadmin` | `postgis` | `dc53a8e7e2c57066` |
| `st_area(postgis.geometry)` | function | `double precision` | `c` | immutable | False | `postadmin` | `postgis` | `307ba883c6183e7b` |
| `st_area(text)` | function | `double precision` | `sql` | immutable | False | `postadmin` | `postgis` | `6f521a1f36662453` |
| `st_area2d(postgis.geometry)` | function | `double precision` | `c` | immutable | False | `postadmin` | `postgis` | `307ba883c6183e7b` |
| `st_asbinary(postgis.geography)` | function | `bytea` | `c` | immutable | False | `postadmin` | `postgis` | `1da51df792b1550b` |
| `st_asbinary(postgis.geography, text)` | function | `bytea` | `c` | immutable | False | `postadmin` | `postgis` | `1da51df792b1550b` |
| `st_asbinary(postgis.geometry)` | function | `bytea` | `c` | immutable | False | `postadmin` | `postgis` | `1da51df792b1550b` |
| `st_asbinary(postgis.geometry, text)` | function | `bytea` | `c` | immutable | False | `postadmin` | `postgis` | `1da51df792b1550b` |
| `st_asencodedpolyline(geom postgis.geometry, nprecision integer)` | function | `text` | `c` | immutable | False | `postadmin` | `postgis` | `b55dfed3f6cabcd9` |
| `st_asewkb(postgis.geometry)` | function | `bytea` | `c` | immutable | False | `postadmin` | `postgis` | `6d59104a9066cc47` |
| `st_asewkb(postgis.geometry, text)` | function | `bytea` | `c` | immutable | False | `postadmin` | `postgis` | `6d59104a9066cc47` |
| `st_asewkt(postgis.geography)` | function | `text` | `c` | immutable | False | `postadmin` | `postgis` | `61c8fa29e857f5e3` |
| `st_asewkt(postgis.geography, integer)` | function | `text` | `c` | immutable | False | `postadmin` | `postgis` | `61c8fa29e857f5e3` |
| `st_asewkt(postgis.geometry)` | function | `text` | `c` | immutable | False | `postadmin` | `postgis` | `61c8fa29e857f5e3` |
| `st_asewkt(postgis.geometry, integer)` | function | `text` | `c` | immutable | False | `postadmin` | `postgis` | `61c8fa29e857f5e3` |
| `st_asewkt(text)` | function | `text` | `sql` | immutable | False | `postadmin` | `postgis` | `c97f9f8c4a771126` |
| `st_asflatgeobuf(anyelement)` | aggregate | `bytea` | `internal` | immutable | False | `postadmin` | `postgis` | `b91a54886cd0669a` |
| `st_asflatgeobuf(anyelement, boolean)` | aggregate | `bytea` | `internal` | immutable | False | `postadmin` | `postgis` | `b91a54886cd0669a` |
| `st_asflatgeobuf(anyelement, boolean, text)` | aggregate | `bytea` | `internal` | immutable | False | `postadmin` | `postgis` | `b91a54886cd0669a` |
| `st_asgeobuf(anyelement)` | aggregate | `bytea` | `internal` | immutable | False | `postadmin` | `postgis` | `b91a54886cd0669a` |
| `st_asgeobuf(anyelement, text)` | aggregate | `bytea` | `internal` | immutable | False | `postadmin` | `postgis` | `b91a54886cd0669a` |
| `st_asgeojson(geog postgis.geography, maxdecimaldigits integer, options integer)` | function | `text` | `c` | immutable | False | `postadmin` | `postgis` | `ac3994ff3f43e678` |
| `st_asgeojson(geom postgis.geometry, maxdecimaldigits integer, options integer)` | function | `text` | `c` | immutable | False | `postadmin` | `postgis` | `17c5d8542234b298` |
| `st_asgeojson(r record, geom_column text, maxdecimaldigits integer, pretty_bool boolean, id_column text)` | function | `text` | `c` | stable | False | `postadmin` | `postgis` | `96cf817e39e5477e` |
| `st_asgeojson(text)` | function | `text` | `sql` | immutable | False | `postadmin` | `postgis` | `4baa781d053349ec` |
| `st_asgml(geog postgis.geography, maxdecimaldigits integer, options integer, nprefix text, id text)` | function | `text` | `c` | immutable | False | `postadmin` | `postgis` | `337fff1791d4f232` |
| `st_asgml(geom postgis.geometry, maxdecimaldigits integer, options integer)` | function | `text` | `c` | immutable | False | `postadmin` | `postgis` | `a723edca1dad976f` |
| `st_asgml(text)` | function | `text` | `sql` | immutable | False | `postadmin` | `postgis` | `cd04899723983fcf` |
| `st_asgml(version integer, geog postgis.geography, maxdecimaldigits integer, options integer, nprefix text, id text)` | function | `text` | `c` | immutable | False | `postadmin` | `postgis` | `337fff1791d4f232` |
| `st_asgml(version integer, geom postgis.geometry, maxdecimaldigits integer, options integer, nprefix text, id text)` | function | `text` | `c` | immutable | False | `postadmin` | `postgis` | `a723edca1dad976f` |
| `st_ashexewkb(postgis.geometry)` | function | `text` | `c` | immutable | False | `postadmin` | `postgis` | `7ee57533a22639a6` |
| `st_ashexewkb(postgis.geometry, text)` | function | `text` | `c` | immutable | False | `postadmin` | `postgis` | `7ee57533a22639a6` |
| `st_askml(geog postgis.geography, maxdecimaldigits integer, nprefix text)` | function | `text` | `c` | immutable | False | `postadmin` | `postgis` | `2f2e646cf70cda87` |
| `st_askml(geom postgis.geometry, maxdecimaldigits integer, nprefix text)` | function | `text` | `c` | immutable | False | `postadmin` | `postgis` | `460ded47b865e40c` |
| `st_askml(text)` | function | `text` | `sql` | immutable | False | `postadmin` | `postgis` | `0b6920ee840aa482` |
| `st_aslatlontext(geom postgis.geometry, tmpl text)` | function | `text` | `c` | immutable | False | `postadmin` | `postgis` | `feeea18c2b9ce046` |
| `st_asmarc21(geom postgis.geometry, format text)` | function | `text` | `c` | immutable | False | `postadmin` | `postgis` | `1c1b50bf9971364e` |
| `st_asmvt(anyelement)` | aggregate | `bytea` | `internal` | immutable | False | `postadmin` | `postgis` | `b91a54886cd0669a` |
| `st_asmvt(anyelement, text)` | aggregate | `bytea` | `internal` | immutable | False | `postadmin` | `postgis` | `b91a54886cd0669a` |
| `st_asmvt(anyelement, text, integer)` | aggregate | `bytea` | `internal` | immutable | False | `postadmin` | `postgis` | `b91a54886cd0669a` |
| `st_asmvt(anyelement, text, integer, text)` | aggregate | `bytea` | `internal` | immutable | False | `postadmin` | `postgis` | `b91a54886cd0669a` |
| `st_asmvt(anyelement, text, integer, text, text)` | aggregate | `bytea` | `internal` | immutable | False | `postadmin` | `postgis` | `b91a54886cd0669a` |
| `st_asmvtgeom(geom postgis.geometry, bounds postgis.box2d, extent integer, buffer integer, clip_geom boolean)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `8073370f4582cb7e` |
| `st_assvg(geog postgis.geography, rel integer, maxdecimaldigits integer)` | function | `text` | `c` | immutable | False | `postadmin` | `postgis` | `92c0922b0e676520` |
| `st_assvg(geom postgis.geometry, rel integer, maxdecimaldigits integer)` | function | `text` | `c` | immutable | False | `postadmin` | `postgis` | `8fc11a99a0328d8c` |
| `st_assvg(text)` | function | `text` | `sql` | immutable | False | `postadmin` | `postgis` | `7cf058426ac0bb24` |
| `st_astext(postgis.geography)` | function | `text` | `c` | immutable | False | `postadmin` | `postgis` | `4ff23e0d06302d6d` |
| `st_astext(postgis.geography, integer)` | function | `text` | `c` | immutable | False | `postadmin` | `postgis` | `4ff23e0d06302d6d` |
| `st_astext(postgis.geometry)` | function | `text` | `c` | immutable | False | `postadmin` | `postgis` | `4ff23e0d06302d6d` |
| `st_astext(postgis.geometry, integer)` | function | `text` | `c` | immutable | False | `postadmin` | `postgis` | `4ff23e0d06302d6d` |
| `st_astext(text)` | function | `text` | `sql` | immutable | False | `postadmin` | `postgis` | `3cb850edcc51baba` |
| `st_astwkb(geom postgis.geometry, prec integer, prec_z integer, prec_m integer, with_sizes boolean, with_boxes boolean)` | function | `bytea` | `c` | immutable | False | `postadmin` | `postgis` | `4251b258b41c9315` |
| `st_astwkb(geom postgis.geometry[], ids bigint[], prec integer, prec_z integer, prec_m integer, with_sizes boolean, with_boxes boolean)` | function | `bytea` | `c` | immutable | False | `postadmin` | `postgis` | `b37581ea213cc9de` |
| `st_asx3d(geom postgis.geometry, maxdecimaldigits integer, options integer)` | function | `text` | `sql` | immutable | False | `postadmin` | `postgis` | `91ac0d1d73c2c0e2` |
| `st_azimuth(geog1 postgis.geography, geog2 postgis.geography)` | function | `double precision` | `c` | immutable | False | `postadmin` | `postgis` | `2e1f728d8c9a9511` |
| `st_azimuth(geom1 postgis.geometry, geom2 postgis.geometry)` | function | `double precision` | `c` | immutable | False | `postadmin` | `postgis` | `be75f32cd64107ba` |
| `st_bdmpolyfromtext(text, integer)` | function | `postgis.geometry` | `plpgsql` | immutable | False | `postadmin` | `postgis` | `2eda1a03c95520f3` |
| `st_bdpolyfromtext(text, integer)` | function | `postgis.geometry` | `plpgsql` | immutable | False | `postadmin` | `postgis` | `e5fb22bf6e080594` |
| `st_boundary(postgis.geometry)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `e04ee02233cfe69a` |
| `st_boundingdiagonal(geom postgis.geometry, fits boolean)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `2e69ecd0c67d0dd6` |
| `st_box2dfromgeohash(text, integer)` | function | `postgis.box2d` | `c` | immutable | False | `postadmin` | `postgis` | `04231ab028ff2382` |
| `st_buffer(geom postgis.geometry, radius double precision, options text)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `f4f629d7da5dae42` |
| `st_buffer(geom postgis.geometry, radius double precision, quadsegs integer)` | function | `postgis.geometry` | `sql` | immutable | False | `postadmin` | `postgis` | `b8e60ff6ca3eaa08` |
| `st_buffer(postgis.geography, double precision)` | function | `postgis.geography` | `sql` | immutable | False | `postadmin` | `postgis` | `4818a6510239c4de` |
| `st_buffer(postgis.geography, double precision, integer)` | function | `postgis.geography` | `sql` | immutable | False | `postadmin` | `postgis` | `e2b0b4e8e77c4032` |
| `st_buffer(postgis.geography, double precision, text)` | function | `postgis.geography` | `sql` | immutable | False | `postadmin` | `postgis` | `e2b0b4e8e77c4032` |
| `st_buffer(text, double precision)` | function | `postgis.geometry` | `sql` | immutable | False | `postadmin` | `postgis` | `c4e245f7218a7d13` |
| `st_buffer(text, double precision, integer)` | function | `postgis.geometry` | `sql` | immutable | False | `postadmin` | `postgis` | `415845d53c20e8c7` |
| `st_buffer(text, double precision, text)` | function | `postgis.geometry` | `sql` | immutable | False | `postadmin` | `postgis` | `415845d53c20e8c7` |
| `st_buildarea(postgis.geometry)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `80c01e87260a55b3` |
| `st_centroid(postgis.geography, use_spheroid boolean)` | function | `postgis.geography` | `c` | immutable | False | `postadmin` | `postgis` | `d34d5dca28117aaa` |
| `st_centroid(postgis.geometry)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `0459109e923083c2` |
| `st_centroid(text)` | function | `postgis.geometry` | `sql` | immutable | False | `postadmin` | `postgis` | `2749b94789101989` |
| `st_chaikinsmoothing(postgis.geometry, integer, boolean)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `f1c93064b318997b` |
| `st_cleangeometry(postgis.geometry)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `a43d6ae0e4ce932b` |
| `st_clipbybox2d(geom postgis.geometry, box postgis.box2d)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `997cef9c2bce8ef0` |
| `st_closestpoint(geom1 postgis.geometry, geom2 postgis.geometry)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `ed99974282b33dc2` |
| `st_closestpoint(postgis.geography, postgis.geography, use_spheroid boolean)` | function | `postgis.geography` | `c` | immutable | False | `postadmin` | `postgis` | `719d5b33cd13796c` |
| `st_closestpoint(text, text)` | function | `postgis.geometry` | `sql` | immutable | False | `postadmin` | `postgis` | `870cc331ba35472f` |
| `st_closestpointofapproach(postgis.geometry, postgis.geometry)` | function | `double precision` | `c` | immutable | False | `postadmin` | `postgis` | `6124fc66abeb57f8` |
| `st_clusterdbscan(postgis.geometry, eps double precision, minpoints integer)` | window | `integer` | `c` | immutable | False | `postadmin` | `postgis` | `b6dbbc763552d219` |
| `st_clusterintersecting(postgis.geometry)` | aggregate | `postgis.geometry[]` | `internal` | immutable | False | `postadmin` | `postgis` | `b91a54886cd0669a` |
| `st_clusterintersecting(postgis.geometry[])` | function | `postgis.geometry[]` | `c` | immutable | False | `postadmin` | `postgis` | `02cac9f08f4e448b` |
| `st_clusterintersectingwin(postgis.geometry)` | window | `integer` | `c` | immutable | False | `postadmin` | `postgis` | `c8db2fbd8096aa95` |
| `st_clusterkmeans(geom postgis.geometry, k integer, max_radius double precision)` | window | `integer` | `c` | volatile | False | `postadmin` | `postgis` | `1a0d3efda26d65b6` |
| `st_clusterwithin(postgis.geometry, double precision)` | aggregate | `postgis.geometry[]` | `internal` | immutable | False | `postadmin` | `postgis` | `b91a54886cd0669a` |
| `st_clusterwithin(postgis.geometry[], double precision)` | function | `postgis.geometry[]` | `c` | immutable | False | `postadmin` | `postgis` | `4f41f2c8bb8c4062` |
| `st_clusterwithinwin(postgis.geometry, distance double precision)` | window | `integer` | `c` | immutable | False | `postadmin` | `postgis` | `0f8944b13d3a8678` |
| `st_collect(geom1 postgis.geometry, geom2 postgis.geometry)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `fa4518c6e8babb42` |
| `st_collect(postgis.geometry)` | aggregate | `postgis.geometry` | `internal` | immutable | False | `postadmin` | `postgis` | `b91a54886cd0669a` |
| `st_collect(postgis.geometry[])` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `706727a3d667e372` |
| `st_collectionextract(postgis.geometry)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `0f72ffa539388f94` |
| `st_collectionextract(postgis.geometry, integer)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `0f72ffa539388f94` |
| `st_collectionhomogenize(postgis.geometry)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `5bf52d4242d630c8` |
| `st_combinebbox(postgis.box2d, postgis.geometry)` | function | `postgis.box2d` | `c` | immutable | False | `postadmin` | `postgis` | `8701d34102857abc` |
| `st_combinebbox(postgis.box3d, postgis.box3d)` | function | `postgis.box3d` | `c` | immutable | False | `postadmin` | `postgis` | `84792244f1380f3d` |
| `st_combinebbox(postgis.box3d, postgis.geometry)` | function | `postgis.box3d` | `c` | immutable | False | `postadmin` | `postgis` | `72739efd5ffccc50` |
| `st_concavehull(param_geom postgis.geometry, param_pctconvex double precision, param_allow_holes boolean)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `3e4613f9a7bf39bd` |
| `st_contains(geom1 postgis.geometry, geom2 postgis.geometry)` | function | `boolean` | `c` | immutable | False | `postadmin` | `postgis` | `05284e5438b45a46` |
| `st_containsproperly(geom1 postgis.geometry, geom2 postgis.geometry)` | function | `boolean` | `c` | immutable | False | `postadmin` | `postgis` | `62d2ba844c6efdf9` |
| `st_convexhull(postgis.geometry)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `b639449a9ba12a82` |
| `st_coorddim(geometry postgis.geometry)` | function | `smallint` | `c` | immutable | False | `postadmin` | `postgis` | `7e068bd815d3dc0b` |
| `st_coverageclean(geom postgis.geometry, gapmaximumwidth double precision, snappingdistance double precision, overlapmergestrategy text)` | window | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `e160e8b79a358221` |
| `st_coverageinvalidedges(geom postgis.geometry, tolerance double precision)` | window | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `538723687cd354f9` |
| `st_coveragesimplify(geom postgis.geometry, tolerance double precision, simplifyboundary boolean)` | window | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `d76ab348731d0e39` |
| `st_coverageunion(postgis.geometry)` | aggregate | `postgis.geometry` | `internal` | immutable | False | `postadmin` | `postgis` | `b91a54886cd0669a` |
| `st_coverageunion(postgis.geometry[])` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `673de9d0849f0861` |
| `st_coveredby(geog1 postgis.geography, geog2 postgis.geography)` | function | `boolean` | `c` | immutable | False | `postadmin` | `postgis` | `33347cf2e70df400` |
| `st_coveredby(geom1 postgis.geometry, geom2 postgis.geometry)` | function | `boolean` | `c` | immutable | False | `postadmin` | `postgis` | `00d21fd20db33010` |
| `st_coveredby(text, text)` | function | `boolean` | `sql` | immutable | False | `postadmin` | `postgis` | `e52e487077912f89` |
| `st_covers(geog1 postgis.geography, geog2 postgis.geography)` | function | `boolean` | `c` | immutable | False | `postadmin` | `postgis` | `2585a6a24bc321c1` |
| `st_covers(geom1 postgis.geometry, geom2 postgis.geometry)` | function | `boolean` | `c` | immutable | False | `postadmin` | `postgis` | `b7a8b863d8bbabe3` |
| `st_covers(text, text)` | function | `boolean` | `sql` | immutable | False | `postadmin` | `postgis` | `dc6da69fb0c1ba12` |
| `st_cpawithin(postgis.geometry, postgis.geometry, double precision)` | function | `boolean` | `c` | immutable | False | `postadmin` | `postgis` | `d7c036aaa5719f34` |
| `st_crosses(geom1 postgis.geometry, geom2 postgis.geometry)` | function | `boolean` | `c` | immutable | False | `postadmin` | `postgis` | `514fa022bd224f13` |
| `st_curven(geometry postgis.geometry, i integer)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `88e8a0378a6e0521` |
| `st_curvetoline(geom postgis.geometry, tol double precision, toltype integer, flags integer)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `4340db046956402d` |
| `st_delaunaytriangles(g1 postgis.geometry, tolerance double precision, flags integer)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `916ca2537e52da82` |
| `st_dfullywithin(geom1 postgis.geometry, geom2 postgis.geometry, double precision)` | function | `boolean` | `c` | immutable | False | `postadmin` | `postgis` | `e778056eb35b1123` |
| `st_difference(geom1 postgis.geometry, geom2 postgis.geometry, gridsize double precision)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `20aa933b2840df49` |
| `st_dimension(postgis.geometry)` | function | `integer` | `c` | immutable | False | `postadmin` | `postgis` | `b01d82e6e0144566` |
| `st_disjoint(geom1 postgis.geometry, geom2 postgis.geometry)` | function | `boolean` | `c` | immutable | False | `postadmin` | `postgis` | `f550f3f4aa13755e` |
| `st_distance(geog1 postgis.geography, geog2 postgis.geography, use_spheroid boolean)` | function | `double precision` | `c` | immutable | False | `postadmin` | `postgis` | `be6e98c3425c07d2` |
| `st_distance(geom1 postgis.geometry, geom2 postgis.geometry)` | function | `double precision` | `c` | immutable | False | `postadmin` | `postgis` | `dadcf0010419e5d2` |
| `st_distance(text, text)` | function | `double precision` | `sql` | immutable | False | `postadmin` | `postgis` | `0dce0904b715394b` |
| `st_distancecpa(postgis.geometry, postgis.geometry)` | function | `double precision` | `c` | immutable | False | `postadmin` | `postgis` | `8fd98eef5ca4f179` |
| `st_distancesphere(geom1 postgis.geometry, geom2 postgis.geometry)` | function | `double precision` | `sql` | immutable | False | `postadmin` | `postgis` | `9d49db450c96fb9f` |
| `st_distancesphere(geom1 postgis.geometry, geom2 postgis.geometry, radius double precision)` | function | `double precision` | `c` | immutable | False | `postadmin` | `postgis` | `5ea255a87f4ebcaa` |
| `st_distancespheroid(geom1 postgis.geometry, geom2 postgis.geometry)` | function | `double precision` | `c` | immutable | False | `postadmin` | `postgis` | `55b162fd275e0408` |
| `st_distancespheroid(geom1 postgis.geometry, geom2 postgis.geometry, postgis.spheroid)` | function | `double precision` | `c` | immutable | False | `postadmin` | `postgis` | `55b162fd275e0408` |
| `st_dump(postgis.geometry)` | function | `SETOF postgis.geometry_dump` | `c` | immutable | False | `postadmin` | `postgis` | `46df2b5662edee5b` |
| `st_dumppoints(postgis.geometry)` | function | `SETOF postgis.geometry_dump` | `c` | immutable | False | `postadmin` | `postgis` | `8b6f89096314b267` |
| `st_dumprings(postgis.geometry)` | function | `SETOF postgis.geometry_dump` | `c` | immutable | False | `postadmin` | `postgis` | `ae721e0146e00474` |
| `st_dumpsegments(postgis.geometry)` | function | `SETOF postgis.geometry_dump` | `c` | immutable | False | `postadmin` | `postgis` | `ab2eefac99e9f239` |
| `st_dwithin(geog1 postgis.geography, geog2 postgis.geography, tolerance double precision, use_spheroid boolean)` | function | `boolean` | `c` | immutable | False | `postadmin` | `postgis` | `2dfdac6ce294b4db` |
| `st_dwithin(geom1 postgis.geometry, geom2 postgis.geometry, double precision)` | function | `boolean` | `c` | immutable | False | `postadmin` | `postgis` | `106d7321850ab098` |
| `st_dwithin(text, text, double precision)` | function | `boolean` | `sql` | immutable | False | `postadmin` | `postgis` | `95a3c88ace4f3fd3` |
| `st_endpoint(postgis.geometry)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `fc6b3afd5c642e3b` |
| `st_envelope(postgis.geometry)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `25bb4133a5164fce` |
| `st_equals(geom1 postgis.geometry, geom2 postgis.geometry)` | function | `boolean` | `c` | immutable | False | `postadmin` | `postgis` | `b4d93ab05d2cd87c` |
| `st_estimatedextent(text, text)` | function | `postgis.box2d` | `c` | stable | False | `postadmin` | `postgis` | `46028ffe754c4fc5` |
| `st_estimatedextent(text, text, text)` | function | `postgis.box2d` | `c` | stable | False | `postadmin` | `postgis` | `46028ffe754c4fc5` |
| `st_estimatedextent(text, text, text, boolean)` | function | `postgis.box2d` | `c` | stable | False | `postadmin` | `postgis` | `46028ffe754c4fc5` |
| `st_expand(box postgis.box2d, dx double precision, dy double precision)` | function | `postgis.box2d` | `c` | immutable | False | `postadmin` | `postgis` | `0ea4b7ad6eefdc5f` |
| `st_expand(box postgis.box3d, dx double precision, dy double precision, dz double precision)` | function | `postgis.box3d` | `c` | immutable | False | `postadmin` | `postgis` | `a1601c0c63881bd2` |
| `st_expand(geom postgis.geometry, dx double precision, dy double precision, dz double precision, dm double precision)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `6a77a15028b43388` |
| `st_expand(postgis.box2d, double precision)` | function | `postgis.box2d` | `c` | immutable | False | `postadmin` | `postgis` | `0ea4b7ad6eefdc5f` |
| `st_expand(postgis.box3d, double precision)` | function | `postgis.box3d` | `c` | immutable | False | `postadmin` | `postgis` | `a1601c0c63881bd2` |
| `st_expand(postgis.geometry, double precision)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `6a77a15028b43388` |
| `st_extent(postgis.geometry)` | aggregate | `postgis.box2d` | `internal` | immutable | False | `postadmin` | `postgis` | `b91a54886cd0669a` |
| `st_exteriorring(postgis.geometry)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `a28e2a07b06e8ac1` |
| `st_filterbym(postgis.geometry, double precision, double precision, boolean)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `27a8300b5a2dd38c` |
| `st_findextent(text, text)` | function | `postgis.box2d` | `plpgsql` | stable | False | `postadmin` | `postgis` | `1329527180e6d9b6` |
| `st_findextent(text, text, text)` | function | `postgis.box2d` | `plpgsql` | stable | False | `postadmin` | `postgis` | `05c8345c2a3c3e63` |
| `st_flipcoordinates(postgis.geometry)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `6dfc0f2b69749cf7` |
| `st_force2d(postgis.geometry)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `961c2bf0eaa819bb` |
| `st_force3d(geom postgis.geometry, zvalue double precision)` | function | `postgis.geometry` | `sql` | immutable | False | `postadmin` | `postgis` | `8fa81b54145f7cfa` |
| `st_force3dm(geom postgis.geometry, mvalue double precision)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `c754b0090e1e4faa` |
| `st_force3dz(geom postgis.geometry, zvalue double precision)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `50583214b422ef93` |
| `st_force4d(geom postgis.geometry, zvalue double precision, mvalue double precision)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `43df06a57588992e` |
| `st_forcecollection(postgis.geometry)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `d2db0eef0a65b8a9` |
| `st_forcecurve(postgis.geometry)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `560dc13db8516ff2` |
| `st_forcepolygonccw(postgis.geometry)` | function | `postgis.geometry` | `sql` | immutable | False | `postadmin` | `postgis` | `3e2a0b42ef38d7dc` |
| `st_forcepolygoncw(postgis.geometry)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `2baf4c342f282db5` |
| `st_forcerhr(postgis.geometry)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `2baf4c342f282db5` |
| `st_forcesfs(postgis.geometry)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `20265514469bac04` |
| `st_forcesfs(postgis.geometry, version text)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `20265514469bac04` |
| `st_frechetdistance(geom1 postgis.geometry, geom2 postgis.geometry, double precision)` | function | `double precision` | `c` | immutable | False | `postadmin` | `postgis` | `9ffd795f15115607` |
| `st_fromflatgeobuf(anyelement, bytea)` | function | `SETOF anyelement` | `c` | immutable | False | `postadmin` | `postgis` | `13b55ea35397e642` |
| `st_fromflatgeobuftotable(text, text, bytea)` | function | `void` | `c` | immutable | False | `postadmin` | `postgis` | `99a6a813bb2f9d64` |
| `st_generatepoints(area postgis.geometry, npoints integer)` | function | `postgis.geometry` | `c` | volatile | False | `postadmin` | `postgis` | `36abb86404b3dc7b` |
| `st_generatepoints(area postgis.geometry, npoints integer, seed integer)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `36abb86404b3dc7b` |
| `st_geogfromtext(text)` | function | `postgis.geography` | `c` | immutable | False | `postadmin` | `postgis` | `d2e782535fe2f42d` |
| `st_geogfromwkb(bytea)` | function | `postgis.geography` | `c` | immutable | False | `postadmin` | `postgis` | `a41ba368ec869b89` |
| `st_geographyfromtext(text)` | function | `postgis.geography` | `c` | immutable | False | `postadmin` | `postgis` | `d2e782535fe2f42d` |
| `st_geohash(geog postgis.geography, maxchars integer)` | function | `text` | `c` | immutable | False | `postadmin` | `postgis` | `8eeba0da6afe7bbd` |
| `st_geohash(geom postgis.geometry, maxchars integer)` | function | `text` | `c` | immutable | False | `postadmin` | `postgis` | `8eeba0da6afe7bbd` |
| `st_geomcollfromtext(text)` | function | `postgis.geometry` | `sql` | immutable | False | `postadmin` | `postgis` | `ef05f199d1e3699a` |
| `st_geomcollfromtext(text, integer)` | function | `postgis.geometry` | `sql` | immutable | False | `postadmin` | `postgis` | `2031405705ecc9b9` |
| `st_geomcollfromwkb(bytea)` | function | `postgis.geometry` | `sql` | immutable | False | `postadmin` | `postgis` | `4d38f3412c209453` |
| `st_geomcollfromwkb(bytea, integer)` | function | `postgis.geometry` | `sql` | immutable | False | `postadmin` | `postgis` | `a498c6544968a132` |
| `st_geometricmedian(g postgis.geometry, tolerance double precision, max_iter integer, fail_if_not_converged boolean)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `645c6a415f50ac42` |
| `st_geometryfromtext(text)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `3f5900028c42fa0b` |
| `st_geometryfromtext(text, integer)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `3f5900028c42fa0b` |
| `st_geometryn(postgis.geometry, integer)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `6f11c787d953ebc5` |
| `st_geometrytype(postgis.geometry)` | function | `text` | `c` | immutable | False | `postadmin` | `postgis` | `dbb12d656b42bf80` |
| `st_geomfromewkb(bytea)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `2243a120b6e7d6e4` |
| `st_geomfromewkt(text)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `0ff8bdfedc8d5e5c` |
| `st_geomfromgeohash(text, integer)` | function | `postgis.geometry` | `sql` | immutable | False | `postadmin` | `postgis` | `fbd472b83be68aa6` |
| `st_geomfromgeojson(json)` | function | `postgis.geometry` | `sql` | immutable | False | `postadmin` | `postgis` | `73dd5d423224c243` |
| `st_geomfromgeojson(jsonb)` | function | `postgis.geometry` | `sql` | immutable | False | `postadmin` | `postgis` | `73dd5d423224c243` |
| `st_geomfromgeojson(text)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `5185827ef355a6f0` |
| `st_geomfromgml(text)` | function | `postgis.geometry` | `sql` | immutable | False | `postadmin` | `postgis` | `1b375a1b506426e1` |
| `st_geomfromgml(text, integer)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `711a7d5c9b712a86` |
| `st_geomfromkml(text)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `37ec2c3363bfd784` |
| `st_geomfrommarc21(marc21xml text)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `3702c953217281c2` |
| `st_geomfromtext(text)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `3f5900028c42fa0b` |
| `st_geomfromtext(text, integer)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `3f5900028c42fa0b` |
| `st_geomfromtwkb(bytea)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `cd5e0edfd9d06799` |
| `st_geomfromwkb(bytea)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `2fe4193e2cdf000b` |
| `st_geomfromwkb(bytea, integer)` | function | `postgis.geometry` | `sql` | immutable | False | `postadmin` | `postgis` | `2399979d899f992c` |
| `st_gmltosql(text)` | function | `postgis.geometry` | `sql` | immutable | False | `postadmin` | `postgis` | `1b375a1b506426e1` |
| `st_gmltosql(text, integer)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `711a7d5c9b712a86` |
| `st_hasarc(geometry postgis.geometry)` | function | `boolean` | `c` | immutable | False | `postadmin` | `postgis` | `40fb91b6c32b95d1` |
| `st_hasm(postgis.geometry)` | function | `boolean` | `c` | immutable | False | `postadmin` | `postgis` | `6de7d2e1f2ef8d4e` |
| `st_hasz(postgis.geometry)` | function | `boolean` | `c` | immutable | False | `postadmin` | `postgis` | `c2308731e7133899` |
| `st_hausdorffdistance(geom1 postgis.geometry, geom2 postgis.geometry)` | function | `double precision` | `c` | immutable | False | `postadmin` | `postgis` | `e4b42c756f01bdcd` |
| `st_hausdorffdistance(geom1 postgis.geometry, geom2 postgis.geometry, double precision)` | function | `double precision` | `c` | immutable | False | `postadmin` | `postgis` | `11655f9e5bb41f79` |
| `st_hexagon(size double precision, cell_i integer, cell_j integer, origin postgis.geometry)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `be05a87ee2406dfd` |
| `st_hexagongrid(size double precision, bounds postgis.geometry, OUT geom postgis.geometry, OUT i integer, OUT j integer)` | function | `SETOF record` | `c` | immutable | False | `postadmin` | `postgis` | `2bc9e1f152dc6dfa` |
| `st_interiorringn(postgis.geometry, integer)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `ff8e1b89f4efb6ad` |
| `st_interpolatepoint(line postgis.geometry, point postgis.geometry)` | function | `double precision` | `c` | immutable | False | `postadmin` | `postgis` | `30408d253783f9c2` |
| `st_intersection(geom1 postgis.geometry, geom2 postgis.geometry, gridsize double precision)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `7dd82c32c4e686d6` |
| `st_intersection(postgis.geography, postgis.geography)` | function | `postgis.geography` | `sql` | immutable | False | `postadmin` | `postgis` | `a5ed3496afaf59bc` |
| `st_intersection(text, text)` | function | `postgis.geometry` | `sql` | immutable | False | `postadmin` | `postgis` | `2fd7443bedbdd622` |
| `st_intersects(geog1 postgis.geography, geog2 postgis.geography)` | function | `boolean` | `c` | immutable | False | `postadmin` | `postgis` | `a722aa83055e4e36` |
| `st_intersects(geom1 postgis.geometry, geom2 postgis.geometry)` | function | `boolean` | `c` | immutable | False | `postadmin` | `postgis` | `d9761bc02320220d` |
| `st_intersects(text, text)` | function | `boolean` | `sql` | immutable | False | `postadmin` | `postgis` | `e85215702b5d1154` |
| `st_inversetransformpipeline(geom postgis.geometry, pipeline text, to_srid integer)` | function | `postgis.geometry` | `sql` | immutable | False | `postadmin` | `postgis` | `22e052166832d199` |
| `st_isclosed(postgis.geometry)` | function | `boolean` | `c` | immutable | False | `postadmin` | `postgis` | `df77bb7d12fd9468` |
| `st_iscollection(postgis.geometry)` | function | `boolean` | `c` | immutable | False | `postadmin` | `postgis` | `ca7bc4ec75210b1d` |
| `st_isempty(postgis.geometry)` | function | `boolean` | `c` | immutable | False | `postadmin` | `postgis` | `b0f233b63f7806b7` |
| `st_ispolygonccw(postgis.geometry)` | function | `boolean` | `c` | immutable | False | `postadmin` | `postgis` | `f984e76a4c6b5970` |
| `st_ispolygoncw(postgis.geometry)` | function | `boolean` | `c` | immutable | False | `postadmin` | `postgis` | `741de64d3eba3258` |
| `st_isring(postgis.geometry)` | function | `boolean` | `c` | immutable | False | `postadmin` | `postgis` | `aab8472af70c98eb` |
| `st_issimple(postgis.geometry)` | function | `boolean` | `c` | immutable | False | `postadmin` | `postgis` | `37f9b1f1ff133b0e` |
| `st_isvalid(postgis.geometry)` | function | `boolean` | `c` | immutable | False | `postadmin` | `postgis` | `3e67d0274b863048` |
| `st_isvalid(postgis.geometry, integer)` | function | `boolean` | `sql` | immutable | False | `postadmin` | `postgis` | `b9a7601015e27040` |
| `st_isvaliddetail(geom postgis.geometry, flags integer)` | function | `postgis.valid_detail` | `c` | immutable | False | `postadmin` | `postgis` | `e4ca0de9083a430b` |
| `st_isvalidreason(postgis.geometry)` | function | `text` | `c` | immutable | False | `postadmin` | `postgis` | `d3611a41fb994f89` |
| `st_isvalidreason(postgis.geometry, integer)` | function | `text` | `sql` | immutable | False | `postadmin` | `postgis` | `aefddec23dc215a0` |
| `st_isvalidtrajectory(postgis.geometry)` | function | `boolean` | `c` | immutable | False | `postadmin` | `postgis` | `e1219a66ccf122d6` |
| `st_largestemptycircle(geom postgis.geometry, tolerance double precision, boundary postgis.geometry, OUT center postgis.geometry, OUT nearest postgis.geometry, OUT radius double precision)` | function | `record` | `c` | immutable | False | `postadmin` | `postgis` | `13423bb6ff9ff989` |
| `st_length(geog postgis.geography, use_spheroid boolean)` | function | `double precision` | `c` | immutable | False | `postadmin` | `postgis` | `2f07920ad413ce22` |
| `st_length(postgis.geometry)` | function | `double precision` | `c` | immutable | False | `postadmin` | `postgis` | `e06f10147e089cc5` |
| `st_length(text)` | function | `double precision` | `sql` | immutable | False | `postadmin` | `postgis` | `187a6005fb2762f1` |
| `st_length2d(postgis.geometry)` | function | `double precision` | `c` | immutable | False | `postadmin` | `postgis` | `e06f10147e089cc5` |
| `st_length2dspheroid(postgis.geometry, postgis.spheroid)` | function | `double precision` | `c` | immutable | False | `postadmin` | `postgis` | `6a6c3a41a17f51ab` |
| `st_lengthspheroid(postgis.geometry, postgis.spheroid)` | function | `double precision` | `c` | immutable | False | `postadmin` | `postgis` | `ddb626490661d8a5` |
| `st_letters(letters text, font json)` | function | `postgis.geometry` | `plpgsql` | immutable | False | `postadmin` | `postgis` | `599df8433ee05389` |
| `st_linecrossingdirection(line1 postgis.geometry, line2 postgis.geometry)` | function | `integer` | `c` | immutable | False | `postadmin` | `postgis` | `b38167cf441dc59d` |
| `st_lineextend(geom postgis.geometry, distance_forward double precision, distance_backward double precision)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `93198363b253466e` |
| `st_linefromencodedpolyline(txtin text, nprecision integer)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `68b823b5a2e5838e` |
| `st_linefrommultipoint(postgis.geometry)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `7da9597988df7b63` |
| `st_linefromtext(text)` | function | `postgis.geometry` | `sql` | immutable | False | `postadmin` | `postgis` | `d3cb7931e3b17f7e` |
| `st_linefromtext(text, integer)` | function | `postgis.geometry` | `sql` | immutable | False | `postadmin` | `postgis` | `b709bbd98f1c48dd` |
| `st_linefromwkb(bytea)` | function | `postgis.geometry` | `sql` | immutable | False | `postadmin` | `postgis` | `a3c4a05cdd8a963c` |
| `st_linefromwkb(bytea, integer)` | function | `postgis.geometry` | `sql` | immutable | False | `postadmin` | `postgis` | `f23bb5423ad9495f` |
| `st_lineinterpolatepoint(postgis.geography, double precision, use_spheroid boolean)` | function | `postgis.geography` | `c` | immutable | False | `postadmin` | `postgis` | `be906f47a1ca4786` |
| `st_lineinterpolatepoint(postgis.geometry, double precision)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `4d2a56aa1a5ee0db` |
| `st_lineinterpolatepoint(text, double precision)` | function | `postgis.geometry` | `sql` | immutable | False | `postadmin` | `postgis` | `71bf79548af64e36` |
| `st_lineinterpolatepoints(postgis.geography, double precision, use_spheroid boolean, repeat boolean)` | function | `postgis.geography` | `c` | immutable | False | `postadmin` | `postgis` | `be906f47a1ca4786` |
| `st_lineinterpolatepoints(postgis.geometry, double precision, repeat boolean)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `4d2a56aa1a5ee0db` |
| `st_lineinterpolatepoints(text, double precision)` | function | `postgis.geometry` | `sql` | immutable | False | `postadmin` | `postgis` | `48cb510aaec6e2e0` |
| `st_linelocatepoint(geom1 postgis.geometry, geom2 postgis.geometry)` | function | `double precision` | `c` | immutable | False | `postadmin` | `postgis` | `4194f06adf52d8e9` |
| `st_linelocatepoint(postgis.geography, postgis.geography, use_spheroid boolean)` | function | `double precision` | `c` | immutable | False | `postadmin` | `postgis` | `8b58f1af3f6f50d3` |
| `st_linelocatepoint(text, text)` | function | `double precision` | `sql` | immutable | False | `postadmin` | `postgis` | `af8bfa4ee3d4f718` |
| `st_linemerge(postgis.geometry)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `74e266ff29333733` |
| `st_linemerge(postgis.geometry, boolean)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `74e266ff29333733` |
| `st_linestringfromwkb(bytea)` | function | `postgis.geometry` | `sql` | immutable | False | `postadmin` | `postgis` | `a3c4a05cdd8a963c` |
| `st_linestringfromwkb(bytea, integer)` | function | `postgis.geometry` | `sql` | immutable | False | `postadmin` | `postgis` | `f23bb5423ad9495f` |
| `st_linesubstring(postgis.geography, double precision, double precision)` | function | `postgis.geography` | `c` | immutable | False | `postadmin` | `postgis` | `57134a6c5fd76f01` |
| `st_linesubstring(postgis.geometry, double precision, double precision)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `0207b0c5442e1193` |
| `st_linesubstring(text, double precision, double precision)` | function | `postgis.geometry` | `sql` | immutable | False | `postadmin` | `postgis` | `8589ed60f64fc92b` |
| `st_linetocurve(geometry postgis.geometry)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `f50aea84d2a07eb6` |
| `st_locatealong(geometry postgis.geometry, measure double precision, leftrightoffset double precision)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `967b5ed371756653` |
| `st_locatebetween(geometry postgis.geometry, frommeasure double precision, tomeasure double precision, leftrightoffset double precision)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `9b2927ef4800d3b6` |
| `st_locatebetweenelevations(geometry postgis.geometry, fromelevation double precision, toelevation double precision)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `20fe8fedc09233fe` |
| `st_longestline(geom1 postgis.geometry, geom2 postgis.geometry)` | function | `postgis.geometry` | `sql` | immutable | False | `postadmin` | `postgis` | `e73b8640043eaf28` |
| `st_m(postgis.geometry)` | function | `double precision` | `c` | immutable | False | `postadmin` | `postgis` | `1d70a59505c2ab43` |
| `st_makebox2d(geom1 postgis.geometry, geom2 postgis.geometry)` | function | `postgis.box2d` | `c` | immutable | False | `postadmin` | `postgis` | `ed0c175a2ed0f0f0` |
| `st_makeenvelope(double precision, double precision, double precision, double precision, integer)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `69d8c81d425e4191` |
| `st_makeline(geom1 postgis.geometry, geom2 postgis.geometry)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `ac90d4132115f6fd` |
| `st_makeline(postgis.geometry)` | aggregate | `postgis.geometry` | `internal` | immutable | False | `postadmin` | `postgis` | `b91a54886cd0669a` |
| `st_makeline(postgis.geometry[])` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `64a70866646d2b4d` |
| `st_makepoint(double precision, double precision)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `c99613980345c1ff` |
| `st_makepoint(double precision, double precision, double precision)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `c99613980345c1ff` |
| `st_makepoint(double precision, double precision, double precision, double precision)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `c99613980345c1ff` |
| `st_makepointm(double precision, double precision, double precision)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `66514b6cd5a84bbe` |
| `st_makepolygon(postgis.geometry)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `50507ef0fc08f9d8` |
| `st_makepolygon(postgis.geometry, postgis.geometry[])` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `50507ef0fc08f9d8` |
| `st_makevalid(geom postgis.geometry, params text)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `036452bff5ca92db` |
| `st_makevalid(postgis.geometry)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `036452bff5ca92db` |
| `st_maxdistance(geom1 postgis.geometry, geom2 postgis.geometry)` | function | `double precision` | `sql` | immutable | False | `postadmin` | `postgis` | `6e731dd086cb83ee` |
| `st_maximuminscribedcircle(postgis.geometry, OUT center postgis.geometry, OUT nearest postgis.geometry, OUT radius double precision)` | function | `record` | `c` | immutable | False | `postadmin` | `postgis` | `6fd6d4e375c8f8ab` |
| `st_memcollect(postgis.geometry)` | aggregate | `postgis.geometry` | `internal` | immutable | False | `postadmin` | `postgis` | `b91a54886cd0669a` |
| `st_memsize(postgis.geometry)` | function | `integer` | `c` | immutable | False | `postadmin` | `postgis` | `37ef436466cd498b` |
| `st_memunion(postgis.geometry)` | aggregate | `postgis.geometry` | `internal` | immutable | False | `postadmin` | `postgis` | `b91a54886cd0669a` |
| `st_minimumboundingcircle(inputgeom postgis.geometry, segs_per_quarter integer)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `5ad72ffb9b82e90d` |
| `st_minimumboundingradius(postgis.geometry, OUT center postgis.geometry, OUT radius double precision)` | function | `record` | `c` | immutable | False | `postadmin` | `postgis` | `2a7b09eb1ef4a18e` |
| `st_minimumclearance(postgis.geometry)` | function | `double precision` | `c` | immutable | False | `postadmin` | `postgis` | `0fc9c9e7a7abdb7e` |
| `st_minimumclearanceline(postgis.geometry)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `40e9847c131a3750` |
| `st_mlinefromtext(text)` | function | `postgis.geometry` | `sql` | immutable | False | `postadmin` | `postgis` | `9f10c1d7436dc87b` |
| `st_mlinefromtext(text, integer)` | function | `postgis.geometry` | `sql` | immutable | False | `postadmin` | `postgis` | `9feb7e18fa36a11a` |
| `st_mlinefromwkb(bytea)` | function | `postgis.geometry` | `sql` | immutable | False | `postadmin` | `postgis` | `279bcb7f88ae9e18` |
| `st_mlinefromwkb(bytea, integer)` | function | `postgis.geometry` | `sql` | immutable | False | `postadmin` | `postgis` | `5ccdee3c40ab9cba` |
| `st_mpointfromtext(text)` | function | `postgis.geometry` | `sql` | immutable | False | `postadmin` | `postgis` | `de2c892adec97b53` |
| `st_mpointfromtext(text, integer)` | function | `postgis.geometry` | `sql` | immutable | False | `postadmin` | `postgis` | `7ab869708cb10d82` |
| `st_mpointfromwkb(bytea)` | function | `postgis.geometry` | `sql` | immutable | False | `postadmin` | `postgis` | `e3f85f8d1c698a4b` |
| `st_mpointfromwkb(bytea, integer)` | function | `postgis.geometry` | `sql` | immutable | False | `postadmin` | `postgis` | `0fe2ba0ac4f4a286` |
| `st_mpolyfromtext(text)` | function | `postgis.geometry` | `sql` | immutable | False | `postadmin` | `postgis` | `f9dc3e65035a6297` |
| `st_mpolyfromtext(text, integer)` | function | `postgis.geometry` | `sql` | immutable | False | `postadmin` | `postgis` | `2e59b730b5a990ca` |
| `st_mpolyfromwkb(bytea)` | function | `postgis.geometry` | `sql` | immutable | False | `postadmin` | `postgis` | `74d5fced4de6dcb4` |
| `st_mpolyfromwkb(bytea, integer)` | function | `postgis.geometry` | `sql` | immutable | False | `postadmin` | `postgis` | `26c602d97c591ed7` |
| `st_multi(postgis.geometry)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `62f230428f0f92c0` |
| `st_multilinefromwkb(bytea)` | function | `postgis.geometry` | `sql` | immutable | False | `postadmin` | `postgis` | `279bcb7f88ae9e18` |
| `st_multilinestringfromtext(text)` | function | `postgis.geometry` | `sql` | immutable | False | `postadmin` | `postgis` | `18fdf6fe48f964b5` |
| `st_multilinestringfromtext(text, integer)` | function | `postgis.geometry` | `sql` | immutable | False | `postadmin` | `postgis` | `6cc962fe7d8bfa23` |
| `st_multipointfromtext(text)` | function | `postgis.geometry` | `sql` | immutable | False | `postadmin` | `postgis` | `274a0c7e0df1380f` |
| `st_multipointfromwkb(bytea)` | function | `postgis.geometry` | `sql` | immutable | False | `postadmin` | `postgis` | `e3f85f8d1c698a4b` |
| `st_multipointfromwkb(bytea, integer)` | function | `postgis.geometry` | `sql` | immutable | False | `postadmin` | `postgis` | `479e5084f99c58b4` |
| `st_multipolyfromwkb(bytea)` | function | `postgis.geometry` | `sql` | immutable | False | `postadmin` | `postgis` | `74d5fced4de6dcb4` |
| `st_multipolyfromwkb(bytea, integer)` | function | `postgis.geometry` | `sql` | immutable | False | `postadmin` | `postgis` | `26c602d97c591ed7` |
| `st_multipolygonfromtext(text)` | function | `postgis.geometry` | `sql` | immutable | False | `postadmin` | `postgis` | `7dcca6aef5df0fd7` |
| `st_multipolygonfromtext(text, integer)` | function | `postgis.geometry` | `sql` | immutable | False | `postadmin` | `postgis` | `1de9285f9a566a79` |
| `st_ndims(postgis.geometry)` | function | `smallint` | `c` | immutable | False | `postadmin` | `postgis` | `7e068bd815d3dc0b` |
| `st_node(g postgis.geometry)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `752d896fdd0fd0ee` |
| `st_normalize(geom postgis.geometry)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `54c112ea45598903` |
| `st_npoints(postgis.geometry)` | function | `integer` | `c` | immutable | False | `postadmin` | `postgis` | `65c3b01e86590b7a` |
| `st_nrings(postgis.geometry)` | function | `integer` | `c` | immutable | False | `postadmin` | `postgis` | `55d7681715a2193b` |
| `st_numcurves(geometry postgis.geometry)` | function | `integer` | `c` | immutable | False | `postadmin` | `postgis` | `ea2e1d0bec58129f` |
| `st_numgeometries(postgis.geometry)` | function | `integer` | `c` | immutable | False | `postadmin` | `postgis` | `9488ceb23b542e3c` |
| `st_numinteriorring(postgis.geometry)` | function | `integer` | `c` | immutable | False | `postadmin` | `postgis` | `3c85c739999b7aa7` |
| `st_numinteriorrings(postgis.geometry)` | function | `integer` | `c` | immutable | False | `postadmin` | `postgis` | `3c85c739999b7aa7` |
| `st_numpatches(postgis.geometry)` | function | `integer` | `c` | immutable | False | `postadmin` | `postgis` | `b51bcbe2c9bb77e4` |
| `st_numpoints(postgis.geometry)` | function | `integer` | `c` | immutable | False | `postadmin` | `postgis` | `403346202039bd18` |
| `st_offsetcurve(line postgis.geometry, distance double precision, params text)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `a18519fd70007eb1` |
| `st_orderingequals(geom1 postgis.geometry, geom2 postgis.geometry)` | function | `boolean` | `c` | immutable | False | `postadmin` | `postgis` | `c598f26e429af09a` |
| `st_orientedenvelope(postgis.geometry)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `a3ca3df228300b16` |
| `st_overlaps(geom1 postgis.geometry, geom2 postgis.geometry)` | function | `boolean` | `c` | immutable | False | `postadmin` | `postgis` | `4bf21bf747dcea17` |
| `st_patchn(postgis.geometry, integer)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `2d8f6672d1ca5e81` |
| `st_perimeter(geog postgis.geography, use_spheroid boolean)` | function | `double precision` | `c` | immutable | False | `postadmin` | `postgis` | `25ea484c0585e515` |
| `st_perimeter(postgis.geometry)` | function | `double precision` | `c` | immutable | False | `postadmin` | `postgis` | `353a0f344a46cf66` |
| `st_perimeter2d(postgis.geometry)` | function | `double precision` | `c` | immutable | False | `postadmin` | `postgis` | `353a0f344a46cf66` |
| `st_point(double precision, double precision)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `c99613980345c1ff` |
| `st_point(double precision, double precision, srid integer)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `daffc4038ffa7a92` |
| `st_pointfromgeohash(text, integer)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `1c65415dc644d682` |
| `st_pointfromtext(text)` | function | `postgis.geometry` | `sql` | immutable | False | `postadmin` | `postgis` | `c69438519ccdd3f9` |
| `st_pointfromtext(text, integer)` | function | `postgis.geometry` | `sql` | immutable | False | `postadmin` | `postgis` | `b3be915a541533f3` |
| `st_pointfromwkb(bytea)` | function | `postgis.geometry` | `sql` | immutable | False | `postadmin` | `postgis` | `a1a94e5745d95283` |
| `st_pointfromwkb(bytea, integer)` | function | `postgis.geometry` | `sql` | immutable | False | `postadmin` | `postgis` | `f623b1725a0c6376` |
| `st_pointinsidecircle(postgis.geometry, double precision, double precision, double precision)` | function | `boolean` | `c` | immutable | False | `postadmin` | `postgis` | `0b4f545659c1852c` |
| `st_pointm(xcoordinate double precision, ycoordinate double precision, mcoordinate double precision, srid integer)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `2ac242cc65a100de` |
| `st_pointn(postgis.geometry, integer)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `752237733e3f640d` |
| `st_pointonsurface(postgis.geometry)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `e197bb17dc24fa02` |
| `st_points(postgis.geometry)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `c96eb6f84229eaec` |
| `st_pointz(xcoordinate double precision, ycoordinate double precision, zcoordinate double precision, srid integer)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `5d3f7c33d7e542af` |
| `st_pointzm(xcoordinate double precision, ycoordinate double precision, zcoordinate double precision, mcoordinate double precision, srid integer)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `50b45e1a41176a41` |
| `st_polyfromtext(text)` | function | `postgis.geometry` | `sql` | immutable | False | `postadmin` | `postgis` | `5ec03c57313837a6` |
| `st_polyfromtext(text, integer)` | function | `postgis.geometry` | `sql` | immutable | False | `postadmin` | `postgis` | `ac0bb9b2d76ec1b5` |
| `st_polyfromwkb(bytea)` | function | `postgis.geometry` | `sql` | immutable | False | `postadmin` | `postgis` | `d2023f18853ee2e0` |
| `st_polyfromwkb(bytea, integer)` | function | `postgis.geometry` | `sql` | immutable | False | `postadmin` | `postgis` | `49c1202ba91cc63d` |
| `st_polygon(postgis.geometry, integer)` | function | `postgis.geometry` | `sql` | immutable | False | `postadmin` | `postgis` | `b2bbfdf6b0fc9121` |
| `st_polygonfromtext(text)` | function | `postgis.geometry` | `sql` | immutable | False | `postadmin` | `postgis` | `9dc345f82b8c51ff` |
| `st_polygonfromtext(text, integer)` | function | `postgis.geometry` | `sql` | immutable | False | `postadmin` | `postgis` | `a55fc853e66e9597` |
| `st_polygonfromwkb(bytea)` | function | `postgis.geometry` | `sql` | immutable | False | `postadmin` | `postgis` | `d2023f18853ee2e0` |
| `st_polygonfromwkb(bytea, integer)` | function | `postgis.geometry` | `sql` | immutable | False | `postadmin` | `postgis` | `00b3166cc6ce93d1` |
| `st_polygonize(postgis.geometry)` | aggregate | `postgis.geometry` | `internal` | immutable | False | `postadmin` | `postgis` | `b91a54886cd0669a` |
| `st_polygonize(postgis.geometry[])` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `7c5838e7e6b2ebe3` |
| `st_project(geog postgis.geography, distance double precision, azimuth double precision)` | function | `postgis.geography` | `c` | immutable | False | `postadmin` | `postgis` | `42e02293bf8f5a5f` |
| `st_project(geog_from postgis.geography, geog_to postgis.geography, distance double precision)` | function | `postgis.geography` | `c` | immutable | False | `postadmin` | `postgis` | `eadf734ffa807306` |
| `st_project(geom1 postgis.geometry, distance double precision, azimuth double precision)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `e663d84a447c73c1` |
| `st_project(geom1 postgis.geometry, geom2 postgis.geometry, distance double precision)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `d05afd80b5d60e49` |
| `st_quantizecoordinates(g postgis.geometry, prec_x integer, prec_y integer, prec_z integer, prec_m integer)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `442a0bad8bbb21b9` |
| `st_reduceprecision(geom postgis.geometry, gridsize double precision)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `8741f12f134656c7` |
| `st_relate(geom1 postgis.geometry, geom2 postgis.geometry)` | function | `text` | `c` | immutable | False | `postadmin` | `postgis` | `d822e1318b28b82b` |
| `st_relate(geom1 postgis.geometry, geom2 postgis.geometry, integer)` | function | `text` | `c` | immutable | False | `postadmin` | `postgis` | `d822e1318b28b82b` |
| `st_relate(geom1 postgis.geometry, geom2 postgis.geometry, text)` | function | `boolean` | `c` | immutable | False | `postadmin` | `postgis` | `f2a59cd9150f36bd` |
| `st_relatematch(text, text)` | function | `boolean` | `c` | immutable | False | `postadmin` | `postgis` | `2ecd51b40e27a6eb` |
| `st_removeirrelevantpointsforview(postgis.geometry, postgis.box2d, boolean)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `e91e43c014e442a1` |
| `st_removepoint(postgis.geometry, integer)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `17eb77e3665f6baf` |
| `st_removerepeatedpoints(geom postgis.geometry, tolerance double precision)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `a6acca764c00fc88` |
| `st_removesmallparts(postgis.geometry, double precision, double precision)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `335dafffafa030d6` |
| `st_reverse(postgis.geometry)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `9258c8fcc53bb845` |
| `st_rotate(postgis.geometry, double precision)` | function | `postgis.geometry` | `sql` | immutable | False | `postadmin` | `postgis` | `c608decdecaf5e9d` |
| `st_rotate(postgis.geometry, double precision, double precision, double precision)` | function | `postgis.geometry` | `sql` | immutable | False | `postadmin` | `postgis` | `91367f53223f1509` |
| `st_rotate(postgis.geometry, double precision, postgis.geometry)` | function | `postgis.geometry` | `sql` | immutable | False | `postadmin` | `postgis` | `97d3b1054b2204b6` |
| `st_rotatex(postgis.geometry, double precision)` | function | `postgis.geometry` | `sql` | immutable | False | `postadmin` | `postgis` | `07525e2d03ba4c52` |
| `st_rotatey(postgis.geometry, double precision)` | function | `postgis.geometry` | `sql` | immutable | False | `postadmin` | `postgis` | `f2ffd84ce7b97662` |
| `st_rotatez(postgis.geometry, double precision)` | function | `postgis.geometry` | `sql` | immutable | False | `postadmin` | `postgis` | `732c504d0dd3061b` |
| `st_scale(postgis.geometry, double precision, double precision)` | function | `postgis.geometry` | `sql` | immutable | False | `postadmin` | `postgis` | `69ee3f8961efb15f` |
| `st_scale(postgis.geometry, double precision, double precision, double precision)` | function | `postgis.geometry` | `sql` | immutable | False | `postadmin` | `postgis` | `0bd572a3f497b5e9` |
| `st_scale(postgis.geometry, postgis.geometry)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `969c5c8dca3533ad` |
| `st_scale(postgis.geometry, postgis.geometry, origin postgis.geometry)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `969c5c8dca3533ad` |
| `st_scroll(postgis.geometry, postgis.geometry)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `8c8fc0992f82b1be` |
| `st_segmentize(geog postgis.geography, max_segment_length double precision)` | function | `postgis.geography` | `c` | immutable | False | `postadmin` | `postgis` | `a8e10ec5640457fa` |
| `st_segmentize(postgis.geometry, double precision)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `073c4b27381cd3d9` |
| `st_seteffectivearea(postgis.geometry, double precision, integer)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `61f75052e286dde1` |
| `st_setpoint(postgis.geometry, integer, postgis.geometry)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `1708505174ce319c` |
| `st_setsrid(geog postgis.geography, srid integer)` | function | `postgis.geography` | `c` | immutable | False | `postadmin` | `postgis` | `f438bcf58b711692` |
| `st_setsrid(geom postgis.geometry, srid integer)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `f438bcf58b711692` |
| `st_sharedpaths(geom1 postgis.geometry, geom2 postgis.geometry)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `20ed5eff631d2673` |
| `st_shiftlongitude(postgis.geometry)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `1552a0efe6ee0c8c` |
| `st_shortestline(geom1 postgis.geometry, geom2 postgis.geometry)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `ad68001e9e80b8f3` |
| `st_shortestline(postgis.geography, postgis.geography, use_spheroid boolean)` | function | `postgis.geography` | `c` | immutable | False | `postadmin` | `postgis` | `85491d709e02e0c1` |
| `st_shortestline(text, text)` | function | `postgis.geometry` | `sql` | immutable | False | `postadmin` | `postgis` | `b6c78a904806e4ca` |
| `st_simplify(postgis.geometry, double precision)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `35707cf8a221fcf4` |
| `st_simplify(postgis.geometry, double precision, boolean)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `35707cf8a221fcf4` |
| `st_simplifypolygonhull(geom postgis.geometry, vertex_fraction double precision, is_outer boolean)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `b545fee3ab8b3ea8` |
| `st_simplifypreservetopology(postgis.geometry, double precision)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `9fa9d1fcade02111` |
| `st_simplifyvw(postgis.geometry, double precision)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `61f75052e286dde1` |
| `st_snap(geom1 postgis.geometry, geom2 postgis.geometry, double precision)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `271688c45051a71a` |
| `st_snaptogrid(geom1 postgis.geometry, geom2 postgis.geometry, double precision, double precision, double precision, double precision)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `1714638f7f9e5c2b` |
| `st_snaptogrid(postgis.geometry, double precision)` | function | `postgis.geometry` | `sql` | immutable | False | `postadmin` | `postgis` | `4ca0d38d00fb04b3` |
| `st_snaptogrid(postgis.geometry, double precision, double precision)` | function | `postgis.geometry` | `sql` | immutable | False | `postadmin` | `postgis` | `0df02c9de9c03652` |
| `st_snaptogrid(postgis.geometry, double precision, double precision, double precision, double precision)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `d6152106b479f97d` |
| `st_split(geom1 postgis.geometry, geom2 postgis.geometry)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `f5df8dc64831303a` |
| `st_square(size double precision, cell_i integer, cell_j integer, origin postgis.geometry)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `3a858c92f1f5a1bc` |
| `st_squaregrid(size double precision, bounds postgis.geometry, OUT geom postgis.geometry, OUT i integer, OUT j integer)` | function | `SETOF record` | `c` | immutable | False | `postadmin` | `postgis` | `2bc9e1f152dc6dfa` |
| `st_srid(geog postgis.geography)` | function | `integer` | `c` | immutable | False | `postadmin` | `postgis` | `bd2a70723f531810` |
| `st_srid(geom postgis.geometry)` | function | `integer` | `c` | immutable | False | `postadmin` | `postgis` | `bd2a70723f531810` |
| `st_startpoint(postgis.geometry)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `aa7285068822f1b3` |
| `st_subdivide(geom postgis.geometry, maxvertices integer, gridsize double precision)` | function | `SETOF postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `435ba51c9b8e9b8b` |
| `st_summary(postgis.geography)` | function | `text` | `c` | immutable | False | `postadmin` | `postgis` | `3af1f6502bd4c323` |
| `st_summary(postgis.geometry)` | function | `text` | `c` | immutable | False | `postadmin` | `postgis` | `3af1f6502bd4c323` |
| `st_swapordinates(geom postgis.geometry, ords cstring)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `b26d00ee6a54a7e3` |
| `st_symdifference(geom1 postgis.geometry, geom2 postgis.geometry, gridsize double precision)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `a704068a47c459bc` |
| `st_symmetricdifference(geom1 postgis.geometry, geom2 postgis.geometry)` | function | `postgis.geometry` | `sql` | volatile | False | `postadmin` | `postgis` | `cf4f70fc1218559f` |
| `st_tileenvelope(zoom integer, x integer, y integer, bounds postgis.geometry, margin double precision)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `ac2059e124ae59c5` |
| `st_touches(geom1 postgis.geometry, geom2 postgis.geometry)` | function | `boolean` | `c` | immutable | False | `postadmin` | `postgis` | `6e80bd6ec6d7a214` |
| `st_transform(geom postgis.geometry, from_proj text, to_proj text)` | function | `postgis.geometry` | `sql` | immutable | False | `postadmin` | `postgis` | `f3ece518c1dd2758` |
| `st_transform(geom postgis.geometry, from_proj text, to_srid integer)` | function | `postgis.geometry` | `sql` | immutable | False | `postadmin` | `postgis` | `afc24a5c139d0bce` |
| `st_transform(geom postgis.geometry, to_proj text)` | function | `postgis.geometry` | `sql` | immutable | False | `postadmin` | `postgis` | `69accd2473a19f25` |
| `st_transform(postgis.geometry, integer)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `66d821e1b17a9a16` |
| `st_transformpipeline(geom postgis.geometry, pipeline text, to_srid integer)` | function | `postgis.geometry` | `sql` | immutable | False | `postadmin` | `postgis` | `283de43ce3402628` |
| `st_translate(postgis.geometry, double precision, double precision)` | function | `postgis.geometry` | `sql` | immutable | False | `postadmin` | `postgis` | `50450c2079f9b094` |
| `st_translate(postgis.geometry, double precision, double precision, double precision)` | function | `postgis.geometry` | `sql` | immutable | False | `postadmin` | `postgis` | `a23375ec6512c774` |
| `st_transscale(postgis.geometry, double precision, double precision, double precision, double precision)` | function | `postgis.geometry` | `sql` | immutable | False | `postadmin` | `postgis` | `198f7cce30441053` |
| `st_triangulatepolygon(g1 postgis.geometry)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `c0874001a8e1dc10` |
| `st_unaryunion(postgis.geometry, gridsize double precision)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `06dff6a21e68779d` |
| `st_union(geom1 postgis.geometry, geom2 postgis.geometry)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `37296d7856cd5839` |
| `st_union(geom1 postgis.geometry, geom2 postgis.geometry, gridsize double precision)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `37296d7856cd5839` |
| `st_union(postgis.geometry)` | aggregate | `postgis.geometry` | `internal` | immutable | False | `postadmin` | `postgis` | `b91a54886cd0669a` |
| `st_union(postgis.geometry, gridsize double precision)` | aggregate | `postgis.geometry` | `internal` | immutable | False | `postadmin` | `postgis` | `b91a54886cd0669a` |
| `st_union(postgis.geometry[])` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `d2a8a8c8913c78ea` |
| `st_voronoilines(g1 postgis.geometry, tolerance double precision, extend_to postgis.geometry)` | function | `postgis.geometry` | `sql` | immutable | False | `postadmin` | `postgis` | `3568fd2fb96bb906` |
| `st_voronoipolygons(g1 postgis.geometry, tolerance double precision, extend_to postgis.geometry)` | function | `postgis.geometry` | `sql` | immutable | False | `postadmin` | `postgis` | `090c777613d08f8f` |
| `st_within(geom1 postgis.geometry, geom2 postgis.geometry)` | function | `boolean` | `c` | immutable | False | `postadmin` | `postgis` | `8243f3969d042ff0` |
| `st_wkbtosql(wkb bytea)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `2fe4193e2cdf000b` |
| `st_wkttosql(text)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `3f5900028c42fa0b` |
| `st_wrapx(geom postgis.geometry, wrap double precision, move double precision)` | function | `postgis.geometry` | `c` | immutable | False | `postadmin` | `postgis` | `61b018d0884337ac` |
| `st_x(postgis.geometry)` | function | `double precision` | `c` | immutable | False | `postadmin` | `postgis` | `a95f84d617e7a674` |
| `st_xmax(postgis.box3d)` | function | `double precision` | `c` | immutable | False | `postadmin` | `postgis` | `749a836d41b63e9f` |
| `st_xmin(postgis.box3d)` | function | `double precision` | `c` | immutable | False | `postadmin` | `postgis` | `167315c73dc1961a` |
| `st_y(postgis.geometry)` | function | `double precision` | `c` | immutable | False | `postadmin` | `postgis` | `2ca9a1e31d4bc703` |
| `st_ymax(postgis.box3d)` | function | `double precision` | `c` | immutable | False | `postadmin` | `postgis` | `8e352cf9a2594209` |
| `st_ymin(postgis.box3d)` | function | `double precision` | `c` | immutable | False | `postadmin` | `postgis` | `d6909e298849689a` |
| `st_z(postgis.geometry)` | function | `double precision` | `c` | immutable | False | `postadmin` | `postgis` | `d6b7067dba2f7250` |
| `st_zmax(postgis.box3d)` | function | `double precision` | `c` | immutable | False | `postadmin` | `postgis` | `4f99cee5b50657e9` |
| `st_zmflag(postgis.geometry)` | function | `smallint` | `c` | immutable | False | `postadmin` | `postgis` | `29f6b7cef7dbbae8` |
| `st_zmin(postgis.box3d)` | function | `double precision` | `c` | immutable | False | `postadmin` | `postgis` | `30a127907aa7a618` |
| `text(postgis.geometry)` | function | `text` | `c` | immutable | False | `postadmin` | `postgis` | `24c3d56956a55a5c` |
| `updategeometrysrid(catalogn_name character varying, schema_name character varying, table_name character varying, column_name character varying, new_srid_in integer)` | function | `text` | `plpgsql` | volatile | False | `postadmin` | `postgis` | `2eb721cc9f6d67a8` |
| `updategeometrysrid(character varying, character varying, character varying, integer)` | function | `text` | `plpgsql` | volatile | False | `postadmin` | `postgis` | `94e365625101867d` |
| `updategeometrysrid(character varying, character varying, integer)` | function | `text` | `plpgsql` | volatile | False | `postadmin` | `postgis` | `fe9fc30b5a5e8904` |

## Schéma `revize`

### `revize.revize`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `id` | `integer` | True | — | — | `ee84eb05255bf597` |
| `budova` | `character varying(50)` | True | — | — | — |
| `datum` | `date` | True | — | — | — |
| `delka_platnosti` | `numeric(4,2)` | True | — | — | — |
| `datum_platnosti` | `date` | False | — | — | — |
| `typ_zarizeni` | `character varying(100)` | False | — | — | — |
| `nazev_revize` | `character varying(255)` | False | — | — | — |
| `dodavatel` | `character varying(200)` | False | — | — | — |
| `servisni_smlouva` | `character varying(500)` | False | — | — | — |
| `soubor` | `character varying(500)` | False | — | — | — |
| `poznamka` | `text` | False | — | — | — |
| `nahrazena_revizi_id` | `integer` | False | — | — | — |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `chk_revize_nahrazena_revizi_not_self` | CHECK | `nahrazena_revizi_id, id` | — | True | — | `5befd37fadef4951` |
| `fk_revize_nahrazena_revizi` | FK | `nahrazena_revizi_id` | `revize.revize(id)` | True | DELETE NO ACTION; UPDATE NO ACTION | `86bbfd4b10de5c9f` |
| `revize_budova_not_null` | NOT NULL | `budova` | — | True | — | `3d90113258f71458` |
| `revize_datum_not_null` | NOT NULL | `datum` | — | True | — | `6fd0745a06172517` |
| `revize_delka_platnosti_not_null` | NOT NULL | `delka_platnosti` | — | True | — | `0400ea2c2d21ac03` |
| `revize_id_not_null` | NOT NULL | `id` | — | True | — | `6d7506d8233cbea9` |
| `revize_pkey` | PK | `id` | — | True | — | `8c8464f42472e42e` |
| `uq_revize_budova_datum_soubor` | UNIQUE | `budova, datum, soubor` | — | True | — | `17ba25eb4f541920` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `idx_revize_budova` | `btree` | `budova` | False | False | True | — |
| `idx_revize_nahrazena_revizi_id` | `btree` | `nahrazena_revizi_id` | False | False | True | — |
| `idx_revize_platnost` | `btree` | `datum_platnosti` | False | False | True | — |
| `revize_pkey` | `btree` | `id` | True | True | True | — |
| `uq_revize_budova_datum_soubor` | `btree` | `budova, datum, soubor` | True | False | True | — |

Triggery včetně interních FK triggerů:

| Název | Čas | Událost | Úroveň | Režim | Interní | Funkce | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `RI_ConstraintTrigger_a_132654` | AFTER | DELETE | ROW | `O` | True | `pg_catalog.RI_FKey_noaction_del()` | `f2c8be891633b63d` |
| `RI_ConstraintTrigger_a_132655` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_noaction_upd()` | `d242315c011c11e0` |
| `RI_ConstraintTrigger_a_64076` | AFTER | DELETE | ROW | `O` | True | `pg_catalog.RI_FKey_noaction_del()` | `54dec386a61cb144` |
| `RI_ConstraintTrigger_a_64077` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_noaction_upd()` | `05a28cc403ea9aed` |
| `RI_ConstraintTrigger_c_132656` | AFTER | INSERT | ROW | `O` | True | `pg_catalog.RI_FKey_check_ins()` | `166fe94816934310` |
| `RI_ConstraintTrigger_c_132657` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_check_upd()` | `9e8f3222dd271920` |

### `revize.revize_zarizeni`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `id` | `integer` | True | — | — | `0425c2c22318f1fd` |
| `revize_id` | `integer` | True | — | — | — |
| `typ_zarizeni` | `character varying(100)` | True | — | — | — |
| `zarizeni_id` | `integer` | True | — | — | — |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `revize_zarizeni_id_not_null` | NOT NULL | `id` | — | True | — | `6d7506d8233cbea9` |
| `revize_zarizeni_pkey` | PK | `id` | — | True | — | `8c8464f42472e42e` |
| `revize_zarizeni_revize_id_fkey` | FK | `revize_id` | `revize.revize(id)` | True | DELETE NO ACTION; UPDATE NO ACTION | `7f07ee7ff182aa0b` |
| `revize_zarizeni_revize_id_not_null` | NOT NULL | `revize_id` | — | True | — | `0a8a4f681de633e0` |
| `revize_zarizeni_typ_zarizeni_not_null` | NOT NULL | `typ_zarizeni` | — | True | — | `23d79fbb83b911cf` |
| `revize_zarizeni_zarizeni_id_not_null` | NOT NULL | `zarizeni_id` | — | True | — | `b88daafe3bb30260` |
| `uq_revize_zarizeni_revize_typ_id` | UNIQUE | `revize_id, typ_zarizeni, zarizeni_id` | — | True | — | `612c15efcb580563` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `idx_revize_zarizeni_typ_id` | `btree` | `typ_zarizeni, zarizeni_id` | False | False | True | — |
| `ix_revize_revize_zarizeni_typ_zarizeni` | `btree` | `typ_zarizeni` | False | False | True | — |
| `ix_revize_revize_zarizeni_zarizeni_id` | `btree` | `zarizeni_id` | False | False | True | — |
| `revize_zarizeni_pkey` | `btree` | `id` | True | True | True | — |
| `uq_revize_zarizeni_revize_typ_id` | `btree` | `revize_id, typ_zarizeni, zarizeni_id` | True | False | True | — |

Triggery včetně interních FK triggerů:

| Název | Čas | Událost | Úroveň | Režim | Interní | Funkce | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `RI_ConstraintTrigger_c_64078` | AFTER | INSERT | ROW | `O` | True | `pg_catalog.RI_FKey_check_ins()` | `ab966ee9a00655ac` |
| `RI_ConstraintTrigger_c_64079` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_check_upd()` | `6ef0227b25e3d326` |

### `revize.v_aktualni_revize`

Typ: **view**; vlastník: `tra`; definice SQL: SHA-256 `ed795491f43eb1ac`; zdrojové relace: `revize.revize`, `revize.revize_zarizeni`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `zarizeni_id` | `integer` | False | — | — | — |
| `revize_id` | `integer` | False | — | — | — |
| `budova` | `character varying(50)` | False | — | — | — |
| `datum` | `date` | False | — | — | — |
| `delka_platnosti` | `numeric(4,2)` | False | — | — | — |
| `datum_platnosti` | `date` | False | — | — | — |
| `typ_zarizeni` | `character varying(100)` | False | — | — | — |
| `nazev_revize` | `character varying(255)` | False | — | — | — |
| `dodavatel` | `character varying(200)` | False | — | — | — |
| `servisni_smlouva` | `character varying(500)` | False | — | — | — |
| `soubor` | `character varying(500)` | False | — | — | — |
| `poznamka` | `text` | False | — | — | — |

### `revize.v_mapa_terminy_zarizeni`

Typ: **view**; vlastník: `tra`; definice SQL: SHA-256 `6ed7ca13d692d988`; zdrojové relace: `evidence.v_DVEŘE`, `evidence.v_HASÍCÍ PŘÍSTROJE`, `evidence.v_HROMOSVODY`, `evidence.v_HYDRANTY`, `evidence.v_KALORIMETRY`, `evidence.v_KLIMATIZACE`, `evidence.v_PLYNOMĚRY`, `evidence.v_PLYNOVÁ ZAŘÍZENÍ`, `evidence.v_POŽÁRNÍ ROLETY`, `evidence.v_RYCHLOBĚŽNÉ ROLETY`, `evidence.v_SEKČNÍ VRATA`, `evidence.v_SPALINOVÉ CESTY`, `evidence.v_TLAKOVÉ NÁDOBY`, `evidence.v_VODOMĚRY`, `evidence.v_VZT`, `evidence.v_VÝTAHY`, `evidence.v_ZDVIHACÍ PLOŠINY`, `evidence.v_ZÁVORY`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `map_id` | `text` | False | — | — | — |
| `typ_zarizeni` | `text` | False | — | — | — |
| `typ_terminu` | `text` | False | — | — | — |
| `zarizeni_id` | `bigint` | False | — | — | — |
| `geom` | `postgis.geometry` | False | — | — | — |
| `budova` | `text` | False | — | — | — |
| `patro` | `text` | False | — | — | — |
| `mistnost_id` | `text` | False | — | — | — |
| `mistnost` | `text` | False | — | — | — |
| `identifikace` | `text` | False | — | — | — |
| `seriove_cislo` | `text` | False | — | — | — |
| `mbus` | `text` | False | — | — | — |
| `revize_id` | `integer` | False | — | — | — |
| `termin_nazev` | `text` | False | — | — | — |
| `datum_provedeni` | `date` | False | — | — | — |
| `datum_platnosti` | `date` | False | — | — | — |
| `delka_platnosti` | `numeric(4,2)` | False | — | — | — |
| `dnu_do_konce` | `integer` | False | — | — | — |
| `stav_terminu` | `text` | False | — | — | — |
| `stav_terminu_poradi` | `integer` | False | — | — | — |
| `foto` | `text` | False | — | — | — |
| `posledni_mereni_datum` | `timestamp without time zone` | False | — | — | — |
| `posledni_stav` | `double precision` | False | — | — | — |
| `poznamka` | `text` | False | — | — | — |
| `servisni_smlouva` | `text` | False | — | — | — |
| `revize_soubor` | `text` | False | — | — | — |

### `revize.revize_id_seq`

Typ: **sequence**; vlastník: `tra`.

| Datový typ | Start | Krok | Min | Max | Cache | Cyklus | Vlastněný sloupec |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `integer` | 1 | 1 | 1 | 2147483647 | 1 | False | `revize.revize.id` |

### `revize.revize_zarizeni_id_seq`

Typ: **sequence**; vlastník: `tra`.

| Datový typ | Start | Krok | Min | Max | Cache | Cyklus | Vlastněný sloupec |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `integer` | 1 | 1 | 1 | 2147483647 | 1 | False | `revize.revize_zarizeni.id` |

### Typy, enumy a domény

| Název | Druh | Základní typ | Enum hodnoty | Rozšíření |
| --- | --- | --- | --- | --- |
| — | — | — | — | — |

### Funkce, procedury a agregáty

| Signatura | Druh | Vrací | Jazyk | Volatilita | SECURITY DEFINER | Vlastník | Rozšíření | Zdroj SHA-256 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| — | — | — | — | — | — | — | — | — |

## Schéma `web_search`

### `web_search.monitors`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `id` | `integer` | True | — | — | `71f6bdb0dbbcdedb` |
| `url` | `character varying(550)` | True | — | — | — |
| `vyrazy` | `text` | True | — | — | — |
| `email` | `character varying(250)` | True | — | — | — |
| `last_run` | `timestamp without time zone` | False | — | — | — |
| `created` | `timestamp without time zone` | True | — | — | — |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `monitors_created_not_null` | NOT NULL | `created` | — | True | — | `14d10e8a46f3aa24` |
| `monitors_email_not_null` | NOT NULL | `email` | — | True | — | `cfd44c66f5260638` |
| `monitors_id_not_null` | NOT NULL | `id` | — | True | — | `6d7506d8233cbea9` |
| `monitors_pkey` | PK | `id` | — | True | — | `8c8464f42472e42e` |
| `monitors_url_not_null` | NOT NULL | `url` | — | True | — | `1362bebf73b3b72b` |
| `monitors_vyrazy_not_null` | NOT NULL | `vyrazy` | — | True | — | `fe5ca78a3be2e671` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `ix_web_search_monitors_id` | `btree` | `id` | False | False | True | — |
| `monitors_pkey` | `btree` | `id` | True | True | True | — |

Triggery včetně interních FK triggerů:

| Název | Čas | Událost | Úroveň | Režim | Interní | Funkce | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `RI_ConstraintTrigger_a_17895` | AFTER | DELETE | ROW | `O` | True | `pg_catalog.RI_FKey_cascade_del()` | `09b2b42b7fb0f558` |
| `RI_ConstraintTrigger_a_17896` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_noaction_upd()` | `5876de322b332a71` |

### `web_search.results`

Typ: **table**; vlastník: `tra`.

| Sloupec | Typ | NOT NULL | Identita | Generovaný | Default SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `id` | `integer` | True | — | — | `db9f31e550592ee9` |
| `monitor_id` | `integer` | True | — | — | — |
| `url` | `character varying(550)` | True | — | — | — |
| `vyraz` | `character varying(550)` | True | — | — | — |
| `snippet` | `text` | False | — | — | — |
| `odkaz` | `character varying(550)` | False | — | — | — |
| `datum` | `timestamp without time zone` | True | — | — | — |
| `notified` | `boolean` | True | — | — | — |

Omezení:

| Název | Typ | Sloupce | Odkazuje na | Validováno | Akce FK | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `results_datum_not_null` | NOT NULL | `datum` | — | True | — | `6fd0745a06172517` |
| `results_id_not_null` | NOT NULL | `id` | — | True | — | `6d7506d8233cbea9` |
| `results_monitor_id_fkey` | FK | `monitor_id` | `web_search.monitors(id)` | True | DELETE CASCADE; UPDATE NO ACTION | `eb7dd8e7074de429` |
| `results_monitor_id_not_null` | NOT NULL | `monitor_id` | — | True | — | `122cea2d66d07de1` |
| `results_notified_not_null` | NOT NULL | `notified` | — | True | — | `3eee3d3d224f9b17` |
| `results_pkey` | PK | `id` | — | True | — | `8c8464f42472e42e` |
| `results_url_not_null` | NOT NULL | `url` | — | True | — | `1362bebf73b3b72b` |
| `results_vyraz_not_null` | NOT NULL | `vyraz` | — | True | — | `6e66ed4306ac1786` |

Indexy:

| Název | Metoda | Klíče/výrazy | UNIQUE | PK | Platný | Predikát SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `ix_web_search_results_id` | `btree` | `id` | False | False | True | — |
| `results_pkey` | `btree` | `id` | True | True | True | — |

Triggery včetně interních FK triggerů:

| Název | Čas | Událost | Úroveň | Režim | Interní | Funkce | DDL SHA-256 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `RI_ConstraintTrigger_c_17897` | AFTER | INSERT | ROW | `O` | True | `pg_catalog.RI_FKey_check_ins()` | `495c07350e0256da` |
| `RI_ConstraintTrigger_c_17898` | AFTER | UPDATE | ROW | `O` | True | `pg_catalog.RI_FKey_check_upd()` | `644d8fa775a73a2c` |

### `web_search.monitors_id_seq`

Typ: **sequence**; vlastník: `tra`.

| Datový typ | Start | Krok | Min | Max | Cache | Cyklus | Vlastněný sloupec |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `integer` | 1 | 1 | 1 | 2147483647 | 1 | False | `web_search.monitors.id` |

### `web_search.results_id_seq`

Typ: **sequence**; vlastník: `tra`.

| Datový typ | Start | Krok | Min | Max | Cache | Cyklus | Vlastněný sloupec |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `integer` | 1 | 1 | 1 | 2147483647 | 1 | False | `web_search.results.id` |

### Typy, enumy a domény

| Název | Druh | Základní typ | Enum hodnoty | Rozšíření |
| --- | --- | --- | --- | --- |
| — | — | — | — | — |

### Funkce, procedury a agregáty

| Signatura | Druh | Vrací | Jazyk | Volatilita | SECURITY DEFINER | Vlastník | Rozšíření | Zdroj SHA-256 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| — | — | — | — | — | — | — | — | — |

## Ověření inventáře

Počty vycházejí z jednoho katalogového snímku. Otisk souhrnných počtů: `94d1c122b12c15d3`.

Zkratky režimu triggerů: `O` běžně aktivní, `D` vypnutý, `R` jen replica, `A` vždy. Poznámka: zápis `NOT NULL` a defaultu u view odráží katalog pohledu, nikoli přímo zdrojovou tabulku.

Zápis `—` u závislostí pohledu znamená žádnou vazbu na inventorované nesystémové relace; závislosti na `pg_catalog` se zde neuvádějí. Katalog neprokazuje, že dynamické SQL ve funkcích používá jen uvedené objekty. Autorizace, role, granty, aktuální sekvenční hodnoty, obsah tabulek, externí MSSQL a samotné soubory serveru nejsou součástí této mapy.

---

# MSSQL: katalogový snímek

Katalogový snímek: 2026-11-24T14:12:20+00:00; databáze: `monitoring`; SQL Server `16.0.4295.3` (Standard Edition (64-bit)).

Zdroj: systémové katalogy SQL Serveru, jen čtení. Neobsahuje řádky tabulek, hesla, připojení, texty SQL modulů, výrazy defaultů ani oprávnění. Otisky SHA-256 slouží k rozpoznání změny definice, ne k její obnově.

## Rozsah MSSQL

| Schéma |
| --- |
| dbo |

| Druh | Počet |
| --- | --- |
| Tabulky | 16 |
| Views | 15 |
| Skalární funkce | 1 |
| Inline funkce | 0 |
| Tabulkové funkce | 0 |
| Procedury | 2 |
| Triggery | 0 |
| Sekvence | 0 |
| Synonyma | 0 |
| Primární klíče | 12 |
| Jedinečná omezení | 10 |
| Cizí klíče | 2 |
| CHECK omezení | 0 |
| DEFAULT omezení | 0 |

## Tabulky MSSQL

### `dbo.Mereni_Elektro`

Temporal: `NON_TEMPORAL_TABLE`; memory optimized: `False`; FileTable: `False`.

| Sloupec | Typ | NULL | IDENTITY | DEFAULT jméno | Výchozí SHA-256 | Výpočet SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| recid | int | ne | (1,1) | — | — | — |
| identifikace | varchar | ano | — | — | — | — |
| seriove_cislo | int | ano | — | — | — | — |
| spotreba_T1 | float | ano | — | — | — | — |
| spotreba_T2 | float | ano | — | — | — | — |
| platne | bit | ano | — | — | — | — |
| datum | datetime | ano | — | — | — | — |

| Klíč | Druh | Sloupce |
| --- | --- | --- |
| — | — | — |

| FK | Sloupce | Cíl | ON DELETE | ON UPDATE | Disabled | Untrusted |
| --- | --- | --- | --- | --- | --- | --- |
| — | — | — | — | — | — | — |

| CHECK | Definice SHA-256 | Disabled | Untrusted |
| --- | --- | --- | --- |
| — | — | — | — |

| Index | Druh | Jedinečný | PK | UQ | Klíčové sloupce | INCLUDE | Filtr SHA-256 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [heap] | HEAP | False | False | False | — | — | — |

| Závislost | Rozlišení |
| --- | --- |
| — | — |

### `dbo.Mereni_elektromery`

Temporal: `NON_TEMPORAL_TABLE`; memory optimized: `False`; FileTable: `False`.

| Sloupec | Typ | NULL | IDENTITY | DEFAULT jméno | Výchozí SHA-256 | Výpočet SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| recid | int | ne | (1,1) | — | — | — |
| identifikace | varchar | ano | — | — | — | — |
| seriove_cislo | bigint | ano | — | — | — | — |
| vt | float | ano | — | — | — | — |
| nt | float | ano | — | — | — | — |
| total | float | ano | — | — | — | — |
| date | datetime | ano | — | — | — | — |
| softlink_id | bigint | ano | — | — | — | — |
| vt_var_id | bigint | ano | — | — | — | — |
| nt_var_id | bigint | ano | — | — | — | — |
| total_var_id | bigint | ano | — | — | — | — |

| Klíč | Druh | Sloupce |
| --- | --- | --- |
| PK__Mereni_e__1B427A0AE6EB4634 | PRIMARY_KEY_CONSTRAINT | recid |

| FK | Sloupce | Cíl | ON DELETE | ON UPDATE | Disabled | Untrusted |
| --- | --- | --- | --- | --- | --- | --- |
| FK__Mereni_el__ident__58671BC9 | identifikace | dbo.Zarizeni_elektromery(identifikace) | NO_ACTION | NO_ACTION | False | False |

| CHECK | Definice SHA-256 | Disabled | Untrusted |
| --- | --- | --- | --- |
| — | — | — | — |

| Index | Druh | Jedinečný | PK | UQ | Klíčové sloupce | INCLUDE | Filtr SHA-256 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| PK__Mereni_e__1B427A0AE6EB4634 | CLUSTERED | True | True | False | recid | — | — |

| Závislost | Rozlišení |
| --- | --- |
| — | — |

### `dbo.Mereni_Kalorimetr`

Temporal: `NON_TEMPORAL_TABLE`; memory optimized: `False`; FileTable: `False`.

| Sloupec | Typ | NULL | IDENTITY | DEFAULT jméno | Výchozí SHA-256 | Výpočet SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| recid | int | ne | (1,1) | — | — | — |
| identifikace | varchar | ano | — | — | — | — |
| seriove_cislo | int | ano | — | — | — | — |
| spotreba_energie | float | ano | — | — | — | — |
| objem | float | ano | — | — | — | — |
| platne | bit | ano | — | — | — | — |
| datum | datetime | ano | — | — | — | — |

| Klíč | Druh | Sloupce |
| --- | --- | --- |
| — | — | — |

| FK | Sloupce | Cíl | ON DELETE | ON UPDATE | Disabled | Untrusted |
| --- | --- | --- | --- | --- | --- | --- |
| — | — | — | — | — | — | — |

| CHECK | Definice SHA-256 | Disabled | Untrusted |
| --- | --- | --- | --- |
| — | — | — | — |

| Index | Druh | Jedinečný | PK | UQ | Klíčové sloupce | INCLUDE | Filtr SHA-256 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [heap] | HEAP | False | False | False | — | — | — |

| Závislost | Rozlišení |
| --- | --- |
| — | — |

### `dbo.Mereni_manometry`

Temporal: `NON_TEMPORAL_TABLE`; memory optimized: `False`; FileTable: `False`.

| Sloupec | Typ | NULL | IDENTITY | DEFAULT jméno | Výchozí SHA-256 | Výpočet SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| recid | int | ne | (1,1) | — | — | — |
| identifikace | varchar | ano | — | — | — | — |
| seriove_cislo | varchar | ne | — | — | — | — |
| hodnota | float | ano | — | — | — | — |
| platne | bit | ano | — | — | — | — |
| date | datetime | ano | — | — | — | — |

| Klíč | Druh | Sloupce |
| --- | --- | --- |
| PK__Mereni_m__1B427A0AB946B8C0 | PRIMARY_KEY_CONSTRAINT | recid |

| FK | Sloupce | Cíl | ON DELETE | ON UPDATE | Disabled | Untrusted |
| --- | --- | --- | --- | --- | --- | --- |
| FK__Mereni_ma__ident__1975C517 | identifikace | dbo.Zarizeni_manometry(identifikace) | NO_ACTION | NO_ACTION | False | False |

| CHECK | Definice SHA-256 | Disabled | Untrusted |
| --- | --- | --- | --- |
| — | — | — | — |

| Index | Druh | Jedinečný | PK | UQ | Klíčové sloupce | INCLUDE | Filtr SHA-256 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| PK__Mereni_m__1B427A0AB946B8C0 | CLUSTERED | True | True | False | recid | — | — |

| Závislost | Rozlišení |
| --- | --- |
| — | — |

### `dbo.Mereni_plynomery`

Temporal: `NON_TEMPORAL_TABLE`; memory optimized: `False`; FileTable: `False`.

| Sloupec | Typ | NULL | IDENTITY | DEFAULT jméno | Výchozí SHA-256 | Výpočet SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| recid | int | ne | (1,1) | — | — | — |
| identifikace | varchar | ano | — | — | — | — |
| seriove_cislo | int | ano | — | — | — | — |
| objem | float | ano | — | — | — | — |
| platne | bit | ano | — | — | — | — |
| date | datetime | ano | — | — | — | — |

| Klíč | Druh | Sloupce |
| --- | --- | --- |
| PK__Mereni_p__1B427A0AB1AA65AB | PRIMARY_KEY_CONSTRAINT | recid |

| FK | Sloupce | Cíl | ON DELETE | ON UPDATE | Disabled | Untrusted |
| --- | --- | --- | --- | --- | --- | --- |
| — | — | — | — | — | — | — |

| CHECK | Definice SHA-256 | Disabled | Untrusted |
| --- | --- | --- | --- |
| — | — | — | — |

| Index | Druh | Jedinečný | PK | UQ | Klíčové sloupce | INCLUDE | Filtr SHA-256 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| PK__Mereni_p__1B427A0AB1AA65AB | CLUSTERED | True | True | False | recid | — | — |

| Závislost | Rozlišení |
| --- | --- |
| — | — |

### `dbo.Mereni_vodomery`

Temporal: `NON_TEMPORAL_TABLE`; memory optimized: `False`; FileTable: `False`.

| Sloupec | Typ | NULL | IDENTITY | DEFAULT jméno | Výchozí SHA-256 | Výpočet SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| recid | int | ne | (1,1) | — | — | — |
| identifikace | varchar | ano | — | — | — | — |
| seriove_cislo | int | ano | — | — | — | — |
| objem | float | ano | — | — | — | — |
| platne | bit | ano | — | — | — | — |
| date | datetime | ano | — | — | — | — |

| Klíč | Druh | Sloupce |
| --- | --- | --- |
| — | — | — |

| FK | Sloupce | Cíl | ON DELETE | ON UPDATE | Disabled | Untrusted |
| --- | --- | --- | --- | --- | --- | --- |
| — | — | — | — | — | — | — |

| CHECK | Definice SHA-256 | Disabled | Untrusted |
| --- | --- | --- | --- |
| — | — | — | — |

| Index | Druh | Jedinečný | PK | UQ | Klíčové sloupce | INCLUDE | Filtr SHA-256 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [heap] | HEAP | False | False | False | — | — | — |
| qgs__idx | NONCLUSTERED | False | False | False | identifikace | — | — |

| Závislost | Rozlišení |
| --- | --- |
| — | — |

### `dbo.x_Mereni_Elektro_archiv_puvodni`

Temporal: `NON_TEMPORAL_TABLE`; memory optimized: `False`; FileTable: `False`.

| Sloupec | Typ | NULL | IDENTITY | DEFAULT jméno | Výchozí SHA-256 | Výpočet SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| recid | int | ne | (1,1) | — | — | — |
| identifikace | varchar | ano | — | — | — | — |
| seriove_cislo | int | ano | — | — | — | — |
| spotreba_T1 | float | ano | — | — | — | — |
| spotreba_T2 | float | ano | — | — | — | — |
| platne | bit | ano | — | — | — | — |
| datum | datetime | ano | — | — | — | — |

| Klíč | Druh | Sloupce |
| --- | --- | --- |
| — | — | — |

| FK | Sloupce | Cíl | ON DELETE | ON UPDATE | Disabled | Untrusted |
| --- | --- | --- | --- | --- | --- | --- |
| — | — | — | — | — | — | — |

| CHECK | Definice SHA-256 | Disabled | Untrusted |
| --- | --- | --- | --- |
| — | — | — | — |

| Index | Druh | Jedinečný | PK | UQ | Klíčové sloupce | INCLUDE | Filtr SHA-256 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [heap] | HEAP | False | False | False | — | — | — |

| Závislost | Rozlišení |
| --- | --- |
| — | — |

### `dbo.x_Mista_Elektro`

Temporal: `NON_TEMPORAL_TABLE`; memory optimized: `False`; FileTable: `False`.

| Sloupec | Typ | NULL | IDENTITY | DEFAULT jméno | Výchozí SHA-256 | Výpočet SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| identifikace | varchar | ne | — | — | — | — |
| Cislo | bigint | ano | — | — | — | — |
| softlink_id | bigint | ano | — | — | — | — |
| EAN | bigint | ano | — | — | — | — |
| Nazev | varchar | ano | — | — | — | — |
| podruzny | varchar | ano | — | — | — | — |
| Spotreba | varchar | ano | — | — | — | — |
| mistnost | varchar | ano | — | — | — | — |
| objekt | varchar | ano | — | — | — | — |
| Umisteni | varchar | ano | — | — | — | — |
| Odberatel | varchar | ano | — | — | — | — |
| platnost_cejchu | datetime | ano | — | — | — | — |
| Poznamka | varchar | ano | — | — | — | — |
| typ | varchar | ano | — | — | — | — |
| Rozvadec | varchar | ano | — | — | — | — |
| Datum | date | ano | — | — | — | — |
| Oznaceni | varchar | ano | — | — | — | — |
| typ_tarifu | varchar | ano | — | — | — | — |
| platnost_od | date | ano | — | — | — | — |
| platnost_do | date | ano | — | — | — | — |
| plomb | varchar | ano | — | — | — | — |
| mis_id | bigint | ano | — | — | — | — |
| met_id | bigint | ano | — | — | — | — |

| Klíč | Druh | Sloupce |
| --- | --- | --- |
| PK__Zarizeni__01023D6D27ECDEE1 | PRIMARY_KEY_CONSTRAINT | identifikace |
| UQ__Zarizeni__01023D6CE7C0BDDB | UNIQUE_CONSTRAINT | identifikace |

| FK | Sloupce | Cíl | ON DELETE | ON UPDATE | Disabled | Untrusted |
| --- | --- | --- | --- | --- | --- | --- |
| — | — | — | — | — | — | — |

| CHECK | Definice SHA-256 | Disabled | Untrusted |
| --- | --- | --- | --- |
| — | — | — | — |

| Index | Druh | Jedinečný | PK | UQ | Klíčové sloupce | INCLUDE | Filtr SHA-256 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| PK__Zarizeni__01023D6D27ECDEE1 | CLUSTERED | True | True | False | identifikace | — | — |
| UQ__Zarizeni__01023D6CE7C0BDDB | NONCLUSTERED | True | False | True | identifikace | — | — |

| Závislost | Rozlišení |
| --- | --- |
| — | — |

### `dbo.x_Mista_Elektro_puvodni`

Temporal: `NON_TEMPORAL_TABLE`; memory optimized: `False`; FileTable: `False`.

| Sloupec | Typ | NULL | IDENTITY | DEFAULT jméno | Výchozí SHA-256 | Výpočet SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| identifikace | varchar | ne | — | — | — | — |
| Nazev | nvarchar | ano | — | — | — | — |
| Umisteni | nvarchar | ano | — | — | — | — |
| Cislo | nvarchar | ano | — | — | — | — |
| EAN | varchar | ano | — | — | — | — |
| Oznaceni | nvarchar | ano | — | — | — | — |
| Rozvadec | nvarchar | ano | — | — | — | — |
| Datum | date | ano | — | — | — | — |
| Odberatel | nvarchar | ano | — | — | — | — |
| Spotreba | nvarchar | ano | — | — | — | — |
| Poznamka | nvarchar | ano | — | — | — | — |

| Klíč | Druh | Sloupce |
| --- | --- | --- |
| PK_Elektro_Mista | PRIMARY_KEY_CONSTRAINT | identifikace |

| FK | Sloupce | Cíl | ON DELETE | ON UPDATE | Disabled | Untrusted |
| --- | --- | --- | --- | --- | --- | --- |
| — | — | — | — | — | — | — |

| CHECK | Definice SHA-256 | Disabled | Untrusted |
| --- | --- | --- | --- |
| — | — | — | — |

| Index | Druh | Jedinečný | PK | UQ | Klíčové sloupce | INCLUDE | Filtr SHA-256 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| PK_Elektro_Mista | CLUSTERED | True | True | False | identifikace | — | — |

| Závislost | Rozlišení |
| --- | --- |
| — | — |

### `dbo.x_Mista_Voda`

Temporal: `NON_TEMPORAL_TABLE`; memory optimized: `False`; FileTable: `False`.

| Sloupec | Typ | NULL | IDENTITY | DEFAULT jméno | Výchozí SHA-256 | Výpočet SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| identifikace | varchar | ne | — | — | — | — |
| VyrobniCislo | varchar | ano | — | — | — | — |
| VyrobniCisloModulu | varchar | ne | — | — | — | — |
| Oznaceni | varchar | ano | — | — | — | — |
| podruzny | varchar | ano | — | — | — | — |
| mistnost | varchar | ano | — | — | — | — |
| objekt | varchar | ano | — | — | — | — |
| Umisteni | varchar | ano | — | — | — | — |
| Spotreba | varchar | ano | — | — | — | — |
| Odberatel | varchar | ano | — | — | — | — |
| platnost_cejchu | datetime | ano | — | — | — | — |
| redukcni_ventil | varchar | ano | — | — | — | — |
| filtr | varchar | ano | — | — | — | — |
| Poznamka | varchar | ano | — | — | — | — |
| Datum | date | ano | — | — | — | — |
| Redukce | varchar | ano | — | — | — | — |

| Klíč | Druh | Sloupce |
| --- | --- | --- |
| PK__Zarizeni__01023D6D884BEA6B | PRIMARY_KEY_CONSTRAINT | identifikace |
| UQ__Zarizeni__01023D6C659635AF | UNIQUE_CONSTRAINT | identifikace |

| FK | Sloupce | Cíl | ON DELETE | ON UPDATE | Disabled | Untrusted |
| --- | --- | --- | --- | --- | --- | --- |
| — | — | — | — | — | — | — |

| CHECK | Definice SHA-256 | Disabled | Untrusted |
| --- | --- | --- | --- |
| — | — | — | — |

| Index | Druh | Jedinečný | PK | UQ | Klíčové sloupce | INCLUDE | Filtr SHA-256 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| PK__Zarizeni__01023D6D884BEA6B | CLUSTERED | True | True | False | identifikace | — | — |
| UQ__Zarizeni__01023D6C659635AF | NONCLUSTERED | True | False | True | identifikace | — | — |

| Závislost | Rozlišení |
| --- | --- |
| — | — |

### `dbo.x_Mista_Voda_puvodni`

Temporal: `NON_TEMPORAL_TABLE`; memory optimized: `False`; FileTable: `False`.

| Sloupec | Typ | NULL | IDENTITY | DEFAULT jméno | Výchozí SHA-256 | Výpočet SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| identifikace | varchar | ne | — | — | — | — |
| Oznaceni | nvarchar | ano | — | — | — | — |
| VyrobniCislo | nvarchar | ano | — | — | — | — |
| VyrobniCisloModulu | nvarchar | ano | — | — | — | — |
| Umisteni | nvarchar | ano | — | — | — | — |
| Datum | date | ano | — | — | — | — |
| Redukce | nvarchar | ano | — | — | — | — |
| Spotreba | nvarchar | ano | — | — | — | — |
| Odberatel | nvarchar | ano | — | — | — | — |
| Poznamka | nvarchar | ano | — | — | — | — |

| Klíč | Druh | Sloupce |
| --- | --- | --- |
| PK_Mista_Voda | PRIMARY_KEY_CONSTRAINT | identifikace |

| FK | Sloupce | Cíl | ON DELETE | ON UPDATE | Disabled | Untrusted |
| --- | --- | --- | --- | --- | --- | --- |
| — | — | — | — | — | — | — |

| CHECK | Definice SHA-256 | Disabled | Untrusted |
| --- | --- | --- | --- |
| — | — | — | — |

| Index | Druh | Jedinečný | PK | UQ | Klíčové sloupce | INCLUDE | Filtr SHA-256 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| PK_Mista_Voda | CLUSTERED | True | True | False | identifikace | — | — |

| Závislost | Rozlišení |
| --- | --- |
| — | — |

### `dbo.Zarizeni_elektromery`

Temporal: `NON_TEMPORAL_TABLE`; memory optimized: `False`; FileTable: `False`.

| Sloupec | Typ | NULL | IDENTITY | DEFAULT jméno | Výchozí SHA-256 | Výpočet SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| identifikace | varchar | ne | — | — | — | — |
| seriove_cislo | bigint | ano | — | — | — | — |
| softlink_id | bigint | ano | — | — | — | — |
| EAN | bigint | ano | — | — | — | — |
| pozice | varchar | ano | — | — | — | — |
| podruzny | varchar | ano | — | — | — | — |
| mistnost | varchar | ano | — | — | — | — |
| umisteni | varchar | ano | — | — | — | — |
| napaji | varchar | ano | — | — | — | — |
| koncovy_odberatel | varchar | ano | — | — | — | — |
| platnost_cejchu | datetime | ano | — | — | — | — |
| jistic | varchar | ano | — | — | — | — |
| typ_merice | varchar | ano | — | — | — | — |
| rozvadec | varchar | ano | — | — | — | — |
| typ_tarifu | varchar | ano | — | — | — | — |
| platnost_od | datetime | ano | — | — | — | — |
| platnost_do | datetime | ano | — | — | — | — |
| plomb | varchar | ano | — | — | — | — |
| mis_id | bigint | ano | — | — | — | — |
| met_id | bigint | ano | — | — | — | — |
| foto | varchar | ano | — | — | — | — |
| node_id | bigint | ano | — | — | — | — |
| fid | bigint | ne | (1,1) | — | — | — |

| Klíč | Druh | Sloupce |
| --- | --- | --- |
| PK_Zarizeni_elektromery_fid | PRIMARY_KEY_CONSTRAINT | fid |
| UQ__Zarizeni__01023D6C3FD6DE12 | UNIQUE_CONSTRAINT | identifikace |

| FK | Sloupce | Cíl | ON DELETE | ON UPDATE | Disabled | Untrusted |
| --- | --- | --- | --- | --- | --- | --- |
| — | — | — | — | — | — | — |

| CHECK | Definice SHA-256 | Disabled | Untrusted |
| --- | --- | --- | --- |
| — | — | — | — |

| Index | Druh | Jedinečný | PK | UQ | Klíčové sloupce | INCLUDE | Filtr SHA-256 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| PK_Zarizeni_elektromery_fid | CLUSTERED | True | True | False | fid | — | — |
| UQ__Zarizeni__01023D6C3FD6DE12 | NONCLUSTERED | True | False | True | identifikace | — | — |
| UX_Zarizeni_elektromery_fid | NONCLUSTERED | True | False | False | fid | — | — |

| Závislost | Rozlišení |
| --- | --- |
| — | — |

### `dbo.Zarizeni_kalorimetry`

Temporal: `NON_TEMPORAL_TABLE`; memory optimized: `False`; FileTable: `False`.

| Sloupec | Typ | NULL | IDENTITY | DEFAULT jméno | Výchozí SHA-256 | Výpočet SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| identifikace | varchar | ne | — | — | — | — |
| seriove_cislo | bigint | ano | — | — | — | — |
| MBUS | bigint | ano | — | — | — | — |
| objekt | varchar | ano | — | — | — | — |
| mistnost | varchar | ano | — | — | — | — |
| umisteni | varchar | ano | — | — | — | — |
| napaji | varchar | ano | — | — | — | — |
| zdroj | varchar | ano | — | — | — | — |
| zdroj_mereni | varchar | ano | — | — | — | — |
| koncovy_odberatel | varchar | ano | — | — | — | — |
| platnost_cejchu | datetime | ano | — | — | — | — |
| patro | varchar | ano | — | — | — | — |
| poznamka_kalorimetry | varchar | ano | — | — | — | — |
| foto | varchar | ano | — | — | — | — |
| node_id | bigint | ano | — | — | — | — |
| fid | bigint | ne | (1,1) | — | — | — |

| Klíč | Druh | Sloupce |
| --- | --- | --- |
| PK_Zarizeni_kalorimetry_fid | PRIMARY_KEY_CONSTRAINT | fid |
| UQ__Zarizeni__01023D6C58A2E13D | UNIQUE_CONSTRAINT | identifikace |

| FK | Sloupce | Cíl | ON DELETE | ON UPDATE | Disabled | Untrusted |
| --- | --- | --- | --- | --- | --- | --- |
| — | — | — | — | — | — | — |

| CHECK | Definice SHA-256 | Disabled | Untrusted |
| --- | --- | --- | --- |
| — | — | — | — |

| Index | Druh | Jedinečný | PK | UQ | Klíčové sloupce | INCLUDE | Filtr SHA-256 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| PK_Zarizeni_kalorimetry_fid | CLUSTERED | True | True | False | fid | — | — |
| UQ__Zarizeni__01023D6C58A2E13D | NONCLUSTERED | True | False | True | identifikace | — | — |
| UX_Zarizeni_kalorimetry_fid | NONCLUSTERED | True | False | False | fid | — | — |

| Závislost | Rozlišení |
| --- | --- |
| — | — |

### `dbo.Zarizeni_manometry`

Temporal: `NON_TEMPORAL_TABLE`; memory optimized: `False`; FileTable: `False`.

| Sloupec | Typ | NULL | IDENTITY | DEFAULT jméno | Výchozí SHA-256 | Výpočet SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| fid | int | ne | (1,1) | — | — | — |
| seriove_cislo | varchar | ne | — | — | — | — |
| identifikace | varchar | ano | — | — | — | — |
| objekt | varchar | ano | — | — | — | — |
| mistnost | varchar | ano | — | — | — | — |
| foto | varchar | ano | — | — | — | — |
| patro | varchar | ano | — | — | — | — |
| vetev | varchar | ano | — | — | — | — |
| node_id | bigint | ano | — | — | — | — |

| Klíč | Druh | Sloupce |
| --- | --- | --- |
| UQ__Zarizeni__01023D6C294AADF1 | UNIQUE_CONSTRAINT | identifikace |
| Zarizeni_manometry_PK | PRIMARY_KEY_CONSTRAINT | fid |

| FK | Sloupce | Cíl | ON DELETE | ON UPDATE | Disabled | Untrusted |
| --- | --- | --- | --- | --- | --- | --- |
| — | — | — | — | — | — | — |

| CHECK | Definice SHA-256 | Disabled | Untrusted |
| --- | --- | --- | --- |
| — | — | — | — |

| Index | Druh | Jedinečný | PK | UQ | Klíčové sloupce | INCLUDE | Filtr SHA-256 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Zarizeni_manometry_PK | CLUSTERED | True | True | False | fid | — | — |
| UQ__Zarizeni__01023D6C294AADF1 | NONCLUSTERED | True | False | True | identifikace | — | — |

| Závislost | Rozlišení |
| --- | --- |
| — | — |

### `dbo.Zarizeni_plynomery`

Temporal: `NON_TEMPORAL_TABLE`; memory optimized: `False`; FileTable: `False`.

| Sloupec | Typ | NULL | IDENTITY | DEFAULT jméno | Výchozí SHA-256 | Výpočet SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| identifikace | varchar | ne | — | — | — | — |
| seriove_cislo | varchar | ano | — | — | — | — |
| MBUS | varchar | ano | — | — | — | — |
| pozice | varchar | ano | — | — | — | — |
| podruzny | varchar | ano | — | — | — | — |
| mistnost | varchar | ano | — | — | — | — |
| objekt | varchar | ano | — | — | — | — |
| umisteni | varchar | ano | — | — | — | — |
| napaji | varchar | ano | — | — | — | — |
| koncovy_odberatel | varchar | ano | — | — | — | — |
| platnost_cejchu | datetime | ano | — | — | — | — |
| poznamka_plynomery | varchar | ano | — | — | — | — |
| patro | varchar | ano | — | — | — | — |
| foto | varchar | ano | — | — | — | — |
| node_id | bigint | ano | — | — | — | — |
| fid | bigint | ne | (1,1) | — | — | — |

| Klíč | Druh | Sloupce |
| --- | --- | --- |
| PK_Zarizeni_plynomery_fid | PRIMARY_KEY_CONSTRAINT | fid |
| UQ__Zarizeni__01023D6C16B43E6C | UNIQUE_CONSTRAINT | identifikace |

| FK | Sloupce | Cíl | ON DELETE | ON UPDATE | Disabled | Untrusted |
| --- | --- | --- | --- | --- | --- | --- |
| — | — | — | — | — | — | — |

| CHECK | Definice SHA-256 | Disabled | Untrusted |
| --- | --- | --- | --- |
| — | — | — | — |

| Index | Druh | Jedinečný | PK | UQ | Klíčové sloupce | INCLUDE | Filtr SHA-256 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| PK_Zarizeni_plynomery_fid | CLUSTERED | True | True | False | fid | — | — |
| UQ__Zarizeni__01023D6C16B43E6C | NONCLUSTERED | True | False | True | identifikace | — | — |
| UX_Zarizeni_plyomery_fid | NONCLUSTERED | True | False | False | fid | — | — |

| Závislost | Rozlišení |
| --- | --- |
| — | — |

### `dbo.Zarizeni_vodomery`

Temporal: `NON_TEMPORAL_TABLE`; memory optimized: `False`; FileTable: `False`.

| Sloupec | Typ | NULL | IDENTITY | DEFAULT jméno | Výchozí SHA-256 | Výpočet SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| identifikace | varchar | ne | — | — | — | — |
| seriove_cislo | varchar | ano | — | — | — | — |
| MBUS | varchar | ne | — | — | — | — |
| pozice | varchar | ano | — | — | — | — |
| podruzny | varchar | ano | — | — | — | — |
| mistnost | varchar | ano | — | — | — | — |
| objekt | varchar | ano | — | — | — | — |
| umisteni | varchar | ano | — | — | — | — |
| napaji | varchar | ano | — | — | — | — |
| koncovy_odberatel | varchar | ano | — | — | — | — |
| platnost_cejchu | datetime | ano | — | — | — | — |
| redukcni_ventil | varchar | ano | — | — | — | — |
| filtr | varchar | ano | — | — | — | — |
| poznamka_vodomery | varchar | ano | — | — | — | — |
| patro | varchar | ano | — | — | — | — |
| foto | varchar | ano | — | — | — | — |
| vetev | varchar | ano | — | — | — | — |
| node_id | bigint | ano | — | — | — | — |
| fid | bigint | ne | (1,1) | — | — | — |

| Klíč | Druh | Sloupce |
| --- | --- | --- |
| PK_Zarizeni_vodomery_fid | PRIMARY_KEY_CONSTRAINT | fid |
| UQ__Zarizeni__01023D6CA78203D1 | UNIQUE_CONSTRAINT | identifikace |
| Zarizeni_vodomery_UNIQUE | UNIQUE_CONSTRAINT | seriove_cislo |
| Zarizeni_vodomery_UNIQUE_1 | UNIQUE_CONSTRAINT | node_id |
| Zarizeni_vodomery_UNIQUE_2 | UNIQUE_CONSTRAINT | fid |

| FK | Sloupce | Cíl | ON DELETE | ON UPDATE | Disabled | Untrusted |
| --- | --- | --- | --- | --- | --- | --- |
| — | — | — | — | — | — | — |

| CHECK | Definice SHA-256 | Disabled | Untrusted |
| --- | --- | --- | --- |
| — | — | — | — |

| Index | Druh | Jedinečný | PK | UQ | Klíčové sloupce | INCLUDE | Filtr SHA-256 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| PK_Zarizeni_vodomery_fid | CLUSTERED | True | True | False | fid | — | — |
| UQ__Zarizeni__01023D6CA78203D1 | NONCLUSTERED | True | False | True | identifikace | — | — |
| Zarizeni_vodomery_UNIQUE | NONCLUSTERED | True | False | True | seriove_cislo | — | — |
| UX_Zarizeni_vodomery_fid | NONCLUSTERED | True | False | False | fid | — | — |
| Zarizeni_vodomery_UNIQUE_1 | NONCLUSTERED | True | False | True | node_id | — | — |
| Zarizeni_vodomery_UNIQUE_2 | NONCLUSTERED | True | False | True | fid | — | — |

| Závislost | Rozlišení |
| --- | --- |
| — | — |

## Views MSSQL

### `dbo.max_mereni_manometry`

| Sloupec | Typ | NULL | IDENTITY | DEFAULT jméno | Výchozí SHA-256 | Výpočet SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| recid | int | ne | — | — | — | — |
| identifikace | varchar | ano | — | — | — | — |
| seriove_cislo | varchar | ne | — | — | — | — |
| hodnota | float | ano | — | — | — | — |
| platne | bit | ano | — | — | — | — |
| date | datetime | ano | — | — | — | — |

Definice view SHA-256: `442d57588aed5056`.

| Závislost | Rozlišení |
| --- | --- |
| dbo.Mereni_manometry | místní |

### `dbo.min_mereni_manometry`

| Sloupec | Typ | NULL | IDENTITY | DEFAULT jméno | Výchozí SHA-256 | Výpočet SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| recid | int | ne | — | — | — | — |
| identifikace | varchar | ano | — | — | — | — |
| seriove_cislo | varchar | ne | — | — | — | — |
| hodnota | float | ano | — | — | — | — |
| platne | bit | ano | — | — | — | — |
| date | datetime | ano | — | — | — | — |

Definice view SHA-256: `01e58b3b3d22a6e0`.

| Závislost | Rozlišení |
| --- | --- |
| dbo.Mereni_manometry | místní |
| dbo.Zarizeni_manometry | místní |

### `dbo.posledni_elektromery`

| Sloupec | Typ | NULL | IDENTITY | DEFAULT jméno | Výchozí SHA-256 | Výpočet SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| recid | int | ne | — | — | — | — |
| identifikace | varchar | ano | — | — | — | — |
| seriove_cislo | bigint | ano | — | — | — | — |
| vt | float | ano | — | — | — | — |
| nt | float | ano | — | — | — | — |
| total | float | ano | — | — | — | — |
| date | datetime | ano | — | — | — | — |
| softlink_id | bigint | ne | — | — | — | — |
| vt_var_id | bigint | ano | — | — | — | — |
| nt_var_id | bigint | ano | — | — | — | — |
| total_var_id | bigint | ano | — | — | — | — |

Definice view SHA-256: `07afd36fe5a70ccc`.

| Závislost | Rozlišení |
| --- | --- |
| dbo.Mereni_elektromery | místní |
| dbo.Zarizeni_elektromery | místní |

### `dbo.posledni_mereni_elektromery`

| Sloupec | Typ | NULL | IDENTITY | DEFAULT jméno | Výchozí SHA-256 | Výpočet SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| recid | int | ne | — | — | — | — |
| identifikace | varchar | ano | — | — | — | — |
| seriove_cislo | bigint | ano | — | — | — | — |
| vt | float | ano | — | — | — | — |
| nt | float | ano | — | — | — | — |
| total | float | ano | — | — | — | — |
| date | datetime | ano | — | — | — | — |
| softlink_id | bigint | ne | — | — | — | — |
| vt_var_id | bigint | ano | — | — | — | — |
| nt_var_id | bigint | ano | — | — | — | — |
| total_var_id | bigint | ano | — | — | — | — |

Definice view SHA-256: `06aac3fe1f06646a`.

| Závislost | Rozlišení |
| --- | --- |
| dbo.Mereni_elektromery | místní |

### `dbo.posledni_mereni_kalorimetry`

| Sloupec | Typ | NULL | IDENTITY | DEFAULT jméno | Výchozí SHA-256 | Výpočet SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| recid | int | ne | — | — | — | — |
| identifikace | varchar | ano | — | — | — | — |
| seriove_cislo | int | ano | — | — | — | — |
| spotreba_energie | float | ano | — | — | — | — |
| objem | float | ano | — | — | — | — |
| platne | bit | ano | — | — | — | — |
| datum | datetime | ano | — | — | — | — |

Definice view SHA-256: `bd1847659cb53e82`.

| Závislost | Rozlišení |
| --- | --- |
| dbo.Mereni_Kalorimetr | místní |

### `dbo.posledni_mereni_manometry`

| Sloupec | Typ | NULL | IDENTITY | DEFAULT jméno | Výchozí SHA-256 | Výpočet SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| recid | int | ne | — | — | — | — |
| identifikace | varchar | ano | — | — | — | — |
| seriove_cislo | varchar | ne | — | — | — | — |
| hodnota | float | ano | — | — | — | — |
| platne | bit | ano | — | — | — | — |
| date | datetime | ano | — | — | — | — |

Definice view SHA-256: `0aabdf957540679f`.

| Závislost | Rozlišení |
| --- | --- |
| dbo.Mereni_manometry | místní |
| dbo.Zarizeni_manometry | místní |

### `dbo.posledni_mereni_plynomery`

| Sloupec | Typ | NULL | IDENTITY | DEFAULT jméno | Výchozí SHA-256 | Výpočet SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| recid | int | ne | — | — | — | — |
| identifikace | varchar | ano | — | — | — | — |
| seriove_cislo | int | ano | — | — | — | — |
| objem | float | ano | — | — | — | — |
| platne | bit | ano | — | — | — | — |
| date | datetime | ano | — | — | — | — |

Definice view SHA-256: `d6ef6d160da00e75`.

| Závislost | Rozlišení |
| --- | --- |
| dbo.Mereni_plynomery | místní |
| dbo.Zarizeni_plynomery | místní |

### `dbo.posledni_mereni_vodomery`

| Sloupec | Typ | NULL | IDENTITY | DEFAULT jméno | Výchozí SHA-256 | Výpočet SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| recid | int | ne | — | — | — | — |
| identifikace | varchar | ano | — | — | — | — |
| seriove_cislo | int | ano | — | — | — | — |
| objem | float | ano | — | — | — | — |
| platne | bit | ano | — | — | — | — |
| date | datetime | ano | — | — | — | — |

Definice view SHA-256: `9b7ba0d7ed31328f`.

| Závislost | Rozlišení |
| --- | --- |
| dbo.Mereni_vodomery | místní |
| dbo.Zarizeni_vodomery | místní |

### `dbo.posledni_stavy_v_mesici_elektromery`

| Sloupec | Typ | NULL | IDENTITY | DEFAULT jméno | Výchozí SHA-256 | Výpočet SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| identifikace | varchar | ano | — | — | — | — |
| date | datetime | ano | — | — | — | — |
| total | float | ano | — | — | — | — |
| recid | int | ne | — | — | — | — |
| vt | float | ano | — | — | — | — |
| nt | float | ano | — | — | — | — |
| datum_stavu | date | ano | — | — | — | — |
| konec_mesice | date | ano | — | — | — | — |
| seriove_cislo_elektromeru | bigint | ano | — | — | — | — |

Definice view SHA-256: `01265f4ee856ac84`.

| Závislost | Rozlišení |
| --- | --- |
| externí cíl SHA-256: 73788cce9a03159b | externí |
| externí cíl SHA-256: a9c4aa8d9a699a01 | externí |

### `dbo.posledni_stavy_v_mesici_kalorimetry`

| Sloupec | Typ | NULL | IDENTITY | DEFAULT jméno | Výchozí SHA-256 | Výpočet SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| identifikace | varchar | ano | — | — | — | — |
| datum | datetime | ano | — | — | — | — |
| platne | bit | ano | — | — | — | — |
| recid | int | ne | — | — | — | — |
| objem | float | ano | — | — | — | — |
| datum_stavu | date | ano | — | — | — | — |
| konec_mesice | date | ano | — | — | — | — |
| seriove_cislo_kalorimetru | bigint | ano | — | — | — | — |

Definice view SHA-256: `c3710bdec4cae935`.

| Závislost | Rozlišení |
| --- | --- |
| externí cíl SHA-256: a7c18bb4769a69fa | externí |
| externí cíl SHA-256: dbe79bb7c065ce50 | externí |

### `dbo.posledni_stavy_v_mesici_plynomery`

| Sloupec | Typ | NULL | IDENTITY | DEFAULT jméno | Výchozí SHA-256 | Výpočet SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| identifikace | varchar | ano | — | — | — | — |
| date | datetime | ano | — | — | — | — |
| platne | bit | ano | — | — | — | — |
| recid | int | ne | — | — | — | — |
| objem | float | ano | — | — | — | — |
| datum_stavu | date | ano | — | — | — | — |
| konec_mesice | date | ano | — | — | — | — |
| seriove_cislo_plynomeru | varchar | ano | — | — | — | — |

Definice view SHA-256: `03d399135dbc6170`.

| Závislost | Rozlišení |
| --- | --- |
| externí cíl SHA-256: 313fa041eaaf8bbd | externí |
| externí cíl SHA-256: 117d00e27c8fea37 | externí |

### `dbo.posledni_stavy_v_mesici_vodomery`

| Sloupec | Typ | NULL | IDENTITY | DEFAULT jméno | Výchozí SHA-256 | Výpočet SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| identifikace | varchar | ano | — | — | — | — |
| date | datetime | ano | — | — | — | — |
| platne | bit | ano | — | — | — | — |
| recid | int | ne | — | — | — | — |
| objem | float | ano | — | — | — | — |
| datum_stavu | date | ano | — | — | — | — |
| konec_mesice | date | ano | — | — | — | — |
| seriove_cislo_vodomeru | varchar | ano | — | — | — | — |

Definice view SHA-256: `6b0271425496efa8`.

| Závislost | Rozlišení |
| --- | --- |
| externí cíl SHA-256: 125501bd63ee0622 | externí |
| externí cíl SHA-256: 225dfbd6b953579e | externí |

### `dbo.Posledni3Mesice`

| Sloupec | Typ | NULL | IDENTITY | DEFAULT jméno | Výchozí SHA-256 | Výpočet SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| ID | varchar | ano | — | — | — | — |
| datum | datetime | ano | — | — | — | — |
| platne | bit | ano | — | — | — | — |
| recid | int | ne | — | — | — | — |
| seriove_cislo | int | ano | — | — | — | — |
| spotreba_T1 | float | ano | — | — | — | — |
| spotreba_T2 | float | ano | — | — | — | — |
| Nazev | nvarchar | ano | — | — | — | — |
| Umisteni | nvarchar | ano | — | — | — | — |
| EAN | varchar | ano | — | — | — | — |

Definice view SHA-256: `0f4cab715bc06446`.

| Závislost | Rozlišení |
| --- | --- |
| externí cíl SHA-256: d795109a705f7a60 | externí |
| externí cíl SHA-256: 6b3ed845499e0fa7 | externí |

### `dbo.PosledniMereni`

| Sloupec | Typ | NULL | IDENTITY | DEFAULT jméno | Výchozí SHA-256 | Výpočet SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| recid | int | ne | — | — | — | — |
| identifikace | varchar | ano | — | — | — | — |
| seriove_cislo | int | ano | — | — | — | — |
| spotreba_T1 | float | ano | — | — | — | — |
| spotreba_T2 | float | ano | — | — | — | — |
| platne | bit | ano | — | — | — | — |
| datum | datetime | ano | — | — | — | — |
| Nazev | nvarchar | ano | — | — | — | — |

Definice view SHA-256: `19bfbe41019fc3cf`.

| Závislost | Rozlišení |
| --- | --- |
| ?.Mereni_Elektro | místní |
| ?.Mista_Elektro | nerozlišená |

### `dbo.PosledniStavyVMesicich`

| Sloupec | Typ | NULL | IDENTITY | DEFAULT jméno | Výchozí SHA-256 | Výpočet SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| ID | varchar | ano | — | — | — | — |
| datum | datetime | ano | — | — | — | — |
| platne | bit | ano | — | — | — | — |
| recid | int | ne | — | — | — | — |
| seriove_cislo | int | ano | — | — | — | — |
| spotreba_T1 | float | ano | — | — | — | — |
| spotreba_T2 | float | ano | — | — | — | — |
| JePosledniDenVMesici | int | ne | — | — | — | — |
| Nazev | nvarchar | ano | — | — | — | — |
| Rok | int | ano | — | — | — | — |
| Mesic | int | ano | — | — | — | — |

Definice view SHA-256: `782dc1b81cbad67f`.

| Závislost | Rozlišení |
| --- | --- |
| externí cíl SHA-256: 7a1914c80a9d88bc | externí |
| externí cíl SHA-256: d795109a705f7a60 | externí |
| externí cíl SHA-256: 6b3ed845499e0fa7 | externí |

## Funkce, procedury a ostatní objekty MSSQL

### `dbo.JePosledniDenVMesici`

Druh: `SQL_SCALAR_FUNCTION`; definice SHA-256: `093460e12d6a5d8a`.

| Parametr | Typ | Výstup |
| --- | --- | --- |
| [návrat] | bit | True |
| @datum | datetime | False |

| Závislost | Rozlišení |
| --- | --- |
| — | — |

### `dbo.MereniReport`

Druh: `SQL_STORED_PROCEDURE`; definice SHA-256: `6a8c8541a8eda672`.

| Parametr | Typ | Výstup |
| --- | --- | --- |
| @Year | int | False |
| @Month | int | False |
| @identifikace | varchar | False |

| Závislost | Rozlišení |
| --- | --- |
| ?.Mereni_Elektro | místní |

### `dbo.MereniReport2Mes`

Druh: `SQL_STORED_PROCEDURE`; definice SHA-256: `06cd52a6eb4c1f43`.

| Parametr | Typ | Výstup |
| --- | --- | --- |
| — | — | — |

| Závislost | Rozlišení |
| --- | --- |
| ?.Mereni_Elektro | místní |

## Vědomé výjimky ORM identit

`dbo.Mereni_vodomery.recid` a `dbo.Mereni_Kalorimetr.recid` jsou `int NOT NULL IDENTITY(1,1)`. ORM je používá jako identitu mapperu, ale databáze na nich nemá PK ani UNIQUE. Čtecí kontrola z 2026-10-20 zjistila u obou tabulek jedinečné současné hodnoty (`scripts/database/check_mssql_measurement_identity.py`). Jde o přijatou katalogovou odchylku podle DEC-220, nikoli o databázově vynucenou integritu. Audit je musí nadále viditelně uvádět; fyzický klíč vyžaduje samostatnou migraci zdrojové MSSQL databáze.

## Omezení mapy MSSQL

Katalogová vazba zachytí statické závislosti; dynamické SQL a externí databáze z ní nelze bezpečně úplně vyvodit. Datové typy uvádějí katalogový název; délka a přesnost jsou uvedeny níže u všech sloupců, kde jsou relevantní.

| Objekt | Sloupec | Max délka (bajty) | Přesnost | Měřítko |
| --- | --- | --- | --- | --- |
| dbo.x_Mista_Elektro_puvodni | identifikace | 250 | 0 | 0 |
| dbo.x_Mista_Elektro_puvodni | Nazev | 1000 | 0 | 0 |
| dbo.x_Mista_Elektro_puvodni | Umisteni | 1000 | 0 | 0 |
| dbo.x_Mista_Elektro_puvodni | Cislo | 100 | 0 | 0 |
| dbo.x_Mista_Elektro_puvodni | EAN | 18 | 0 | 0 |
| dbo.x_Mista_Elektro_puvodni | Oznaceni | 1000 | 0 | 0 |
| dbo.x_Mista_Elektro_puvodni | Rozvadec | 200 | 0 | 0 |
| dbo.x_Mista_Elektro_puvodni | Datum | 3 | 10 | 0 |
| dbo.x_Mista_Elektro_puvodni | Odberatel | 200 | 0 | 0 |
| dbo.x_Mista_Elektro_puvodni | Spotreba | 200 | 0 | 0 |
| dbo.x_Mista_Elektro_puvodni | Poznamka | 1000 | 0 | 0 |
| dbo.Zarizeni_kalorimetry | identifikace | 250 | 0 | 0 |
| dbo.Zarizeni_kalorimetry | seriove_cislo | 8 | 19 | 0 |
| dbo.Zarizeni_kalorimetry | MBUS | 8 | 19 | 0 |
| dbo.Zarizeni_kalorimetry | objekt | 250 | 0 | 0 |
| dbo.Zarizeni_kalorimetry | mistnost | 250 | 0 | 0 |
| dbo.Zarizeni_kalorimetry | umisteni | 250 | 0 | 0 |
| dbo.Zarizeni_kalorimetry | napaji | 250 | 0 | 0 |
| dbo.Zarizeni_kalorimetry | zdroj | 250 | 0 | 0 |
| dbo.Zarizeni_kalorimetry | zdroj_mereni | 250 | 0 | 0 |
| dbo.Zarizeni_kalorimetry | koncovy_odberatel | 250 | 0 | 0 |
| dbo.Zarizeni_kalorimetry | platnost_cejchu | 8 | 23 | 3 |
| dbo.Zarizeni_kalorimetry | patro | 10 | 0 | 0 |
| dbo.Zarizeni_kalorimetry | poznamka_kalorimetry | 250 | 0 | 0 |
| dbo.Zarizeni_kalorimetry | foto | 550 | 0 | 0 |
| dbo.Zarizeni_kalorimetry | node_id | 8 | 19 | 0 |
| dbo.Zarizeni_kalorimetry | fid | 8 | 19 | 0 |
| dbo.x_Mereni_Elektro_archiv_puvodni | recid | 4 | 10 | 0 |
| dbo.x_Mereni_Elektro_archiv_puvodni | identifikace | 250 | 0 | 0 |
| dbo.x_Mereni_Elektro_archiv_puvodni | seriove_cislo | 4 | 10 | 0 |
| dbo.x_Mereni_Elektro_archiv_puvodni | spotreba_T1 | 8 | 53 | 0 |
| dbo.x_Mereni_Elektro_archiv_puvodni | spotreba_T2 | 8 | 53 | 0 |
| dbo.x_Mereni_Elektro_archiv_puvodni | platne | 1 | 1 | 0 |
| dbo.x_Mereni_Elektro_archiv_puvodni | datum | 8 | 23 | 3 |
| dbo.Zarizeni_manometry | fid | 4 | 10 | 0 |
| dbo.Zarizeni_manometry | seriove_cislo | -1 | 0 | 0 |
| dbo.Zarizeni_manometry | identifikace | 250 | 0 | 0 |
| dbo.Zarizeni_manometry | objekt | 10 | 0 | 0 |
| dbo.Zarizeni_manometry | mistnost | 10 | 0 | 0 |
| dbo.Zarizeni_manometry | foto | 550 | 0 | 0 |
| dbo.Zarizeni_manometry | patro | 10 | 0 | 0 |
| dbo.Zarizeni_manometry | vetev | 30 | 0 | 0 |
| dbo.Zarizeni_manometry | node_id | 8 | 19 | 0 |
| dbo.Mereni_manometry | recid | 4 | 10 | 0 |
| dbo.Mereni_manometry | identifikace | 250 | 0 | 0 |
| dbo.Mereni_manometry | seriove_cislo | 250 | 0 | 0 |
| dbo.Mereni_manometry | hodnota | 8 | 53 | 0 |
| dbo.Mereni_manometry | platne | 1 | 1 | 0 |
| dbo.Mereni_manometry | date | 8 | 23 | 3 |
| dbo.Mereni_plynomery | recid | 4 | 10 | 0 |
| dbo.Mereni_plynomery | identifikace | 250 | 0 | 0 |
| dbo.Mereni_plynomery | seriove_cislo | 4 | 10 | 0 |
| dbo.Mereni_plynomery | objem | 8 | 53 | 0 |
| dbo.Mereni_plynomery | platne | 1 | 1 | 0 |
| dbo.Mereni_plynomery | date | 8 | 23 | 3 |
| dbo.x_Mista_Voda | identifikace | 250 | 0 | 0 |
| dbo.x_Mista_Voda | VyrobniCislo | 250 | 0 | 0 |
| dbo.x_Mista_Voda | VyrobniCisloModulu | 250 | 0 | 0 |
| dbo.x_Mista_Voda | Oznaceni | 250 | 0 | 0 |
| dbo.x_Mista_Voda | podruzny | 250 | 0 | 0 |
| dbo.x_Mista_Voda | mistnost | 250 | 0 | 0 |
| dbo.x_Mista_Voda | objekt | 50 | 0 | 0 |
| dbo.x_Mista_Voda | Umisteni | 250 | 0 | 0 |
| dbo.x_Mista_Voda | Spotreba | 250 | 0 | 0 |
| dbo.x_Mista_Voda | Odberatel | 250 | 0 | 0 |
| dbo.x_Mista_Voda | platnost_cejchu | 8 | 23 | 3 |
| dbo.x_Mista_Voda | redukcni_ventil | 250 | 0 | 0 |
| dbo.x_Mista_Voda | filtr | 250 | 0 | 0 |
| dbo.x_Mista_Voda | Poznamka | 250 | 0 | 0 |
| dbo.x_Mista_Voda | Datum | 3 | 10 | 0 |
| dbo.x_Mista_Voda | Redukce | 100 | 0 | 0 |
| dbo.Zarizeni_vodomery | identifikace | 250 | 0 | 0 |
| dbo.Zarizeni_vodomery | seriove_cislo | 250 | 0 | 0 |
| dbo.Zarizeni_vodomery | MBUS | 250 | 0 | 0 |
| dbo.Zarizeni_vodomery | pozice | 250 | 0 | 0 |
| dbo.Zarizeni_vodomery | podruzny | 250 | 0 | 0 |
| dbo.Zarizeni_vodomery | mistnost | 250 | 0 | 0 |
| dbo.Zarizeni_vodomery | objekt | 50 | 0 | 0 |
| dbo.Zarizeni_vodomery | umisteni | 250 | 0 | 0 |
| dbo.Zarizeni_vodomery | napaji | 250 | 0 | 0 |
| dbo.Zarizeni_vodomery | koncovy_odberatel | 250 | 0 | 0 |
| dbo.Zarizeni_vodomery | platnost_cejchu | 8 | 23 | 3 |
| dbo.Zarizeni_vodomery | redukcni_ventil | 250 | 0 | 0 |
| dbo.Zarizeni_vodomery | filtr | 250 | 0 | 0 |
| dbo.Zarizeni_vodomery | poznamka_vodomery | 250 | 0 | 0 |
| dbo.Zarizeni_vodomery | patro | 10 | 0 | 0 |
| dbo.Zarizeni_vodomery | foto | 550 | 0 | 0 |
| dbo.Zarizeni_vodomery | vetev | 100 | 0 | 0 |
| dbo.Zarizeni_vodomery | node_id | 8 | 19 | 0 |
| dbo.Zarizeni_vodomery | fid | 8 | 19 | 0 |
| dbo.Posledni3Mesice | ID | 250 | 0 | 0 |
| dbo.Posledni3Mesice | datum | 8 | 23 | 3 |
| dbo.Posledni3Mesice | platne | 1 | 1 | 0 |
| dbo.Posledni3Mesice | recid | 4 | 10 | 0 |
| dbo.Posledni3Mesice | seriove_cislo | 4 | 10 | 0 |
| dbo.Posledni3Mesice | spotreba_T1 | 8 | 53 | 0 |
| dbo.Posledni3Mesice | spotreba_T2 | 8 | 53 | 0 |
| dbo.Posledni3Mesice | Nazev | 1000 | 0 | 0 |
| dbo.Posledni3Mesice | Umisteni | 1000 | 0 | 0 |
| dbo.Posledni3Mesice | EAN | 18 | 0 | 0 |
| dbo.Zarizeni_plynomery | identifikace | 250 | 0 | 0 |
| dbo.Zarizeni_plynomery | seriove_cislo | 250 | 0 | 0 |
| dbo.Zarizeni_plynomery | MBUS | 250 | 0 | 0 |
| dbo.Zarizeni_plynomery | pozice | 250 | 0 | 0 |
| dbo.Zarizeni_plynomery | podruzny | 250 | 0 | 0 |
| dbo.Zarizeni_plynomery | mistnost | 250 | 0 | 0 |
| dbo.Zarizeni_plynomery | objekt | 50 | 0 | 0 |
| dbo.Zarizeni_plynomery | umisteni | 250 | 0 | 0 |
| dbo.Zarizeni_plynomery | napaji | 250 | 0 | 0 |
| dbo.Zarizeni_plynomery | koncovy_odberatel | 250 | 0 | 0 |
| dbo.Zarizeni_plynomery | platnost_cejchu | 8 | 23 | 3 |
| dbo.Zarizeni_plynomery | poznamka_plynomery | 250 | 0 | 0 |
| dbo.Zarizeni_plynomery | patro | 10 | 0 | 0 |
| dbo.Zarizeni_plynomery | foto | 550 | 0 | 0 |
| dbo.Zarizeni_plynomery | node_id | 8 | 19 | 0 |
| dbo.Zarizeni_plynomery | fid | 8 | 19 | 0 |
| dbo.Mereni_Elektro | recid | 4 | 10 | 0 |
| dbo.Mereni_Elektro | identifikace | 250 | 0 | 0 |
| dbo.Mereni_Elektro | seriove_cislo | 4 | 10 | 0 |
| dbo.Mereni_Elektro | spotreba_T1 | 8 | 53 | 0 |
| dbo.Mereni_Elektro | spotreba_T2 | 8 | 53 | 0 |
| dbo.Mereni_Elektro | platne | 1 | 1 | 0 |
| dbo.Mereni_Elektro | datum | 8 | 23 | 3 |
| dbo.Mereni_Kalorimetr | recid | 4 | 10 | 0 |
| dbo.Mereni_Kalorimetr | identifikace | 250 | 0 | 0 |
| dbo.Mereni_Kalorimetr | seriove_cislo | 4 | 10 | 0 |
| dbo.Mereni_Kalorimetr | spotreba_energie | 8 | 53 | 0 |
| dbo.Mereni_Kalorimetr | objem | 8 | 53 | 0 |
| dbo.Mereni_Kalorimetr | platne | 1 | 1 | 0 |
| dbo.Mereni_Kalorimetr | datum | 8 | 23 | 3 |
| dbo.x_Mista_Elektro | identifikace | 250 | 0 | 0 |
| dbo.x_Mista_Elektro | Cislo | 8 | 19 | 0 |
| dbo.x_Mista_Elektro | softlink_id | 8 | 19 | 0 |
| dbo.x_Mista_Elektro | EAN | 8 | 19 | 0 |
| dbo.x_Mista_Elektro | Nazev | 250 | 0 | 0 |
| dbo.x_Mista_Elektro | podruzny | 250 | 0 | 0 |
| dbo.x_Mista_Elektro | Spotreba | 250 | 0 | 0 |
| dbo.x_Mista_Elektro | mistnost | 250 | 0 | 0 |
| dbo.x_Mista_Elektro | objekt | 250 | 0 | 0 |
| dbo.x_Mista_Elektro | Umisteni | 250 | 0 | 0 |
| dbo.x_Mista_Elektro | Odberatel | 250 | 0 | 0 |
| dbo.x_Mista_Elektro | platnost_cejchu | 8 | 23 | 3 |
| dbo.x_Mista_Elektro | Poznamka | 250 | 0 | 0 |
| dbo.x_Mista_Elektro | typ | 250 | 0 | 0 |
| dbo.x_Mista_Elektro | Rozvadec | 250 | 0 | 0 |
| dbo.x_Mista_Elektro | Datum | 3 | 10 | 0 |
| dbo.x_Mista_Elektro | Oznaceni | 100 | 0 | 0 |
| dbo.x_Mista_Elektro | typ_tarifu | 10 | 0 | 0 |
| dbo.x_Mista_Elektro | platnost_od | 3 | 10 | 0 |
| dbo.x_Mista_Elektro | platnost_do | 3 | 10 | 0 |
| dbo.x_Mista_Elektro | plomb | 10 | 0 | 0 |
| dbo.x_Mista_Elektro | mis_id | 8 | 19 | 0 |
| dbo.x_Mista_Elektro | met_id | 8 | 19 | 0 |
| dbo.Zarizeni_elektromery | identifikace | 250 | 0 | 0 |
| dbo.Zarizeni_elektromery | seriove_cislo | 8 | 19 | 0 |
| dbo.Zarizeni_elektromery | softlink_id | 8 | 19 | 0 |
| dbo.Zarizeni_elektromery | EAN | 8 | 19 | 0 |
| dbo.Zarizeni_elektromery | pozice | 250 | 0 | 0 |
| dbo.Zarizeni_elektromery | podruzny | 250 | 0 | 0 |
| dbo.Zarizeni_elektromery | mistnost | 250 | 0 | 0 |
| dbo.Zarizeni_elektromery | umisteni | 250 | 0 | 0 |
| dbo.Zarizeni_elektromery | napaji | 250 | 0 | 0 |
| dbo.Zarizeni_elektromery | koncovy_odberatel | 250 | 0 | 0 |
| dbo.Zarizeni_elektromery | platnost_cejchu | 8 | 23 | 3 |
| dbo.Zarizeni_elektromery | jistic | 250 | 0 | 0 |
| dbo.Zarizeni_elektromery | typ_merice | 250 | 0 | 0 |
| dbo.Zarizeni_elektromery | rozvadec | 250 | 0 | 0 |
| dbo.Zarizeni_elektromery | typ_tarifu | 250 | 0 | 0 |
| dbo.Zarizeni_elektromery | platnost_od | 8 | 23 | 3 |
| dbo.Zarizeni_elektromery | platnost_do | 8 | 23 | 3 |
| dbo.Zarizeni_elektromery | plomb | 250 | 0 | 0 |
| dbo.Zarizeni_elektromery | mis_id | 8 | 19 | 0 |
| dbo.Zarizeni_elektromery | met_id | 8 | 19 | 0 |
| dbo.Zarizeni_elektromery | foto | 550 | 0 | 0 |
| dbo.Zarizeni_elektromery | node_id | 8 | 19 | 0 |
| dbo.Zarizeni_elektromery | fid | 8 | 19 | 0 |
| dbo.Mereni_elektromery | recid | 4 | 10 | 0 |
| dbo.Mereni_elektromery | identifikace | 250 | 0 | 0 |
| dbo.Mereni_elektromery | seriove_cislo | 8 | 19 | 0 |
| dbo.Mereni_elektromery | vt | 8 | 53 | 0 |
| dbo.Mereni_elektromery | nt | 8 | 53 | 0 |
| dbo.Mereni_elektromery | total | 8 | 53 | 0 |
| dbo.Mereni_elektromery | date | 8 | 23 | 3 |
| dbo.Mereni_elektromery | softlink_id | 8 | 19 | 0 |
| dbo.Mereni_elektromery | vt_var_id | 8 | 19 | 0 |
| dbo.Mereni_elektromery | nt_var_id | 8 | 19 | 0 |
| dbo.Mereni_elektromery | total_var_id | 8 | 19 | 0 |
| dbo.posledni_mereni_vodomery | recid | 4 | 10 | 0 |
| dbo.posledni_mereni_vodomery | identifikace | 250 | 0 | 0 |
| dbo.posledni_mereni_vodomery | seriove_cislo | 4 | 10 | 0 |
| dbo.posledni_mereni_vodomery | objem | 8 | 53 | 0 |
| dbo.posledni_mereni_vodomery | platne | 1 | 1 | 0 |
| dbo.posledni_mereni_vodomery | date | 8 | 23 | 3 |
| dbo.posledni_mereni_plynomery | recid | 4 | 10 | 0 |
| dbo.posledni_mereni_plynomery | identifikace | 250 | 0 | 0 |
| dbo.posledni_mereni_plynomery | seriove_cislo | 4 | 10 | 0 |
| dbo.posledni_mereni_plynomery | objem | 8 | 53 | 0 |
| dbo.posledni_mereni_plynomery | platne | 1 | 1 | 0 |
| dbo.posledni_mereni_plynomery | date | 8 | 23 | 3 |
| dbo.PosledniMereni | recid | 4 | 10 | 0 |
| dbo.PosledniMereni | identifikace | 250 | 0 | 0 |
| dbo.PosledniMereni | seriove_cislo | 4 | 10 | 0 |
| dbo.PosledniMereni | spotreba_T1 | 8 | 53 | 0 |
| dbo.PosledniMereni | spotreba_T2 | 8 | 53 | 0 |
| dbo.PosledniMereni | platne | 1 | 1 | 0 |
| dbo.PosledniMereni | datum | 8 | 23 | 3 |
| dbo.PosledniMereni | Nazev | 1000 | 0 | 0 |
| dbo.posledni_mereni_kalorimetry | recid | 4 | 10 | 0 |
| dbo.posledni_mereni_kalorimetry | identifikace | 250 | 0 | 0 |
| dbo.posledni_mereni_kalorimetry | seriove_cislo | 4 | 10 | 0 |
| dbo.posledni_mereni_kalorimetry | spotreba_energie | 8 | 53 | 0 |
| dbo.posledni_mereni_kalorimetry | objem | 8 | 53 | 0 |
| dbo.posledni_mereni_kalorimetry | platne | 1 | 1 | 0 |
| dbo.posledni_mereni_kalorimetry | datum | 8 | 23 | 3 |
| dbo.PosledniStavyVMesicich | ID | 250 | 0 | 0 |
| dbo.PosledniStavyVMesicich | datum | 8 | 23 | 3 |
| dbo.PosledniStavyVMesicich | platne | 1 | 1 | 0 |
| dbo.PosledniStavyVMesicich | recid | 4 | 10 | 0 |
| dbo.PosledniStavyVMesicich | seriove_cislo | 4 | 10 | 0 |
| dbo.PosledniStavyVMesicich | spotreba_T1 | 8 | 53 | 0 |
| dbo.PosledniStavyVMesicich | spotreba_T2 | 8 | 53 | 0 |
| dbo.PosledniStavyVMesicich | JePosledniDenVMesici | 4 | 10 | 0 |
| dbo.PosledniStavyVMesicich | Nazev | 1000 | 0 | 0 |
| dbo.PosledniStavyVMesicich | Rok | 4 | 10 | 0 |
| dbo.PosledniStavyVMesicich | Mesic | 4 | 10 | 0 |
| dbo.posledni_mereni_manometry | recid | 4 | 10 | 0 |
| dbo.posledni_mereni_manometry | identifikace | 250 | 0 | 0 |
| dbo.posledni_mereni_manometry | seriove_cislo | 250 | 0 | 0 |
| dbo.posledni_mereni_manometry | hodnota | 8 | 53 | 0 |
| dbo.posledni_mereni_manometry | platne | 1 | 1 | 0 |
| dbo.posledni_mereni_manometry | date | 8 | 23 | 3 |
| dbo.posledni_mereni_elektromery | recid | 4 | 10 | 0 |
| dbo.posledni_mereni_elektromery | identifikace | 250 | 0 | 0 |
| dbo.posledni_mereni_elektromery | seriove_cislo | 8 | 19 | 0 |
| dbo.posledni_mereni_elektromery | vt | 8 | 53 | 0 |
| dbo.posledni_mereni_elektromery | nt | 8 | 53 | 0 |
| dbo.posledni_mereni_elektromery | total | 8 | 53 | 0 |
| dbo.posledni_mereni_elektromery | date | 8 | 23 | 3 |
| dbo.posledni_mereni_elektromery | softlink_id | 8 | 19 | 0 |
| dbo.posledni_mereni_elektromery | vt_var_id | 8 | 19 | 0 |
| dbo.posledni_mereni_elektromery | nt_var_id | 8 | 19 | 0 |
| dbo.posledni_mereni_elektromery | total_var_id | 8 | 19 | 0 |
| dbo.max_mereni_manometry | recid | 4 | 10 | 0 |
| dbo.max_mereni_manometry | identifikace | 250 | 0 | 0 |
| dbo.max_mereni_manometry | seriove_cislo | 250 | 0 | 0 |
| dbo.max_mereni_manometry | hodnota | 8 | 53 | 0 |
| dbo.max_mereni_manometry | platne | 1 | 1 | 0 |
| dbo.max_mereni_manometry | date | 8 | 23 | 3 |
| dbo.min_mereni_manometry | recid | 4 | 10 | 0 |
| dbo.min_mereni_manometry | identifikace | 250 | 0 | 0 |
| dbo.min_mereni_manometry | seriove_cislo | 250 | 0 | 0 |
| dbo.min_mereni_manometry | hodnota | 8 | 53 | 0 |
| dbo.min_mereni_manometry | platne | 1 | 1 | 0 |
| dbo.min_mereni_manometry | date | 8 | 23 | 3 |
| dbo.x_Mista_Voda_puvodni | identifikace | 250 | 0 | 0 |
| dbo.x_Mista_Voda_puvodni | Oznaceni | 1000 | 0 | 0 |
| dbo.x_Mista_Voda_puvodni | VyrobniCislo | 1000 | 0 | 0 |
| dbo.x_Mista_Voda_puvodni | VyrobniCisloModulu | 1000 | 0 | 0 |
| dbo.x_Mista_Voda_puvodni | Umisteni | 1000 | 0 | 0 |
| dbo.x_Mista_Voda_puvodni | Datum | 3 | 10 | 0 |
| dbo.x_Mista_Voda_puvodni | Redukce | 200 | 0 | 0 |
| dbo.x_Mista_Voda_puvodni | Spotreba | 200 | 0 | 0 |
| dbo.x_Mista_Voda_puvodni | Odberatel | 200 | 0 | 0 |
| dbo.x_Mista_Voda_puvodni | Poznamka | 1000 | 0 | 0 |
| dbo.posledni_stavy_v_mesici_plynomery | identifikace | 250 | 0 | 0 |
| dbo.posledni_stavy_v_mesici_plynomery | date | 8 | 23 | 3 |
| dbo.posledni_stavy_v_mesici_plynomery | platne | 1 | 1 | 0 |
| dbo.posledni_stavy_v_mesici_plynomery | recid | 4 | 10 | 0 |
| dbo.posledni_stavy_v_mesici_plynomery | objem | 8 | 53 | 0 |
| dbo.posledni_stavy_v_mesici_plynomery | datum_stavu | 3 | 10 | 0 |
| dbo.posledni_stavy_v_mesici_plynomery | konec_mesice | 3 | 10 | 0 |
| dbo.posledni_stavy_v_mesici_plynomery | seriove_cislo_plynomeru | 250 | 0 | 0 |
| dbo.posledni_stavy_v_mesici_kalorimetry | identifikace | 250 | 0 | 0 |
| dbo.posledni_stavy_v_mesici_kalorimetry | datum | 8 | 23 | 3 |
| dbo.posledni_stavy_v_mesici_kalorimetry | platne | 1 | 1 | 0 |
| dbo.posledni_stavy_v_mesici_kalorimetry | recid | 4 | 10 | 0 |
| dbo.posledni_stavy_v_mesici_kalorimetry | objem | 8 | 53 | 0 |
| dbo.posledni_stavy_v_mesici_kalorimetry | datum_stavu | 3 | 10 | 0 |
| dbo.posledni_stavy_v_mesici_kalorimetry | konec_mesice | 3 | 10 | 0 |
| dbo.posledni_stavy_v_mesici_kalorimetry | seriove_cislo_kalorimetru | 8 | 19 | 0 |
| dbo.posledni_stavy_v_mesici_elektromery | identifikace | 250 | 0 | 0 |
| dbo.posledni_stavy_v_mesici_elektromery | date | 8 | 23 | 3 |
| dbo.posledni_stavy_v_mesici_elektromery | total | 8 | 53 | 0 |
| dbo.posledni_stavy_v_mesici_elektromery | recid | 4 | 10 | 0 |
| dbo.posledni_stavy_v_mesici_elektromery | vt | 8 | 53 | 0 |
| dbo.posledni_stavy_v_mesici_elektromery | nt | 8 | 53 | 0 |
| dbo.posledni_stavy_v_mesici_elektromery | datum_stavu | 3 | 10 | 0 |
| dbo.posledni_stavy_v_mesici_elektromery | konec_mesice | 3 | 10 | 0 |
| dbo.posledni_stavy_v_mesici_elektromery | seriove_cislo_elektromeru | 8 | 19 | 0 |
| dbo.posledni_stavy_v_mesici_vodomery | identifikace | 250 | 0 | 0 |
| dbo.posledni_stavy_v_mesici_vodomery | date | 8 | 23 | 3 |
| dbo.posledni_stavy_v_mesici_vodomery | platne | 1 | 1 | 0 |
| dbo.posledni_stavy_v_mesici_vodomery | recid | 4 | 10 | 0 |
| dbo.posledni_stavy_v_mesici_vodomery | objem | 8 | 53 | 0 |
| dbo.posledni_stavy_v_mesici_vodomery | datum_stavu | 3 | 10 | 0 |
| dbo.posledni_stavy_v_mesici_vodomery | konec_mesice | 3 | 10 | 0 |
| dbo.posledni_stavy_v_mesici_vodomery | seriove_cislo_vodomeru | 250 | 0 | 0 |
| dbo.posledni_elektromery | recid | 4 | 10 | 0 |
| dbo.posledni_elektromery | identifikace | 250 | 0 | 0 |
| dbo.posledni_elektromery | seriove_cislo | 8 | 19 | 0 |
| dbo.posledni_elektromery | vt | 8 | 53 | 0 |
| dbo.posledni_elektromery | nt | 8 | 53 | 0 |
| dbo.posledni_elektromery | total | 8 | 53 | 0 |
| dbo.posledni_elektromery | date | 8 | 23 | 3 |
| dbo.posledni_elektromery | softlink_id | 8 | 19 | 0 |
| dbo.posledni_elektromery | vt_var_id | 8 | 19 | 0 |
| dbo.posledni_elektromery | nt_var_id | 8 | 19 | 0 |
| dbo.posledni_elektromery | total_var_id | 8 | 19 | 0 |
| dbo.Mereni_vodomery | recid | 4 | 10 | 0 |
| dbo.Mereni_vodomery | identifikace | 250 | 0 | 0 |
| dbo.Mereni_vodomery | seriove_cislo | 4 | 10 | 0 |
| dbo.Mereni_vodomery | objem | 8 | 53 | 0 |
| dbo.Mereni_vodomery | platne | 1 | 1 | 0 |
| dbo.Mereni_vodomery | date | 8 | 23 | 3 |


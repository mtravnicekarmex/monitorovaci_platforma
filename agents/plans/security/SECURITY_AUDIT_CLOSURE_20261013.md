# Uzavření auditu Python prostředí

Datum: 2026-10-13. Stav: oba locky a všechna tři místní prostředí bez známých
nálezů v závěrečném auditu.

- Bezpečnostní toolchain: `msgpack` přešel z 1.2.0 na 1.2.1, potom `urllib3`
  z 2.7.0 na 2.8.0. Obě změny byly provedeny samostatně z offline wheelů;
  staré wheely zůstaly pro návrat v
  `artifacts/security/security_toolchain_20261013/wheels/`. Po každé změně
  prošly kontrola verze, `pip check` a spuštění `pip-audit`. Pro `urllib3`
  prošel i lokální HTTP požadavek na API health. Lock
  `requirements-security.lock.txt` nyní obsahuje obě opravené verze.
- Opravenou verzi msgpack potvrzuje
  [GHSA-6v7p-g79w-8964](https://github.com/msgpack/msgpack-python/security/advisories/GHSA-6v7p-g79w-8964).
  `urllib3 2.8.0` odpovídá opravené verzi ve třech nálezech auditu; stejná
  verze už před tímto krokem prošla nasazením v produkci.
- Pracovní `.venv`: importovatelný kód Pandas 3.0.3 neměl metadata instalace;
  porovnání s instalačním wheelem ukázalo jeden chybějící a 88 odlišných souborů z 1 561.
  Původní `pandas` a tři pozůstatky `~andas` byly beze smazání přesunuty do
  `%LOCALAPPDATA%/monitorovaci_platforma/backups/dev_venv_pandas_repair_20261013/`
  při úklidu pracovního stromu 2026-10-14. Čistá
  instalace wheelu Pandas 3.0.3 se nyní shoduje ve všech 1 561 kontrolovaných
  souborech; import Pandas/Streamlit a `pip check` prošly.
- Úplný audit pracovní `.venv` po opravě Pandas ještě našel 105 záznamů v
  sedmi balíčcích. Každý byl samostatně aktualizován z offline wheelu na
  produkčně ověřenou verzi: pypdf 6.19.0, Pillow 12.3.0, GitPython 3.1.62,
  urllib3 2.8.0, AnyIO 4.14.2, Soup Sieve 2.9.1 a Starlette 1.3.1. Po každé
  instalaci prošel `pip check`; staré i nové wheely zůstaly v
  `artifacts/security/dev_venv_dependencies_20261013/wheels/`.
- Závěrečné audity produkčního locku, produkční instalace, bezpečnostního
  locku, bezpečnostní instalace a pracovní `.venv` skončily s exit code 0 a
  nulou známých nálezů. JSON výstupy jsou pod
  `artifacts/security/security_toolchain_20261013/audit/` a
  `artifacts/security/dev_venv_dependencies_20261013/audit/dev_final.json`.
  Cílené testy prostředí, auditního nástroje a API autorizace: 249 prošlo.
- Produkční balíčky a běžící služby nebyly při uzavírání toolchainu a
  pracovní `.venv` restartovány ani měněny; produkční audit byl znovu ověřen.

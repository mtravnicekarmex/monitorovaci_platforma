# pip 26.2.1: dokončení auditu instalovaného prostředí

Datum: 2026-10-13. Stav: nasazeno a ověřeno.

- Výchozí produkční `pip 26.1.2` měl v auditu instalovaného prostředí dva
  záznamy se stejným identifikátorem `PYSEC-2026-3721` /
  `GHSA-qwm4-qh6w-59xr` (jedna unikátní zranitelnost). Podle zveřejněné
  [advisory](https://github.com/advisories/GHSA-qwm4-qh6w-59xr) je oprava v
  řadě 26.2; [changelog pip](https://pip.pypa.io/en/stable/news/) uvádí
  následné vydání 26.2.1.
- Offline wheel obou verzí, kandidátní ověřovač, kandidátní bootstrap a
  původní zdrojové soubory jsou v
  `artifacts/security/pip_26_2_1_candidate/`. Izolovaný kandidát prošel
  produkčním ověřovačem s overlayem a audit `pip==26.2.1` hlásil nula nálezů.
- `scripts/security/deploy_pip_26_2_1.ps1` prošel suchým během se stavem
  `ready`. Lokální apply 2026-10-13 v 14:26 Europe/Prague skončil
  `status=verified`, `installed=true`, `source_updated=true`, bez rollbacku.
  Zpráva je v `artifacts/security/pip_26_2_1_candidate/deployment_20261013_122613_847.json`.
- Produkční `pip`, `scripts/verify_production_environment.py` a
  `scripts/bootstrap_production_environment.ps1` jsou na 26.2.1.
  Instalace proběhla za běhu služeb: ověřovač, `pip check`, API a dashboard
  prošly před změnou i po ní. Aplikace se nerestartovala.
- Úplný následný audit produkčního locku i instalovaného prostředí skončil
  `status=ok`, oba výstupy mají nula známých zranitelností. Zprávy jsou v
  `artifacts/security/pip_26_2_1_candidate/deployed_audit/`.
- Stejný `pip` byl aktualizován také v `.venv-security` a `.venv`; odpovídající
  pin se změnil v `requirements-security.lock.txt` a
  `scripts/bootstrap_security_toolchain.ps1`. Bezpečnostní venv prošel
  `pip check` a spuštěním `pip-audit`. Pracovní `.venv` má nezávislou,
  již před aktualizací zjištěnou chybu: Streamlit 1.57.0 vyžaduje `pandas`,
  které v tomto prostředí chybí, a pip hlásí neplatnou distribuci `~andas`.
  Po aktualizaci je výsledek `pip check` stejný; na data `pandas` se nesahalo.
- Zaměřené testy produkčního ověřovače a nástroje auditu: 12 prošlo.
- Audit bezpečnostního locku po opravě pip nehlásí nález pro pip; samostatně
  hlásí pět záznamů v `msgpack 1.2.0` (dva záznamy jednoho ID) a
  `urllib3 2.7.0` (tři různá ID). Výstup je v
  `artifacts/security/pip_26_2_1_candidate/security_lock_audit.json`.
  Tyto balíčky nebyly v tomto kroku změněny.

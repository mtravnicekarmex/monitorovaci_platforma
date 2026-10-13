# pypdf: řízená oprava první položky auditu

## Výsledek nasazení 2026-10-13

Po opakovaném elevated dry-run (`status=ready`) proběhl samostatný produkční
krok s `status=verified`; auditní záznam:
`artifacts/security/pypdf_6_19_0_candidate/deployment_20261013_062222_564.json`.
Dashboard byl krátce odstaven a restartován s novým PID 16660. API PID 4332 a
Caddy PID 5676 zůstaly zachovány, scheduler běžel. Produkční prostředí přesně
odpovídá aktualizovanému lockfile, oba aktivní manifesty mají jediný změněný
pin `pypdf==6.19.0`, `pip check` prošel a produkční syntetický PDF fakturační
průchod prošel. Návrat nebyl potřeba.

Nový audit aktivního lockfile má pro `pypdf` nula nálezů. Zbývá 64 nálezů v pěti
jiných balíčcích lockfile; audit instalovaného prostředí má dalších dva nálezy
pro `pip` (celkem 66 v šesti balíčcích). Výsledky jsou v
`artifacts/security/pypdf_6_19_0_candidate/deployed_audit/`. Další balíčky
budou řešeny jednotlivě.

Předchozí pokus o spuštění produkčního kroku byl zrušen ve Windows UAC ještě
před zvýšením práv; tehdy nebyla provedena žádná produkční změna. Následný
opakovaný pokus byl schválen a dokončen.

Datum: 2026-10-13. Stav: produkční nasazení ověřeno.

## Rozsah a důvod

- Denní audit nalezl pro produkční `pypdf==6.13.0` 27 záznamů (20 různých
  primárních ID). Přímá cesta je nahrání PDF faktury v dashboardu, které
  `moduly/mereni/vodomery/SCVK/fakturace_pdf.py` čte přes `PdfReader` a
  `page.extract_text()`.
- Kandidát mění pouze přímý a zamčený pin `pypdf` na `6.19.0`. Podle dnešního
  kandidátního `pip-audit` má `pypdf` nula nálezů; zbývá 64 záznamů v pěti
  jiných balíčcích. Celkové exit code auditu proto správně zůstává 1.
- Při přípravě kandidáta zůstaly aktivní manifesty a `.venv-production` beze
  změny; změny do nich byly zavedeny až při výše uvedeném produkčním kroku.

## Připravené důkazy a návrat

- Izolovaná instalace: `artifacts/security/pypdf_6_19_0_candidate/site_packages/`.
  Kandidátní přímý a úplný manifest leží vedle ní; úplný manifest se liší
  od aktivního právě jedním pinem.
- Kandidátní audit: `artifacts/security/pypdf_6_19_0_candidate/audit/dependency_audit_latest.json`.
  Bezpečnostní runner nejdříve ověřil shodu stále aktivního produkčního
  prostředí s aktivním lockfile, pak auditoval kandidátní manifest odděleně.
- `tests/test_vodomery_billing_pdf.py` obsahuje nový syntetický PDF průchod
  od bajtů přes text až k fakturačnímu období a spotřebě. Všech šest testů
  prošlo s izolovaným `pypdf 6.19.0` i ve vývojovém baseline.
- Obě přesné wheel verze a jejich SHA-256 jsou pod
  `artifacts/security/pypdf_6_19_0_candidate/wheels/`:
  `6.13.0` = `DE1294AE49D6956EDB4E5C41527FB9E8716DDD2B120F2185C68AAB784D4FFE60`,
  `6.19.0` = `7E5D6E730E7DAE87D560A2CEE218B852F6498C8BE61966F3CD02EAD971E48D14`.
- Kopie současného balíčku, jeho dist-info a obou aktivních manifestů je v
  `artifacts/security/pypdf_6_19_0_candidate/rollback_baseline/`; hash
  kopie lockfile souhlasí s originálem.

## Podmínky samostatného produkčního kroku

1. Před zásahem znovu ověřit zdraví služeb, jeden scheduler a nepřítomnost
   aktivního jobu. Identifikovat přesný dashboard procesní strom na portu
   8001 v elevated Windows relaci. Naplánovat krátkou nedostupnost dashboardu.
2. Zachovat původní wheel, manifesty a balíček jako návratový bod. Nasadit
   jen `pypdf 6.19.0` a současně změnit právě dva piny v produkčních
   manifestech; žádné další závislosti ani `.env` se nemění.
3. Ověřit produkční prostředí přes
   `scripts/verify_production_environment.py`, dostupnost API/dashboardu,
   čerstvý scheduler heartbeat a cílený průchod syntetickou PDF fakturou.
   Restartovat dashboard kontrolovaně, aby načetl novou verzi; ostatní
   procesy měnit jen pokud je k tomu konkrétní důvod.
4. Při selhání obnovit oba původní manifesty a `pypdf 6.13.0` z připravené
   kopie/wheelu, zopakovat verifikaci prostředí a vrátit dashboard do provozu.

Přesný produkční restart/instalace musí být provedeny jako jeden kontrolovaný
údržbový zásah: každý start používá přesný lockfile, takže mezistav po změně
jen manifestu nebo jen instalace by neprošel startovní kontrolou.

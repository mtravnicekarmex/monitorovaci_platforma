# Vodoměry: návrh odběrů upozornění

Datum archivace návrhu: 2026-10-19. Stav: nenasazeno, bez schválené migrace
nebo odesílací logiky. Podle DEC-190 byl původní model odstraněn z aktivních
SQLAlchemy metadata, protože tabulka `monitoring.vodomery_alert_subscriptions`
v `PGDATABASE` neexistuje a aplikační kód jej nepoužívá. Tento dokument
uchovává návrh pro budoucí samostatnou revizi; není pokynem k vytvoření
tabulky ani k aktivaci zasílání upozornění.

## Zachovaný návrh datového kontraktu

Původní ORM návrh obsahoval:

| Sloupec | Návrh |
| --- | --- |
| `id` | Primární klíč, celé číslo. |
| `identifikace` | Volitelný `VARCHAR(250)`, navržený FK na `evidence.vodomery_identifikace.identifikace`, `ON DELETE RESTRICT`, `ON UPDATE RESTRICT`, název `fk_vodomery_subscriptions_ident_reference`. |
| `event_type` | Volitelný `VARCHAR(30)`. |
| `severity_min` | Povinný `VARCHAR(20)`, Python default `HIGH`. |
| `channel` | Povinný `VARCHAR(10)`. |
| `recipient` | Povinný `VARCHAR(250)`; obsahuje adresu či jiné kontaktní údaje a vyžaduje samostatné rozhodnutí o oprávnění, ochraně a správě. |
| `recipient_label` | Volitelný `VARCHAR(150)`. |
| `alert_type` | Povinný `VARCHAR(10)`, Python default `BOTH`. |
| `enabled` | Povinný `BOOLEAN`, serverový default `true`. |
| `note` | Volitelný `TEXT`. |
| `created_at` | Povinný timestamp bez časové zóny, serverový default `now()`. |
| `updated_at` | Povinný timestamp bez časové zóny, serverový default `now()`, ORM `onupdate=now()`. |

Navržené kontroly dovolovaly `channel` pouze `EMAIL` nebo `SMS`, `alert_type`
pouze `CREATED`, `RESOLVED` nebo `BOTH`, `severity_min` pouze `LOW`,
`MEDIUM`, `HIGH` nebo `CRITICAL` a `event_type` buď `NULL`, nebo jednu z
hodnot `NIGHT_USAGE`, `SPIKE`, `LONG_LEAK`, `SUSTAINED_HIGH_USAGE`,
`ZERO_FLOW`, `EXPECTED_ZERO_USAGE`, `OUTLIER_REVIEW`. Navržené indexy byly
`(enabled)` a `(identifikace, event_type, severity_min, enabled)`.

## Brána pro případné budoucí nasazení

- Znovu navrhnout práva k příjemcům, pravidla jejich volby, odhlášení,
  bezpečnost kontaktů a vazbu na současné alerty. Stávající alerting
  automaticky nezačíná používat tuto tabulku.
- Samostatně schválit datový kontrakt, migraci, naplnění a validaci FK vůči
  `evidence.vodomery_identifikace`; původní migrace pěti FK tuto tabulku
  výslovně vylučuje.
- Až po databázové migraci a kontrole dat vrátit případný produkční ORM model
  a doplnit autorizaci, odesílání, testy a provozní postup.

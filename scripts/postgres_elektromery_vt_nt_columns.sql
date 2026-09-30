ALTER TABLE monitoring."Mereni_elektromery_vse"
    ADD COLUMN IF NOT EXISTS vt DOUBLE PRECISION,
    ADD COLUMN IF NOT EXISTS nt DOUBLE PRECISION,
    ADD COLUMN IF NOT EXISTS total DOUBLE PRECISION,
    ADD COLUMN IF NOT EXISTS delta_vt DOUBLE PRECISION,
    ADD COLUMN IF NOT EXISTS delta_nt DOUBLE PRECISION,
    ADD COLUMN IF NOT EXISTS delta_total DOUBLE PRECISION;

UPDATE monitoring."Mereni_elektromery_vse"
SET total = objem
WHERE total IS NULL
  AND objem IS NOT NULL;

UPDATE monitoring."Mereni_elektromery_vse"
SET delta_total = delta
WHERE delta_total IS NULL
  AND delta IS NOT NULL;

BEGIN;
SET LOCAL lock_timeout = '3s';
SET LOCAL statement_timeout = '10s';

ALTER TABLE evidence.vodovodni_uzly ALTER COLUMN typ SET NOT NULL;

COMMIT;

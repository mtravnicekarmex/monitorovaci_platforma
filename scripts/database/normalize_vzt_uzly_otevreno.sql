BEGIN;
SET LOCAL lock_timeout = '3s';
SET LOCAL statement_timeout = '15s';

CREATE OR REPLACE FUNCTION evidence.trg_vzt_uzly_normalizuj_otevreno()
RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    NEW.otevreno := NULL;
    RETURN NEW;
END
$$;

CREATE OR REPLACE TRIGGER vzt_uzly_normalizuj_otevreno
BEFORE INSERT OR UPDATE ON evidence.vzt_rozvody_uzly
FOR EACH ROW
WHEN (NEW.typ <> 'klapka' AND NEW.otevreno IS NOT NULL)
EXECUTE FUNCTION evidence.trg_vzt_uzly_normalizuj_otevreno();

COMMIT;

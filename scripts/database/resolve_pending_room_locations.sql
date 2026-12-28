BEGIN;
SET LOCAL lock_timeout = '3s';
SET LOCAL statement_timeout = '60s';

LOCK TABLE evidence."MÍSTNOSTI", evidence."RACKY", evidence.plynovodni_uzly,
    evidence.vodovodni_uzly IN SHARE ROW EXCLUSIVE MODE;

-- A NULL reference leaves both source labels available for later reconciliation.
ALTER TABLE evidence."MÍSTNOSTI" ADD CONSTRAINT mistnosti_umisteni_klic
    UNIQUE (budova, "místnost", mistnost_id);
ALTER TABLE evidence."RACKY" ALTER COLUMN mistnost_id DROP EXPRESSION;
ALTER TABLE evidence.plynovodni_uzly ALTER COLUMN mistnost_id DROP EXPRESSION;
ALTER TABLE evidence.vodovodni_uzly ALTER COLUMN mistnost_id DROP EXPRESSION;

-- Serialize location edits even when neither transaction can see a matching
-- row yet. A changed row version makes a stale repeatable-read writer retry.
CREATE TABLE evidence.mistnosti_zamek_parovani (
    id boolean PRIMARY KEY CHECK (id)
);
INSERT INTO evidence.mistnosti_zamek_parovani VALUES (true);

CREATE FUNCTION evidence.trg_zamkni_parovani_mistnosti() RETURNS trigger
LANGUAGE plpgsql AS $$
BEGIN
    UPDATE evidence.mistnosti_zamek_parovani SET id = true WHERE id;
    IF NOT FOUND THEN
        RAISE EXCEPTION 'Chybí zámek párování místností.';
    END IF;
    RETURN NULL;
END
$$;

CREATE FUNCTION evidence.trg_dopln_mistnost_id() RETURNS trigger
LANGUAGE plpgsql AS $$
BEGIN
    SELECT m.mistnost_id INTO NEW.mistnost_id
    FROM evidence."MÍSTNOSTI" AS m
    WHERE m.budova = NEW.budova AND m."místnost" = NEW."místnost"
      AND btrim(NEW.budova) <> '' AND btrim(NEW."místnost") <> '';
    RETURN NEW;
END
$$;

CREATE FUNCTION evidence.trg_prirad_cekajici_umisteni() RETURNS trigger
LANGUAGE plpgsql AS $$
DECLARE
    vrstva regclass;
    ceka boolean;
BEGIN
    IF NEW.mistnost_id IS NULL OR btrim(NEW.budova) = '' OR btrim(NEW."místnost") = '' THEN
        RETURN NULL;
    END IF;
    IF TG_OP = 'UPDATE' AND (NEW.budova, NEW."místnost") IS NOT DISTINCT FROM
                            (OLD.budova, OLD."místnost") THEN
        RETURN NULL;
    END IF;
    FOREACH vrstva IN ARRAY ARRAY['evidence."RACKY"'::regclass,
                                  'evidence.plynovodni_uzly'::regclass,
                                  'evidence.vodovodni_uzly'::regclass]
    LOOP
        -- An empty UPDATE would still run the gas network's statement triggers.
        EXECUTE format('SELECT EXISTS (SELECT FROM %s WHERE mistnost_id IS NULL
                        AND budova = $1 AND "místnost" = $2)', vrstva)
            INTO ceka USING NEW.budova, NEW."místnost";
        IF ceka THEN
            EXECUTE format('UPDATE %s SET mistnost_id = $3 WHERE mistnost_id IS NULL
                            AND budova = $1 AND "místnost" = $2', vrstva)
                USING NEW.budova, NEW."místnost", NEW.mistnost_id;
        END IF;
    END LOOP;
    RETURN NULL;
END
$$;

CREATE TRIGGER mistnosti_zamkni_parovani
BEFORE INSERT OR DELETE OR UPDATE OF budova, "místnost" ON evidence."MÍSTNOSTI"
FOR EACH STATEMENT EXECUTE FUNCTION evidence.trg_zamkni_parovani_mistnosti();
CREATE TRIGGER mistnosti_prirad_cekajici
AFTER INSERT OR UPDATE OF budova, "místnost" ON evidence."MÍSTNOSTI"
FOR EACH ROW EXECUTE FUNCTION evidence.trg_prirad_cekajici_umisteni();

DO $$
DECLARE
    vrstva regclass;
BEGIN
    FOREACH vrstva IN ARRAY ARRAY['evidence."RACKY"'::regclass,
                                  'evidence.plynovodni_uzly'::regclass,
                                  'evidence.vodovodni_uzly'::regclass]
    LOOP
        EXECUTE format('CREATE TRIGGER umisteni_zamkni_parovani BEFORE INSERT
                        OR UPDATE OF budova, "místnost", mistnost_id ON %s
                        FOR EACH STATEMENT EXECUTE FUNCTION evidence.trg_zamkni_parovani_mistnosti()', vrstva);
        EXECUTE format('CREATE TRIGGER umisteni_dopln_mistnost_id BEFORE INSERT
                        OR UPDATE OF budova, "místnost", mistnost_id ON %s
                        FOR EACH ROW EXECUTE FUNCTION evidence.trg_dopln_mistnost_id()', vrstva);
        EXECUTE format('UPDATE %s z SET mistnost_id = NULL
                        WHERE z.mistnost_id IS DISTINCT FROM (
                            SELECT m.mistnost_id FROM evidence."MÍSTNOSTI" m
                            WHERE m.budova = z.budova AND m."místnost" = z."místnost"
                              AND btrim(z.budova) <> '''' AND btrim(z."místnost") <> '''')', vrstva);
        EXECUTE format('ALTER TABLE %s ADD CONSTRAINT umisteni_mistnosti_fk
                        FOREIGN KEY (budova, "místnost", mistnost_id)
                        REFERENCES evidence."MÍSTNOSTI" (budova, "místnost", mistnost_id)
                        ON UPDATE CASCADE', vrstva);
    END LOOP;
END
$$;

COMMIT;

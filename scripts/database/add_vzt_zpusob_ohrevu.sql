BEGIN;
SET LOCAL lock_timeout = '3s';
SET LOCAL statement_timeout = '120s';

ALTER TABLE evidence."VZT" ADD COLUMN zpusob_ohrevu text,
    ALTER COLUMN bez_tepla DROP DEFAULT;

-- Classify only units with a verified legacy connection. SET NOT NULL
-- aborts the migration if an existing row needs an operator decision.
UPDATE evidence."VZT" v SET zpusob_ohrevu = 'topny_okruh'
FROM evidence.topeni_uzly s, evidence.topeni_uzly r
WHERE s.node_id = v.node_id_privod AND r.node_id = v.node_id_zpatecka
  AND s.node_id <> r.node_id AND s.topny_okruh = v.topny_okruh
  AND r.topny_okruh = v.topny_okruh;

ALTER TABLE evidence."VZT" ALTER COLUMN zpusob_ohrevu SET NOT NULL,
    ADD CONSTRAINT vzt_pripojeni_ohrevu CHECK (
        (zpusob_ohrevu = 'elektrina' AND node_id_privod IS NULL
            AND node_id_zpatecka IS NULL AND topny_okruh IS NULL AND bez_tepla IS NULL)
        OR
        (zpusob_ohrevu = 'topny_okruh' AND node_id_privod IS NOT NULL
            AND node_id_zpatecka IS NOT NULL AND node_id_privod <> node_id_zpatecka
            AND bez_tepla IS NOT NULL)
    );

CREATE OR REPLACE FUNCTION evidence.trg_fill_vzt() RETURNS trigger
LANGUAGE plpgsql AS $$
BEGIN
    IF NEW.zpusob_ohrevu IS DISTINCT FROM 'topny_okruh' THEN
        IF TG_OP = 'UPDATE' AND OLD.zpusob_ohrevu = 'topny_okruh'
           AND NEW.zpusob_ohrevu = 'elektrina' THEN
            NEW.node_id_privod := NULL;
            NEW.node_id_zpatecka := NULL;
        END IF;
        NEW.topny_okruh := NULL;
        NEW.bez_tepla := NULL;
        RETURN NEW;
    END IF;

    SELECT s.topny_okruh INTO NEW.topny_okruh
    FROM evidence.topeni_uzly s JOIN evidence.topeni_uzly r ON r.topny_okruh = s.topny_okruh
    WHERE s.node_id = NEW.node_id_privod AND r.node_id = NEW.node_id_zpatecka;

    IF TG_OP = 'INSERT' OR
       (OLD.zpusob_ohrevu, OLD.node_id_privod, OLD.node_id_zpatecka) IS DISTINCT FROM
       (NEW.zpusob_ohrevu, NEW.node_id_privod, NEW.node_id_zpatecka) THEN
        IF NEW.topny_okruh IS NULL OR NEW.node_id_privod = NEW.node_id_zpatecka THEN
            RAISE EXCEPTION 'VZT potřebuje dva různé uzly stejného topného okruhu.'
                USING ERRCODE = '23514';
        END IF;
        -- The AFTER STATEMENT trigger evaluates the new network topology.
        NEW.bez_tepla := TRUE;
    ELSIF current_setting('evidence.recompute_topeni_running', true) IS DISTINCT FROM '1' THEN
        NEW.bez_tepla := OLD.bez_tepla;
    END IF;
    RETURN NEW;
END;
$$;

CREATE OR REPLACE TRIGGER trg_fill_vzt
BEFORE INSERT OR UPDATE OF zpusob_ohrevu, node_id_privod, node_id_zpatecka, topny_okruh, bez_tepla
ON evidence."VZT" FOR EACH ROW EXECUTE FUNCTION evidence.trg_fill_vzt();

-- VZT and boilers expose the same topology fields to this statement trigger.
DROP TRIGGER trg_recompute_topeni_from_vzt ON evidence."VZT";
CREATE TRIGGER trg_vzt_insert AFTER INSERT ON evidence."VZT"
REFERENCING NEW TABLE AS nove FOR EACH STATEMENT
EXECUTE FUNCTION evidence.trg_recompute_topeni_from_bojlery();
CREATE TRIGGER trg_vzt_delete AFTER DELETE ON evidence."VZT"
REFERENCING OLD TABLE AS puvodni FOR EACH STATEMENT
EXECUTE FUNCTION evidence.trg_recompute_topeni_from_bojlery();
CREATE TRIGGER trg_vzt_update AFTER UPDATE ON evidence."VZT"
REFERENCING OLD TABLE AS puvodni NEW TABLE AS nove FOR EACH STATEMENT
EXECUTE FUNCTION evidence.trg_recompute_topeni_from_bojlery();

CREATE OR REPLACE VIEW evidence.v_pripojeni_vzt_a_bojleru AS
SELECT topny_okruh, node_id_privod, node_id_zpatecka FROM evidence."VZT"
WHERE zpusob_ohrevu = 'topny_okruh'
UNION
SELECT s.topny_okruh, b.node_id_privod, b.node_id_zpatecka
FROM evidence."BOJLERY" b
JOIN evidence.topeni_uzly s ON s.node_id = b.node_id_privod
JOIN evidence.topeni_uzly e ON e.node_id = b.node_id_zpatecka AND e.topny_okruh = s.topny_okruh
WHERE b.zpusob_ohrevu = 'topny_okruh';

-- Recompute external heat only for connected VZT. Preserve the reviewed
-- complete-path algorithm and the recalculations for all other devices.
DO $migration$
DECLARE
    network regprocedure := 'evidence.recompute_topeni_network()'::regprocedure;
    ddl text;
BEGIN
    IF (SELECT md5(replace(prosrc, chr(13), '')) FROM pg_proc WHERE oid = network)
       <> '3f83b93212e7ade61d1c3e9955236628' THEN
        RAISE EXCEPTION 'Definice přepočtu topení se změnila. Zkontrolujte migraci.';
    END IF;
    ddl := replace(pg_get_functiondef(network), chr(13), '');
    ddl := replace(ddl, E'UPDATE evidence."VZT"\n    SET bez_tepla = TRUE\n    WHERE TRUE;',
                        E'UPDATE evidence."VZT"\n    SET bez_tepla = TRUE\n    WHERE zpusob_ohrevu = ''topny_okruh'';');
    ddl := replace(ddl, E'    WHERE v.topny_okruh = o.topny_okruh\n      AND v.node_id_privod IS NOT NULL',
                        E'    WHERE v.zpusob_ohrevu = ''topny_okruh'' AND v.topny_okruh = o.topny_okruh\n      AND v.node_id_privod IS NOT NULL');
    EXECUTE ddl;
END;
$migration$;

-- Append the mode after the existing fields of the revision/map view.
CREATE OR REPLACE VIEW evidence."v_VZT" AS
SELECT v.fid, v.geom, v."výrobce", v.typ, v."výrobní_číslo", v."rok_výroby",
       v."místnost", v.patro, v.budova, v.mistnost_id, v.topny_okruh,
       v.node_id_privod, v.node_id_zpatecka, v.bez_tepla, r.revize_id,
       r.datum AS revize_datum, r.delka_platnosti AS revize_delka_platnosti,
       r.datum_platnosti AS revize_datum_platnosti, r.typ_zarizeni AS revize_typ_zarizeni,
       r.nazev_revize AS revize_nazev, r.dodavatel AS revize_dodavatel,
       r.servisni_smlouva AS revize_servisni_smlouva, r.soubor AS revize_soubor,
       r.poznamka AS revize_poznamka, v.foto, v.zpusob_ohrevu
FROM evidence."VZT" v LEFT JOIN revize.v_aktualni_revize r
  ON r.zarizeni_id = v.fid AND r.typ_zarizeni::text = 'VZT';

COMMIT;

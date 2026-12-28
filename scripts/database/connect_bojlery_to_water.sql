BEGIN;
SET LOCAL lock_timeout = '3s';
SET LOCAL statement_timeout = '120s';

ALTER TABLE evidence."BOJLERY"
    ADD FOREIGN KEY (node_id_studena) REFERENCES evidence.vodovodni_uzly (node_id),
    ADD FOREIGN KEY (node_id_tepla) REFERENCES evidence.vodovodni_uzly (node_id),
    ADD FOREIGN KEY (node_id_cirkulace) REFERENCES evidence.vodovodni_uzly (node_id),
    ADD CONSTRAINT bojler_ruzne_vodovodni_uzly CHECK (
        node_id_studena <> node_id_tepla AND node_id_studena <> node_id_cirkulace
        AND node_id_tepla <> node_id_cirkulace
    );
ALTER TABLE evidence.vodovodni_potrubi ADD COLUMN stav_tuv text
    CHECK (stav_tuv IN ('dostupna', 'predpokladana', 'nedostupna'));

-- A boiler cannot supply itself through a return or another boiler's outlet.
-- UNION deduplicates visited nodes even in a ring.
CREATE VIEW evidence.v_bojlery_s_privodem_vody AS
WITH RECURSIVE studena(node_id) AS (
    SELECT node_id FROM evidence.vodovodni_uzly WHERE typ = 'zdroj' AND "otevřeno"
    UNION
    SELECT n.node_id
    FROM studena s
    JOIN evidence.vodovodni_potrubi p ON s.node_id IN (p.start_node_id, p.end_node_id)
    JOIN evidence.vodovodni_uzly n ON n.node_id = CASE WHEN p.start_node_id = s.node_id
        THEN p.end_node_id ELSE p.start_node_id END
    WHERE n."otevřeno" AND (p.teplota IS NULL OR p.teplota NOT IN ('teplá', 'cirkulace'))
)
SELECT b.fid, b.node_id_studena, b.node_id_tepla, b.node_id_cirkulace,
       b.zpusob_ohrevu, b.bez_tepla
FROM evidence."BOJLERY" b
JOIN studena s ON s.node_id = b.node_id_studena
JOIN evidence.vodovodni_uzly v ON v.node_id = b.node_id_tepla AND v."otevřeno";

-- Physical pipes retain their original bidirectional traversal. A virtual
-- edge has no pipe identity and only conducts from cold inlet to hot outlet.
CREATE VIEW evidence.v_hrany_vodovodni_site AS
SELECT start_node_id, end_node_id, edge_id FROM evidence.vodovodni_potrubi
UNION ALL
SELECT end_node_id, start_node_id, edge_id FROM evidence.vodovodni_potrubi
WHERE end_node_id IS DISTINCT FROM start_node_id
UNION ALL
SELECT node_id_studena, node_id_tepla, NULL::bigint FROM evidence.v_bojlery_s_privodem_vody;

CREATE FUNCTION evidence.refresh_stav_tuv() RETURNS void LANGUAGE plpgsql AS $$
BEGIN
    PERFORM pg_advisory_xact_lock(hashtextextended('evidence.recompute_network', 0));
    WITH RECURSIVE
    zdroje AS MATERIALIZED (SELECT * FROM evidence.v_bojlery_s_privodem_vody),
    hrany AS MATERIALIZED (
        SELECT p.fid, p.teplota, e.od, e.k
        FROM evidence.vodovodni_potrubi p
        CROSS JOIN LATERAL (VALUES (p.start_node_id, p.end_node_id),
                                   (p.end_node_id, p.start_node_id)) e(od, k)
        WHERE p.teplota IN ('teplá', 'cirkulace')
    ),
    -- The return line can receive hot water but never feeds the supply line.
    dosah(bojler, uzel, vratna) AS (
        SELECT fid, node_id_tepla, false FROM zdroje
        UNION
        SELECT d.bojler, h.k, h.teplota = 'cirkulace'
        FROM dosah d JOIN hrany h ON h.od = d.uzel
        JOIN evidence.vodovodni_uzly u ON u.node_id = h.k AND u."otevřeno"
        WHERE NOT d.vratna OR h.teplota = 'cirkulace'
    ),
    navrat(bojler, uzel) AS (
        SELECT z.fid, u.node_id FROM zdroje z
        JOIN evidence.vodovodni_uzly u ON u.node_id = z.node_id_cirkulace AND u."otevřeno"
        UNION
        SELECT n.bojler, h.k FROM navrat n
        JOIN hrany h ON h.od = n.uzel AND h.teplota = 'cirkulace'
        JOIN evidence.vodovodni_uzly u ON u.node_id = h.k AND u."otevřeno"
    ),
    dodavka AS (
        SELECT h.fid, max(CASE WHEN z.bez_tepla IS FALSE THEN 2
                               WHEN z.zpusob_ohrevu = 'elektrina' THEN 1 ELSE 0 END) AS teplo,
               bool_or(n.uzel IS NOT NULL) AS ma_navrat
        FROM dosah d JOIN zdroje z ON z.fid = d.bojler
        JOIN hrany h ON h.od = d.uzel AND (NOT d.vratna OR h.teplota = 'cirkulace')
        LEFT JOIN navrat n ON n.bojler = d.bojler AND n.uzel = h.k
        GROUP BY h.fid
    ),
    stav AS (
        SELECT p.fid, CASE WHEN p.teplota IN ('teplá', 'cirkulace') THEN
            CASE WHEN p.bez_vody IS FALSE AND d.teplo = 2 THEN 'dostupna'
                 WHEN p.bez_vody IS FALSE AND d.teplo = 1 THEN 'predpokladana'
                 ELSE 'nedostupna' END END AS tuv,
            CASE WHEN p.teplota = 'cirkulace' AND p.bez_vody IS FALSE
                      AND NOT coalesce(d.ma_navrat, false) THEN 'stoji'
                 ELSE p.stav_prutoku END AS prutok
        FROM evidence.vodovodni_potrubi p LEFT JOIN dodavka d USING (fid)
        WHERE p.teplota IN ('teplá', 'cirkulace') OR p.stav_tuv IS NOT NULL
    )
    UPDATE evidence.vodovodni_potrubi p SET stav_tuv = s.tuv, stav_prutoku = s.prutok
    FROM stav s WHERE p.fid = s.fid AND
        (p.stav_tuv, p.stav_prutoku) IS DISTINCT FROM (s.tuv, s.prutok);
END;
$$;

-- Extend the five traversals of the reviewed water function. Leave the
-- physical pipe aggregates, direction, filter and reducer rules in place.
DO $migration$
DECLARE
    network regprocedure := 'evidence.recompute_network()'::regprocedure;
    ddl text;
    alias_name text;
    anchor text;
BEGIN
    IF (SELECT md5(replace(prosrc, chr(13), '')) FROM pg_proc WHERE oid = network)
       <> '58e8bbd59580fba7e46e93fe4863c8b1' THEN
        RAISE EXCEPTION 'Definice přepočtu vodovodu se změnila. Zkontrolujte migraci.';
    END IF;
    ddl := replace(pg_get_functiondef(network), chr(13), '');
    FOREACH alias_name IN ARRAY ARRAY['s', 't'] LOOP
        anchor := format(E'JOIN evidence.vodovodni_potrubi p\n          ON p.start_node_id = %1$s.node_id\n          OR p.end_node_id = %1$s.node_id', alias_name);
        ddl := replace(ddl, anchor, format('JOIN evidence.v_hrany_vodovodni_site p ON p.start_node_id = %s.node_id', alias_name));
    END LOOP;
    IF regexp_count(ddl, 'JOIN evidence[.]v_hrany_vodovodni_site p') <> 5 THEN
        RAISE EXCEPTION 'Neúplné napojení bojlerů na vodovodní síť.';
    END IF;
    ddl := replace(ddl, E'\nBEGIN\n', $guard$
BEGIN
    IF current_setting('evidence.recompute_voda_running', true) = '1' THEN RETURN; END IF;
    PERFORM pg_advisory_xact_lock(hashtextextended('evidence.recompute_network', 0));
    PERFORM set_config('evidence.recompute_voda_running', '1', true);
$guard$);
    ddl := replace(ddl, 'PERFORM evidence.recompute_hydranty();', $finish$
    PERFORM evidence.recompute_hydranty();
    PERFORM evidence.refresh_stav_tuv();
    PERFORM set_config('evidence.recompute_voda_running', '0', true);$finish$);
    EXECUTE ddl;
END;
$migration$;

CREATE OR REPLACE TRIGGER trg_recompute_network_potrubi
AFTER INSERT OR DELETE OR UPDATE OF geom, start_node_id, end_node_id, edge_id, teplota
ON evidence.vodovodni_potrubi FOR EACH STATEMENT EXECUTE FUNCTION evidence.trg_recompute_network();

CREATE FUNCTION evidence.trg_voda_bojlery() RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE
    voda boolean;
    ohrev boolean;
BEGIN
    IF TG_OP = 'INSERT' THEN
        SELECT EXISTS (SELECT FROM nove WHERE node_id_tepla IS NOT NULL) INTO voda;
    ELSIF TG_OP = 'DELETE' THEN
        SELECT EXISTS (SELECT FROM puvodni WHERE node_id_tepla IS NOT NULL) INTO voda;
    ELSE
        SELECT bool_or((p.node_id_studena, p.node_id_tepla, p.node_id_cirkulace)
                      IS DISTINCT FROM (n.node_id_studena, n.node_id_tepla, n.node_id_cirkulace)),
               bool_or((p.zpusob_ohrevu, p.bez_tepla) IS DISTINCT FROM (n.zpusob_ohrevu, n.bez_tepla))
        INTO voda, ohrev FROM puvodni p FULL JOIN nove n USING (fid);
    END IF;
    IF voda THEN PERFORM evidence.recompute_network();
    ELSIF ohrev THEN PERFORM evidence.refresh_stav_tuv();
    END IF;
    RETURN NULL;
END;
$$;
CREATE TRIGGER trg_voda_bojlery_insert AFTER INSERT ON evidence."BOJLERY"
REFERENCING NEW TABLE AS nove FOR EACH STATEMENT EXECUTE FUNCTION evidence.trg_voda_bojlery();
CREATE TRIGGER trg_voda_bojlery_delete AFTER DELETE ON evidence."BOJLERY"
REFERENCING OLD TABLE AS puvodni FOR EACH STATEMENT EXECUTE FUNCTION evidence.trg_voda_bojlery();
CREATE TRIGGER trg_voda_bojlery_update AFTER UPDATE ON evidence."BOJLERY"
REFERENCING OLD TABLE AS puvodni NEW TABLE AS nove FOR EACH STATEMENT EXECUTE FUNCTION evidence.trg_voda_bojlery();

SELECT evidence.recompute_network();
COMMIT;

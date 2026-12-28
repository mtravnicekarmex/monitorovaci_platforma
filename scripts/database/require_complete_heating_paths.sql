BEGIN;
SET LOCAL lock_timeout = '3s';
SET LOCAL statement_timeout = '120s';

-- Replace only step 5B of the installed heat-network calculation. The
-- existing circuit, boiler, VZT and source-loop rules share this function.
DO $migration$
DECLARE
    network regprocedure := 'evidence.recompute_topeni_network()'::regprocedure;
    ddl text;
    first_pos integer;
    next_pos integer;
BEGIN
    IF (SELECT md5(replace(prosrc, chr(13), '')) FROM pg_proc WHERE oid = network)
        <> 'f803a95ccc2987893d90840f0a03d1ec' THEN
        RAISE EXCEPTION 'Definice přepočtu topení se změnila. Zkontrolujte migraci.';
    END IF;
    ddl := replace(pg_get_functiondef(network), chr(13), '');
    first_pos := strpos(ddl, '    -- 5B)');
    next_pos := strpos(ddl, '    -- 6) Přepočet TOPNE_OKRUHY.bez_tepla');
    IF first_pos = 0 OR next_pos <= first_pos THEN
        RAISE EXCEPTION 'Blok pro vyhodnocení úseků nebyl nalezen.';
    END IF;

    ddl := overlay(ddl placing $paths$    -- 5B) Fyzické úseky na úplných cestách k vlastní zpátečce okruhu.
    WITH RECURSIVE
    pipes AS MATERIALIZED (
        SELECT p.topny_okruh, p.fid, d.od, d.k, d.smer
        FROM evidence.topeni_potrubi p
        CROSS JOIN LATERAL (VALUES (p.start_node_id, p.end_node_id, 1),
                                   (p.end_node_id, p.start_node_id, -1)) d(od, k, smer)
        WHERE p.cast_systemu = 'topny_okruh' AND p."otevřeno" IS TRUE
    ),
    steps AS (
        SELECT topny_okruh, od, k FROM pipes
        UNION
        SELECT topny_okruh, node_id_privod, node_id_zpatecka FROM evidence."RADIÁTORY"
        UNION
        SELECT topny_okruh, node_id_privod, node_id_zpatecka FROM evidence.v_pripojeni_vzt_a_bojleru
    ),
    open_steps AS MATERIALIZED (
        SELECT s.* FROM steps s
        JOIN evidence.topeni_uzly u ON u.node_id = s.k AND u.topny_okruh = s.topny_okruh
        WHERE u.otevreno IS TRUE
    ),
    walk(okruh, cil, uzel, cesta) AS (
        -- Step 5A verifies the heat source and open supply before recording depth 0.
        SELECT o.topny_okruh, o.end_node_id, o.start_node_id, ARRAY[o.start_node_id]
        FROM evidence."TOPNE_OKRUHY" o
        JOIN tmp_topeni_nodes n ON n.topny_okruh = o.topny_okruh
             AND n.node_id = o.start_node_id AND n.depth = 0
        JOIN evidence.topeni_uzly z ON z.node_id = o.end_node_id
             AND z.typ = 'zpátečka' AND z.topny_okruh = o.topny_okruh AND z.otevreno
        UNION ALL
        SELECT w.okruh, w.cil, s.k, w.cesta || s.k
        FROM walk w JOIN open_steps s ON s.topny_okruh = w.okruh AND s.od = w.uzel
        WHERE w.uzel <> w.cil AND NOT (s.k = ANY(w.cesta))
    )
    INSERT INTO tmp_topeni_edges (topny_okruh, potrubi_fid, smer, depth)
    SELECT DISTINCT ON (w.okruh, p.fid) w.okruh, p.fid, p.smer, hop.i
    FROM walk w
    CROSS JOIN LATERAL generate_series(1, cardinality(w.cesta) - 1) hop(i)
    JOIN pipes p ON p.topny_okruh = w.okruh
        AND p.od = w.cesta[hop.i] AND p.k = w.cesta[hop.i + 1]
    WHERE w.uzel = w.cil
    ORDER BY w.okruh, p.fid, hop.i, p.smer;

$paths$ from first_pos for next_pos - first_pos);
    EXECUTE ddl;
END;
$migration$;

SELECT evidence.recompute_topeni_network();
COMMIT;

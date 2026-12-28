BEGIN;
SET LOCAL lock_timeout = '4s';
SET LOCAL statement_timeout = '120s';

ALTER TABLE evidence.chladivove_potrubi
    ADD COLUMN smer bigint CHECK (smer IN (-1, 1)),
    ALTER CONSTRAINT chladivove_potrubi_chladivovy_okruh_id_start_node_id_fkey DEFERRABLE INITIALLY DEFERRED,
    ALTER CONSTRAINT chladivove_potrubi_chladivovy_okruh_id_end_node_id_fkey DEFERRABLE INITIALLY DEFERRED;

COMMENT ON COLUMN evidence.chladivove_potrubi.smer IS
    'Směr na dostupné úplné cestě: 1 po geometrii, -1 proti geometrii, NULL bez prokázaného jednoznačného směru.';
COMMENT ON COLUMN evidence."KLIMATIZACE".node_id_privod_chladivo IS
    'Uzel přívodní větve okruhu: výstup venkovní jednotky nebo vstup vnitřní jednotky.';

-- Preserve digitizing order, including contiguous multipart lines. Gaps, a closed
-- line or overlapping candidate nodes must never manufacture a connection.
CREATE FUNCTION evidence.chladivo_konce(p evidence.chladivove_potrubi)
RETURNS TABLE (a bigint, b bigint) LANGUAGE sql STABLE AS $$
    WITH parts AS (
        SELECT part.path, part.geom, lag(postgis.ST_EndPoint(part.geom))
            OVER (ORDER BY part.path) AS previous_end
        FROM postgis.ST_Dump(p.geom) part
    ), ends AS (
        SELECT (array_agg(postgis.ST_StartPoint(geom) ORDER BY path))[1] AS first_pt,
               (array_agg(postgis.ST_EndPoint(geom) ORDER BY path DESC))[1] AS last_pt
        FROM parts
        HAVING bool_and(previous_end IS NULL OR postgis.ST_Equals(previous_end,postgis.ST_StartPoint(geom)))
    ), matches AS (
        SELECT ep.side, min(u.node_id) AS id
        FROM ends CROSS JOIN LATERAL (VALUES (1,first_pt),(2,last_pt)) ep(side,pt)
        JOIN evidence.chladivove_uzly u ON u.chladivovy_okruh_id=p.chladivovy_okruh_id
            AND postgis.ST_Intersects(u.geom,ep.pt)
            AND (u.budova IS NULL OR p.budova IS NULL OR u.budova=p.budova)
            AND (u.patro IS NULL OR p.patro IS NULL OR u.patro=p.patro)
        WHERE NOT postgis.ST_Equals(first_pt,last_pt)
        GROUP BY ep.side HAVING count(*)=1
    )
    SELECT max(id) FILTER (WHERE side=1), max(id) FILTER (WHERE side=2) FROM matches
$$;

CREATE FUNCTION evidence.chladivo_vysledky(okruh text)
RETURNS TABLE (druh text, id bigint, bez boolean, vetev text, smer bigint)
LANGUAGE sql STABLE AS $$
WITH RECURSIVE
devices(kind,id,a,b,down) AS (
    SELECT CASE k.druh WHEN 'venkovní' THEN 'source' WHEN 'vnitřní' THEN 'indoor' ELSE 'unknown' END,
           k.fid,k.node_id_privod_chladivo,k.node_id_zpatecka_chladivo,k.mimo_provoz
    FROM evidence."KLIMATIZACE" k WHERE k.chladivovy_okruh_id=okruh
    UNION ALL
    SELECT 'vzt',v.fid,v.node_id_privod_chladivo,v.node_id_zpatecka_chladivo,NULL::boolean
    FROM evidence."VZT" v WHERE v.chladivovy_okruh_id=okruh
), ports AS (
    SELECT d.*,t.side,t.node FROM devices d
    CROSS JOIN LATERAL (VALUES ('privod',d.a),('zpatecka',d.b)) t(side,node)
    WHERE d.kind <> 'unknown'
), nodes AS (
    SELECT node_id,otevreno FROM evidence.chladivove_uzly WHERE chladivovy_okruh_id=okruh
), pipes AS (
    SELECT edge_id,start_node_id AS a,end_node_id AS b,otevreno FROM evidence.chladivove_potrubi
    WHERE chladivovy_okruh_id=okruh
), arcs AS (
    SELECT p.edge_id,e.a,e.b,e.sign,p.otevreno FROM pipes p
    CROSS JOIN LATERAL (VALUES (p.a,p.b,1),(p.b,p.a,-1)) e(a,b,sign)
    WHERE e.a IS NOT NULL AND e.b IS NOT NULL
), labels(node,side) AS (
    SELECT node,side FROM ports WHERE node IS NOT NULL
    UNION
    SELECT e.b,l.side FROM labels l JOIN arcs e ON e.a=l.node
), node_side AS (
    SELECT node,min(side) AS side FROM labels GROUP BY node HAVING count(*)=1
), branches AS (
    SELECT p.*,s.side FROM pipes p LEFT JOIN node_side s ON s.node=p.a AND p.b IS NOT NULL
), circuit AS (
    SELECT CASE WHEN bool_or(down IS FALSE) THEN false WHEN bool_and(down IS TRUE) THEN true END AS down
    FROM devices WHERE kind='source'
), incomplete AS (
    SELECT EXISTS (SELECT FROM branches WHERE side IS NULL)
        OR EXISTS (SELECT FROM devices WHERE kind='unknown' OR
             (kind='source' AND down IS NOT TRUE AND (a IS NULL OR b IS NULL))) AS uncertain
),
-- Walk each branch separately. Even a closed path documents a connection,
-- but only an open supply AND return to the same source can provide cooling.
walk(src,side,node,visited,edges,dirs,passable) AS (
    SELECT p.id,p.side,p.node,ARRAY[p.node],ARRAY[]::bigint[],ARRAY[]::integer[],n.otevreno
    FROM ports p JOIN nodes n ON n.node_id=p.node JOIN node_side s ON s.node=p.node AND s.side=p.side
    WHERE p.kind='source'
    UNION ALL
    SELECT w.src,w.side,e.b,w.visited||e.b,w.edges||e.edge_id,
           w.dirs || (CASE w.side WHEN 'privod' THEN e.sign ELSE -e.sign END),
           w.passable AND e.otevreno AND n.otevreno
    FROM walk w JOIN arcs e ON e.a=w.node JOIN nodes n ON n.node_id=e.b
    WHERE NOT e.b=ANY(w.visited)
), legs AS (
    SELECT p.kind,p.id,w.* FROM walk w JOIN ports p ON p.node=w.node AND p.side=w.side
    WHERE p.kind IN ('indoor','vzt')
), other_leg AS (
    SELECT kind,id,src,side,bool_or(passable) AS passable FROM legs GROUP BY kind,id,src,side
), paths AS (
    SELECT l.*, l.passable AND r.passable AS open, s.down
    FROM legs l JOIN other_leg r ON (r.kind,r.id,r.src)=(l.kind,l.id,l.src) AND r.side<>l.side
    JOIN devices s ON s.kind='source' AND s.id=l.src
), load_paths AS (
    SELECT kind,id,bool_or(open AND down IS FALSE) AS supplied,
           bool_or(open AND down IS NULL) AS possible
    FROM paths GROUP BY kind,id
), edge_paths AS (
    SELECT e.edge_id,bool_or(p.open AND p.down IS FALSE) AS supplied,
           bool_or(p.open AND p.down IS NULL) AS possible,
           min(e.dir) FILTER (WHERE p.open AND p.down IS FALSE) AS lo,
           max(e.dir) FILTER (WHERE p.open AND p.down IS FALSE) AS hi
    FROM paths p CROSS JOIN LATERAL unnest(p.edges,p.dirs) e(edge_id,dir) GROUP BY e.edge_id
)
SELECT 'circuit',NULL::bigint,c.down,NULL::text,NULL::bigint FROM circuit c
UNION ALL
SELECT d.kind,d.id,CASE WHEN d.kind='source' THEN d.down WHEN d.kind='unknown' THEN NULL
    WHEN l.supplied THEN false WHEN c.down OR NOT a.otevreno OR NOT b.otevreno THEN true
    WHEN l.possible OR i.uncertain OR l.id IS NULL THEN NULL ELSE true END,NULL,NULL
FROM devices d CROSS JOIN circuit c CROSS JOIN incomplete i
LEFT JOIN load_paths l USING (kind,id) LEFT JOIN nodes a ON a.node_id=d.a LEFT JOIN nodes b ON b.node_id=d.b
UNION ALL
SELECT 'pipe',p.edge_id,CASE WHEN e.supplied THEN false
    WHEN c.down OR NOT p.otevreno OR NOT a.otevreno OR NOT b.otevreno THEN true
    WHEN e.possible OR i.uncertain OR NOT EXISTS (SELECT FROM paths)
      OR (e.edge_id IS NULL AND EXISTS (SELECT FROM devices d WHERE d.kind IN ('indoor','vzt')
              AND NOT EXISTS (SELECT FROM load_paths l WHERE (l.kind,l.id)=(d.kind,d.id)))) THEN NULL
    ELSE true END,
    p.side, CASE WHEN e.supplied AND e.lo=e.hi THEN e.lo::bigint END
FROM branches p CROSS JOIN circuit c CROSS JOIN incomplete i LEFT JOIN edge_paths e USING(edge_id)
LEFT JOIN nodes a ON a.node_id=p.a LEFT JOIN nodes b ON b.node_id=p.b
$$;

CREATE FUNCTION evidence.prepocet_chladiva(okruh text) RETURNS void LANGUAGE plpgsql AS $$
DECLARE prior text := current_setting('evidence.prepocet_chladiva',true);
BEGIN
    -- Compatible with foreign-key KEY SHARE locks. Concurrent editors of the
    -- same circuit serialize before reading the graph in the following query.
    PERFORM 1 FROM evidence."CHLADIVOVE_OKRUHY" WHERE chladivovy_okruh_id=okruh FOR NO KEY UPDATE;
    IF NOT FOUND THEN RETURN; END IF;
    PERFORM set_config('evidence.prepocet_chladiva','1',true);
    WITH ends AS MATERIALIZED (
        SELECT p.fid,k.* FROM evidence.chladivove_potrubi p CROSS JOIN LATERAL evidence.chladivo_konce(p) k
        WHERE p.chladivovy_okruh_id=okruh
    )
    UPDATE evidence.chladivove_potrubi p SET start_node_id=k.a,end_node_id=k.b
    FROM ends k WHERE p.fid=k.fid AND (p.start_node_id,p.end_node_id) IS DISTINCT FROM (k.a,k.b);

    WITH result AS MATERIALIZED (SELECT * FROM evidence.chladivo_vysledky(okruh)),
    devices AS (
        UPDATE evidence."KLIMATIZACE" k SET bez_chladu=r.bez FROM result r
        WHERE r.druh IN ('source','indoor','unknown') AND r.id=k.fid AND k.bez_chladu IS DISTINCT FROM r.bez
    ), ventilation AS (
        UPDATE evidence."VZT" v SET bez_chladu=r.bez FROM result r
        WHERE r.druh='vzt' AND r.id=v.fid AND v.bez_chladu IS DISTINCT FROM r.bez
    ), pipes AS (
        UPDATE evidence.chladivove_potrubi p SET bez_chladu=r.bez,vetev=r.vetev,smer=r.smer FROM result r
        WHERE r.druh='pipe' AND p.edge_id=r.id AND (p.bez_chladu,p.vetev,p.smer) IS DISTINCT FROM (r.bez,r.vetev,r.smer)
    )
    UPDATE evidence."CHLADIVOVE_OKRUHY" o SET bez_chladu=r.bez FROM result r
    WHERE r.druh='circuit' AND o.chladivovy_okruh_id=okruh;
    PERFORM set_config('evidence.prepocet_chladiva',coalesce(prior,''),true);
END
$$;

CREATE FUNCTION evidence.trg_chladivo_odvozene() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    IF current_setting('evidence.prepocet_chladiva',true)='1' THEN RETURN NEW; END IF;
    IF TG_OP='INSERT' OR NEW.chladivovy_okruh_id IS NULL THEN NEW.bez_chladu:=NULL;
    ELSE NEW.bez_chladu:=OLD.bez_chladu; END IF;
    IF TG_TABLE_NAME='chladivove_potrubi' THEN
        SELECT a,b INTO NEW.start_node_id,NEW.end_node_id FROM evidence.chladivo_konce(NEW);
        IF TG_OP='INSERT' THEN NEW.vetev:=NULL; NEW.smer:=NULL;
        ELSE NEW.vetev:=OLD.vetev; NEW.smer:=OLD.smer; END IF;
    END IF;
    RETURN NEW;
END
$$;

-- Transition relations let a bulk edit recalculate each affected circuit once,
-- including the former circuit after reassignment. Compare only network inputs.
CREATE FUNCTION evidence.trg_chladivo_prepocet() RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE
    projection text;
    changes text;
    okruh text;
BEGIN
    IF current_setting('evidence.prepocet_chladiva',true)='1' THEN RETURN NULL; END IF;
    IF TG_OP='UPDATE' THEN
        projection := 'fid,chladivovy_okruh_id,' || TG_ARGV[0];
        changes := format('(SELECT %1$s FROM puvodni EXCEPT SELECT %1$s FROM nove)
                      UNION ALL (SELECT %1$s FROM nove EXCEPT SELECT %1$s FROM puvodni)',projection);
    ELSIF TG_OP='INSERT' THEN changes := 'SELECT chladivovy_okruh_id FROM nove';
    ELSE changes := 'SELECT chladivovy_okruh_id FROM puvodni'; END IF;
    FOR okruh IN EXECUTE 'SELECT DISTINCT chladivovy_okruh_id FROM ('||changes||
        ') x WHERE chladivovy_okruh_id IS NOT NULL ORDER BY 1'
    LOOP
        PERFORM evidence.prepocet_chladiva(okruh);
    END LOOP;
    RETURN NULL;
END
$$;

DO $triggers$
DECLARE t record;
BEGIN
    FOR t IN SELECT * FROM (VALUES
        ('chladivove_potrubi','edge_id,postgis.ST_AsEWKB(geom),budova,patro,otevreno'),
        ('chladivove_uzly','node_id,postgis.ST_AsEWKB(geom),budova,patro,otevreno'),
        ('KLIMATIZACE','druh,node_id_privod_chladivo,node_id_zpatecka_chladivo,mimo_provoz'),
        ('VZT','node_id_privod_chladivo,node_id_zpatecka_chladivo')
    ) v(rel,inputs) LOOP
        EXECUTE format('CREATE TRIGGER chladivo_insert AFTER INSERT ON evidence.%I REFERENCING NEW TABLE AS nove
            FOR EACH STATEMENT EXECUTE FUNCTION evidence.trg_chladivo_prepocet()',t.rel);
        EXECUTE format('CREATE TRIGGER chladivo_delete AFTER DELETE ON evidence.%I REFERENCING OLD TABLE AS puvodni
            FOR EACH STATEMENT EXECUTE FUNCTION evidence.trg_chladivo_prepocet()',t.rel);
        EXECUTE format('CREATE TRIGGER chladivo_update AFTER UPDATE ON evidence.%I REFERENCING OLD TABLE AS puvodni NEW TABLE AS nove
            FOR EACH STATEMENT EXECUTE FUNCTION evidence.trg_chladivo_prepocet(%L)',t.rel,t.inputs);
    END LOOP;
END
$triggers$;
CREATE TRIGGER chladivo_odvozene BEFORE INSERT OR UPDATE ON evidence.chladivove_potrubi
    FOR EACH ROW EXECUTE FUNCTION evidence.trg_chladivo_odvozene();
CREATE TRIGGER chladivo_odvozene BEFORE INSERT OR UPDATE ON evidence."VZT"
    FOR EACH ROW EXECUTE FUNCTION evidence.trg_chladivo_odvozene();
CREATE TRIGGER chladivo_odvozene BEFORE INSERT OR UPDATE ON evidence."KLIMATIZACE"
    FOR EACH ROW EXECUTE FUNCTION evidence.trg_chladivo_odvozene();
CREATE TRIGGER chladivo_odvozene BEFORE INSERT OR UPDATE ON evidence."CHLADIVOVE_OKRUHY"
    FOR EACH ROW EXECUTE FUNCTION evidence.trg_chladivo_odvozene();

SELECT evidence.prepocet_chladiva(chladivovy_okruh_id) FROM evidence."CHLADIVOVE_OKRUHY" ORDER BY chladivovy_okruh_id;
COMMIT;

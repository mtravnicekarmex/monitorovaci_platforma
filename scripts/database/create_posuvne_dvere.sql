BEGIN;
SET LOCAL lock_timeout = '3s';
SET LOCAL statement_timeout = '30s';
SET LOCAL search_path = pg_catalog;

CREATE TABLE evidence."POSUVNÉ DVEŘE" (
    LIKE evidence."SEKČNÍ VRATA" INCLUDING ALL,
    CONSTRAINT posuvne_dvere_mistnost_id_fkey
        FOREIGN KEY (mistnost_id) REFERENCES evidence."MÍSTNOSTI" (mistnost_id)
);

-- LIKE copies the fid default, including its reference to the source sequence.
CREATE SEQUENCE evidence.posuvne_dvere_fid_seq AS bigint
    OWNED BY evidence."POSUVNÉ DVEŘE".fid;
ALTER TABLE evidence."POSUVNÉ DVEŘE"
    ALTER COLUMN fid SET DEFAULT nextval('evidence.posuvne_dvere_fid_seq'::regclass);

COMMIT;

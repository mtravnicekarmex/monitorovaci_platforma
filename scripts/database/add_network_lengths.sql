BEGIN;
SET LOCAL lock_timeout = '3s';
SET LOCAL statement_timeout = '30s';

ALTER TABLE evidence.vodovodni_potrubi
    ADD COLUMN delka double precision GENERATED ALWAYS AS
    (postgis.st_length(postgis.st_transform(geom, 4326)::postgis.geography)) STORED;
COMMENT ON COLUMN evidence.vodovodni_potrubi.delka IS 'Délka úseku v metrech (2D, elipsoid WGS 84).';

ALTER TABLE evidence.plynovodni_potrubi
    ADD COLUMN delka double precision GENERATED ALWAYS AS
    (postgis.st_length(postgis.st_transform(geom, 4326)::postgis.geography)) STORED;
COMMENT ON COLUMN evidence.plynovodni_potrubi.delka IS 'Délka úseku v metrech (2D, elipsoid WGS 84).';

ALTER TABLE evidence.topeni_potrubi
    ADD COLUMN delka double precision GENERATED ALWAYS AS
    (postgis.st_length(postgis.st_transform(geom, 4326)::postgis.geography)) STORED;
COMMENT ON COLUMN evidence.topeni_potrubi.delka IS 'Délka úseku v metrech (2D, elipsoid WGS 84).';

ALTER TABLE evidence.vzt_rozvody
    ADD COLUMN delka double precision GENERATED ALWAYS AS
    (postgis.st_length(postgis.st_transform(geometry, 4326)::postgis.geography)) STORED;
COMMENT ON COLUMN evidence.vzt_rozvody.delka IS 'Délka úseku v metrech (2D, elipsoid WGS 84).';

COMMIT;

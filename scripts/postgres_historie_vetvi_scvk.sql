CREATE SCHEMA IF NOT EXISTS monitoring;

CREATE TABLE IF NOT EXISTS monitoring.historie_vetvi_scvk (
    id bigserial PRIMARY KEY,
    branch_key varchar(20) NOT NULL,
    branch_title varchar(100) NOT NULL,
    identifikace varchar(250) NOT NULL,
    valid_from timestamp without time zone NOT NULL,
    valid_to_exclusive timestamp without time zone NULL,
    source_valid_to_inclusive timestamp without time zone NULL,
    position integer NOT NULL,
    source varchar(80) NOT NULL,
    source_table varchar(120) NULL,
    source_row_id bigint NULL,
    source_node_id bigint NULL,
    source_interval_index integer NULL,
    source_fingerprint varchar(64) NOT NULL,
    created_at timestamp with time zone NOT NULL DEFAULT now(),
    created_by text NOT NULL DEFAULT current_user,
    note text NULL,
    CONSTRAINT ck_historie_vetvi_scvk_branch_key
        CHECK (branch_key IN ('SCVK_HE', 'SCVK_DV', 'SCVK_DP', 'SCVK_GR')),
    CONSTRAINT ck_historie_vetvi_scvk_valid_range
        CHECK (valid_to_exclusive IS NULL OR valid_to_exclusive > valid_from),
    CONSTRAINT ck_historie_vetvi_scvk_position_positive
        CHECK (position > 0),
    CONSTRAINT ck_historie_vetvi_scvk_source_not_blank
        CHECK (btrim(source) <> ''),
    CONSTRAINT ck_historie_vetvi_scvk_identifikace_not_blank
        CHECK (btrim(identifikace) <> '')
);

CREATE UNIQUE INDEX IF NOT EXISTS ux_historie_vetvi_scvk_source_fingerprint
    ON monitoring.historie_vetvi_scvk (source, source_fingerprint);

CREATE INDEX IF NOT EXISTS ix_historie_vetvi_scvk_lookup
    ON monitoring.historie_vetvi_scvk (branch_key, valid_from, valid_to_exclusive, position);

CREATE INDEX IF NOT EXISTS ix_historie_vetvi_scvk_meter_lookup
    ON monitoring.historie_vetvi_scvk (identifikace, valid_from, valid_to_exclusive);

CREATE INDEX IF NOT EXISTS ix_historie_vetvi_scvk_current
    ON monitoring.historie_vetvi_scvk (branch_key, identifikace, position)
    WHERE valid_to_exclusive IS NULL;

COMMENT ON TABLE monitoring.historie_vetvi_scvk IS
    'SCVK branch membership history migrated from historie_vetve.py and prepared for future vodovodni_uzly trigger maintenance.';

COMMENT ON COLUMN monitoring.historie_vetvi_scvk.valid_to_exclusive IS
    'Exclusive validity end. NULL means current/open interval for future trigger-maintained rows.';

COMMENT ON COLUMN monitoring.historie_vetvi_scvk.source_valid_to_inclusive IS
    'Original inclusive Python interval end retained for audit of historie_vetve.py migrations.';

COMMENT ON COLUMN monitoring.historie_vetvi_scvk.position IS
    'Original order of identifikace inside the branch membership list for deterministic report rendering.';

COMMENT ON COLUMN monitoring.historie_vetvi_scvk.source_node_id IS
    'Future trigger source node_id from evidence.vodovodni_uzly. Historical Python migration rows may leave it NULL.';

BEGIN;
SET LOCAL lock_timeout = '3s';

CREATE TRIGGER trg_recompute_topeni_from_vzt
AFTER INSERT OR DELETE OR UPDATE OF node_id_privod, node_id_zpatecka
ON evidence."VZT"
FOR EACH STATEMENT
EXECUTE FUNCTION evidence.trg_recompute_topeni_network();

COMMIT;

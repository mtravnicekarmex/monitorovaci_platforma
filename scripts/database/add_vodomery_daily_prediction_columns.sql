-- Apply only after a verified database backup. Existing rows remain NULL.
-- The daily report writes these values from the historical branch composition.
BEGIN;
SET LOCAL lock_timeout = '2s';
SET LOCAL statement_timeout = '15s';
ALTER TABLE monitoring.vodomery_daily_limit_evaluations
    ADD COLUMN predicted_areal_consumption numeric(12,3),
    ADD COLUMN actual_areal_consumption numeric(12,3),
    ADD COLUMN prediction_absolute_error_percent numeric(12,3),
    ADD CONSTRAINT vodomery_daily_prediction_values_check CHECK (
        (predicted_areal_consumption IS NULL OR predicted_areal_consumption >= 0)
        AND (actual_areal_consumption IS NULL OR actual_areal_consumption >= 0)
        AND (prediction_absolute_error_percent IS NULL OR (
            predicted_areal_consumption IS NOT NULL
            AND actual_areal_consumption > 0
            AND prediction_absolute_error_percent >= 0
        ))
    );
COMMIT;

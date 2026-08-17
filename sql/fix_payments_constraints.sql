-- Remove payment amount constraints from the existing Payments table.
-- These constraints were too restrictive because TLC data can contain
-- negative amounts for certain payment types such as disputes/adjustments.

ALTER TABLE Payments
    DROP CONSTRAINT IF EXISTS payments_fare_amount_check;

ALTER TABLE Payments
    DROP CONSTRAINT IF EXISTS payments_extra_check;

ALTER TABLE Payments
    DROP CONSTRAINT IF EXISTS payments_mta_tax_check;

ALTER TABLE Payments
    DROP CONSTRAINT IF EXISTS payments_tip_amount_check;

ALTER TABLE Payments
    DROP CONSTRAINT IF EXISTS payments_tolls_amount_check;

ALTER TABLE Payments
    DROP CONSTRAINT IF EXISTS payments_improvement_surcharge_check;

ALTER TABLE Payments
    DROP CONSTRAINT IF EXISTS payments_total_amount_check;

ALTER TABLE Payments
    DROP CONSTRAINT IF EXISTS payments_cbd_congestion_fee_check;

INSERT INTO Payment_Methods (
    payment_type_id,
    method_name
)
VALUES
    (0, 'Flex Fare'),
    (6, 'Voided Trip')
ON CONFLICT (payment_type_id) DO NOTHING;

ALTER TABLE Payments
ADD CONSTRAINT uq_payments_ride UNIQUE (ride_id);
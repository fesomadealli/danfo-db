SELECT COUNT(*) AS ride_count
FROM Rides;

SELECT COUNT(*) AS payment_count
FROM Payments;

SELECT COUNT(*) AS vendor_count
FROM Vendors;

SELECT COUNT(*) AS payment_method_count
FROM Payment_Methods;

SELECT COUNT(*) AS location_count
FROM Locations;

SELECT
    ride_id,
    COUNT(*) AS payment_records
FROM Payments
GROUP BY ride_id
HAVING COUNT(*) > 1
ORDER BY payment_records DESC
LIMIT 20;

SELECT
    COUNT(*) AS total_payments,
    COUNT(DISTINCT ride_id) AS unique_rides,
    COUNT(*) - COUNT(DISTINCT ride_id) AS duplicate_rows
FROM Payments;

SELECT
    payment_records,
    COUNT(*) AS number_of_rides
FROM (
    SELECT
        ride_id,
        COUNT(*) AS payment_records
    FROM Payments
    GROUP BY ride_id
) AS payment_counts
GROUP BY payment_records
ORDER BY payment_records;

SELECT
    payment_id,
    ride_id,
    payment_type,
    fare_amount,
    extra,
    mta_tax,
    tip_amount,
    tolls_amount,
    improvement_surcharge,
    total_amount,
    cbd_congestion_fee
FROM Payments
WHERE ride_id = 1
ORDER BY payment_id;

SELECT
    payment_id,
    ride_id
FROM (
    SELECT
        payment_id,
        ride_id,
        ROW_NUMBER() OVER (
            PARTITION BY ride_id
            ORDER BY payment_id
        ) AS rn
    FROM Payments
) AS ranked_payments
WHERE rn > 1
ORDER BY ride_id, payment_id
LIMIT 100;

BEGIN;

DELETE FROM Payments
WHERE payment_id IN (
    SELECT payment_id
    FROM (
        SELECT
            payment_id,
            ROW_NUMBER() OVER (
                PARTITION BY ride_id
                ORDER BY payment_id
            ) AS rn
        FROM Payments
    ) AS ranked_payments
    WHERE rn > 1
);

BEGIN;

DELETE FROM Payments
WHERE payment_id IN (
    SELECT payment_id
    FROM (
        SELECT
            payment_id,
            ROW_NUMBER() OVER (
                PARTITION BY ride_id
                ORDER BY payment_id
            ) AS rn
        FROM Payments
    ) AS ranked_payments
    WHERE rn > 1
);

COMMIT;
------------------------------

SELECT
    COUNT(*) AS total_payments,
    COUNT(DISTINCT ride_id) AS unique_rides
FROM Payments;

SELECT
    ride_id,
    COUNT(*) AS payment_records
FROM Payments
GROUP BY ride_id
HAVING COUNT(*) > 1
ORDER BY payment_records DESC
LIMIT 20;
------------------
SELECT
    COUNT(*) AS total_payments,
    COUNT(*) FILTER (
        WHERE payment_id = ride_id
    ) AS matching_ids,
    COUNT(*) FILTER (
        WHERE payment_id <> ride_id
    ) AS non_matching_ids
FROM Payments;

SELECT
    COUNT(*) AS ride_count,
    MIN(ride_id) AS min_ride_id,
    MAX(ride_id) AS max_ride_id
FROM Rides;
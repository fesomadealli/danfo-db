
-- =====================================================
-- PERFORMANCE BASELINE
-- Run BEFORE creating indexes
-- =====================================================


-- Filter by vendor
EXPLAIN
SELECT
    ride_id,
    vendor_id,
    trip_distance
FROM Rides
WHERE vendor_id = 2;


EXPLAIN ANALYZE
SELECT
    ride_id,
    vendor_id,
    trip_distance
FROM Rides
WHERE vendor_id = 2;


-- 3. Filter by pickup date
EXPLAIN
SELECT
    ride_id,
    pickup_datetime,
    dropoff_datetime,
    trip_distance
FROM Rides
WHERE pickup_datetime >= '2026-01-01'
  AND pickup_datetime < '2026-02-01';


EXPLAIN ANALYZE
SELECT
    ride_id,
    pickup_datetime,
    dropoff_datetime,
    trip_distance
FROM Rides
WHERE pickup_datetime >= '2026-01-01'
  AND pickup_datetime < '2026-02-01';


-- Aggregation
EXPLAIN
SELECT
    vendor_id,
    COUNT(*) AS total_rides,
    AVG(trip_distance) AS average_distance
FROM Rides
GROUP BY vendor_id;


EXPLAIN ANALYZE
SELECT
    vendor_id,
    COUNT(*) AS total_rides,
    AVG(trip_distance) AS average_distance
FROM Rides
GROUP BY vendor_id;


-- CTE
EXPLAIN ANALYZE
WITH daily_rides AS (
    SELECT
        DATE(pickup_datetime) AS ride_date,
        vendor_id,
        COUNT(*) AS total_rides,
        AVG(trip_distance) AS average_distance
    FROM Rides
    GROUP BY
        DATE(pickup_datetime),
        vendor_id
)
SELECT
    ride_date,
    vendor_id,
    total_rides,
    average_distance
FROM daily_rides
WHERE total_rides > 1000
ORDER BY
    ride_date,
    total_rides DESC;


-- Window function
EXPLAIN ANALYZE
SELECT
    ride_id,
    vendor_id,
    pickup_datetime,
    trip_distance,
    RANK() OVER (
        PARTITION BY vendor_id
        ORDER BY trip_distance DESC
    ) AS distance_rank
FROM Rides;
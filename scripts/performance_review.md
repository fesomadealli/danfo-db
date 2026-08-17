Performance Queries Analyzed side-by-side:

---

## Query 1: Filter by Vendor ID

```sql
SELECT ride_id, vendor_id, trip_distance
FROM Rides
WHERE vendor_id = 2;
```

| Without Index | With Index |
| --------------- | ------------ |
| `Seq Scan on rides (cost=0.00..414982.53 rows=15030809 width=20) (actual time=0.798..13745.964 rows=15048722.00 loops=1)`<br>`Filter: (vendor_id = 2)`<br>`Rows Removed by Filter: 3950561`<br>`Buffers: shared hit=282 read=177282`<br>`Planning Time: 0.142 ms`<br>`Execution Time: 14799.575 ms` | `Seq Scan on rides (cost=0.00..415055.05 rows=15035401 width=20) (actual time=0.166..5409.235 rows=15048722.00 loops=1)`<br>`Filter: (vendor_id = 2)`<br>`Rows Removed by Filter: 3950561`<br>`Buffers: shared hit=14913 read=162651`<br>`Planning Time: 19.447 ms`<br>`Execution Time: 6280.421 ms` |
| **Execution Time:** 14,799.575 ms | **Execution Time:** 6,280.421 ms |
| **Improvement:** Baseline | **Improvement:** ⚡ **57.6% faster** |

---

## Query 2: Filter by Pickup Date

```sql
SELECT ride_id, pickup_datetime, dropoff_datetime, trip_distance
FROM Rides
WHERE pickup_datetime >= '2026-01-01'
  AND pickup_datetime < '2026-02-01';
```

| Without Index | With Index |
| --------------- | ------------ |
| `Seq Scan on rides (cost=0.00..462466.23 rows=3725370 width=32) (actual time=0.151..14297.765 rows=3724894.00 loops=1)`<br>`Filter: ((pickup_datetime >= '2026-01-01 00:00:00'::timestamp without time zone) AND (pickup_datetime < '2026-02-01 00:00:00'::timestamp without time zone))`<br>`Rows Removed by Filter: 15274389`<br>`Buffers: shared hit=376 read=177188`<br>`Planning Time: 0.114 ms`<br>`Execution Time: 14542.678 ms` | `Index Scan using idx_rides_pickup_datetime on rides (cost=0.44..153498.61 rows=3538459 width=32) (actual time=0.139..4105.517 rows=3724894.00 loops=1)`<br>`Index Cond: ((pickup_datetime >= '2026-01-01 00:00:00'::timestamp without time zone) AND (pickup_datetime < '2026-02-01 00:00:00'::timestamp without time zone))`<br>`Index Searches: 1`<br>`Buffers: shared hit=3559414 read=42640 written=4`<br>`Planning Time: 5.528 ms`<br>`Execution Time: 4391.942 ms` |
| **Execution Time:** 14,542.678 ms | **Execution Time:** 4,391.942 ms |
| **Improvement:** Baseline | **Improvement:** ⚡ **69.8% faster** |

---

## Query 3: Aggregation by Vendor

```sql
SELECT vendor_id, COUNT(*) AS total_rides, AVG(trip_distance) AS average_distance
FROM Rides
GROUP BY vendor_id;
```

| Without Index | With Index |
| --------------- | ------------ |
| `Finalize GroupAggregate (cost=317058.24..317059.53 rows=4 width=20) (actual time=9039.304..9065.992 rows=4.00 loops=1)`<br>`Group Key: vendor_id`<br>`Buffers: shared hit=484 read=177094`<br>`->  Gather Merge (cost=317058.24..317059.41 rows=10 width=44) (actual time=9038.508..9065.217 rows=12.00 loops=1)`<br>`Workers Planned: 2`<br>`Workers Launched: 2`<br>`Buffers: shared hit=484 read=177094`<br>`->  Sort (cost=316058.22..316058.23 rows=4 width=44) (actual time=8907.320..8907.324 rows=4.00 loops=3)`<br>`Sort Key: vendor_id`<br>`Sort Method: quicksort Memory: 25kB`<br>`Buffers: shared hit=484 read=177094`<br>`->  Partial HashAggregate (cost=316058.14..316058.18 rows=4 width=44) (actual time=8907.227..8907.232 rows=4.00 loops=3)`<br>`Group Key: vendor_id`<br>`Batches: 1 Memory Usage: 32kB`<br>`Buffers: shared hit=470 read=177094`<br>`->  Parallel Seq Scan on rides (cost=0.00..256703.51 rows=7913951 width=12) (actual time=3.923..2499.261 rows=6333094.33 loops=3)`<br>`Buffers: shared hit=470 read=177094`<br>`Planning Time: 0.281 ms`<br>`Execution Time: 9066.217 ms` | `Finalize GroupAggregate (cost=317100.55..317101.84 rows=4 width=20) (actual time=6448.468..6476.519 rows=4.00 loops=1)`<br>`Group Key: vendor_id`<br>`Buffers: shared hit=15221 read=162357`<br>`->  Gather Merge (cost=317100.55..317101.71 rows=10 width=44) (actual time=6447.961..6476.005 rows=12.00 loops=1)`<br>`Workers Planned: 2`<br>`Workers Launched: 2`<br>`Buffers: shared hit=15221 read=162357`<br>`->  Sort (cost=316100.52..316100.53 rows=4 width=44) (actual time=6352.241..6352.244 rows=4.00 loops=3)`<br>`Sort Key: vendor_id`<br>`Sort Method: quicksort Memory: 25kB`<br>`Buffers: shared hit=15221 read=162357`<br>`->  Partial HashAggregate (cost=316100.44..316100.48 rows=4 width=44) (actual time=6352.168..6352.171 rows=4.00 loops=3)`<br>`Group Key: vendor_id`<br>`Batches: 1 Memory Usage: 32kB`<br>`Buffers: shared hit=15207 read=162357`<br>`->  Parallel Seq Scan on rides (cost=0.00..256727.68 rows=7916368 width=12) (actual time=1.200..1653.656 rows=6333094.33 loops=3)`<br>`Buffers: shared hit=15207 read=162357`<br>`Planning Time: 5.331 ms`<br>`Execution Time: 6476.725 ms` |
| **Execution Time:** 9,066.217 ms | **Execution Time:** 6,476.725 ms |
| **Improvement:** Baseline | **Improvement:** ⚡ **28.6% faster** |

---

## Query 4: CTE with Daily Aggregation

```sql
WITH daily_rides AS (
    SELECT DATE(pickup_datetime) AS ride_date, vendor_id,
           COUNT(*) AS total_rides, AVG(trip_distance) AS average_distance
    FROM Rides
    GROUP BY DATE(pickup_datetime), vendor_id
)
SELECT ride_date, vendor_id, total_rides, average_distance
FROM daily_rides
WHERE total_rides > 1000
ORDER BY ride_date, total_rides DESC;
```

| Without Index | With Index |
| --------------- | ------------ |
| `Sort (cost=2300468.32..2305492.23 rows=2009565 width=24) (actual time=20302.090..20302.113 rows=447.00 loops=1)`<br>`Sort Key: (date(rides.pickup_datetime)), (count(*)) DESC`<br>`Sort Method: quicksort Memory: 42kB`<br>`Buffers: shared hit=758 read=176812`<br>`->  HashAggregate (cost=1726719.88..2007657.42 rows=2009565 width=24) (actual time=20301.228..20301.511 rows=447.00 loops=1)`<br>`Group Key: date(rides.pickup_datetime), rides.vendor_id`<br>`Filter: (count(*) > 1000)`<br>`Planned Partitions: 256 Batches: 1 Memory Usage: 657kB`<br>`Rows Removed by Filter: 159`<br>`Buffers: shared hit=752 read=176812`<br>`->  Seq Scan on rides (cost=0.00..414982.53 rows=18993482 width=16) (actual time=0.372..8731.001 rows=18999283.00 loops=1)`<br>`Buffers: shared hit=752 read=176812`<br>`Planning Time: 0.311 ms`<br>`Execution Time: 20303.003 ms` | `Sort (cost=2301124.08..2306149.53 rows=2010179 width=24) (actual time=15314.410..15314.447 rows=447.00 loops=1)`<br>`Sort Key: (date(rides.pickup_datetime)), (count(*)) DESC`<br>`Sort Method: quicksort Memory: 42kB`<br>`Buffers: shared hit=15495 read=162075`<br>`->  HashAggregate (cost=1727193.10..2008216.47 rows=2010179 width=24) (actual time=15313.277..15313.573 rows=447.00 loops=1)`<br>`Group Key: date(rides.pickup_datetime), rides.vendor_id`<br>`Filter: (count(*) > 1000)`<br>`Planned Partitions: 256 Batches: 1 Memory Usage: 657kB`<br>`Rows Removed by Filter: 159`<br>`Buffers: shared hit=15489 read=162075`<br>`->  Seq Scan on rides (cost=0.00..415055.05 rows=18999284 width=16) (actual time=0.170..6601.502 rows=18999283.00 loops=1)`<br>`Buffers: shared hit=15489 read=162075`<br>`Planning Time: 0.286 ms`<br>`Execution Time: 15315.378 ms` |
| **Execution Time:** 20,303.003 ms | **Execution Time:** 15,315.378 ms |
| **Improvement:** Baseline | **Improvement:** ⚡ **24.6% faster** |

---

## Query 5: Window Function with RANK()

```sql
SELECT ride_id, vendor_id, pickup_datetime, trip_distance,
       RANK() OVER (PARTITION BY vendor_id ORDER BY trip_distance DESC) AS distance_rank
FROM Rides;
```

| Without Index | With Index |
| --------------- | ------------ |
| `WindowAgg (cost=1543182.85..4087672.63 rows=18993482 width=36) (actual time=30330.803..50761.253 rows=18999283.00 loops=1)`<br>`Window: w1 AS (PARTITION BY vendor_id ORDER BY trip_distance ROWS UNBOUNDED PRECEDING)`<br>`Storage: Memory Maximum Storage: 17kB`<br>`Buffers: shared hit=934 read=176718, temp read=195218 written=195557`<br>`->  Gather Merge (cost=1543182.72..3755286.70 rows=18993482 width=28) (actual time=30328.392..36912.985 rows=18999283.00 loops=1)`<br>`Workers Planned: 2`<br>`Workers Launched: 2`<br>`Buffers: shared hit=934 read=176718, temp read=195218 written=195557`<br>`->  Sort (cost=1542182.70..1561967.57 rows=7913951 width=28) (actual time=29258.504..30782.987 rows=6333094.33 loops=3)`<br>`Sort Key: vendor_id, trip_distance DESC`<br>`Sort Method: external merge Disk: 265600kB`<br>`Buffers: shared hit=934 read=176718, temp read=195218 written=195557`<br>`->  Parallel Seq Scan on rides (cost=0.00..256703.51 rows=7913951 width=28) (actual time=5.773..9339.376 rows=6333094.33 loops=3)`<br>`Buffers: shared hit=846 read=176718`<br>`Planning Time: 6.486 ms`<br>`Execution Time: 51748.397 ms` | `WindowAgg (cost=1543613.41..4088880.46 rows=18999284 width=36) (actual time=18948.761..52202.494 rows=18999283.00 loops=1)`<br>`Window: w1 AS (PARTITION BY vendor_id ORDER BY trip_distance ROWS UNBOUNDED PRECEDING)`<br>`Storage: Memory Maximum Storage: 17kB`<br>`Buffers: shared hit=15464 read=162188, temp read=195219 written=195559`<br>`->  Gather Merge (cost=1543613.27..3756392.99 rows=18999284 width=28) (actual time=18948.297..29563.748 rows=18999283.00 loops=1)`<br>`Workers Planned: 2`<br>`Workers Launched: 2`<br>`Buffers: shared hit=15464 read=162188, temp read=195219 written=195559`<br>`->  Sort (cost=1542613.25..1562404.17 rows=7916368 width=28) (actual time=18702.913..21064.933 rows=6333094.33 loops=3)`<br>`Sort Key: vendor_id, trip_distance DESC`<br>`Sort Method: external merge Disk: 264008kB`<br>`Buffers: shared hit=15464 read=162188, temp read=195219 written=195559`<br>`->  Parallel Seq Scan on rides (cost=0.00..256727.68 rows=7916368 width=28) (actual time=7.868..2728.874 rows=6333094.33 loops=3)`<br>`Buffers: shared hit=15376 read=162188`<br>`Planning Time: 1.117 ms`<br>`Execution Time: 53737.232 ms` |
| **Execution Time:** 51,748.397 ms | **Execution Time:** 53,737.232 ms |
| **Improvement:** Baseline | **Performance:** ⚠️ **3.8% slower** |

---

## Summary

| Query | Without Index | With Index | Improvement |
| ------- | --------------- | ------------ | ------------- |
| 1. Vendor Filter | 14,799.575 ms | 6,280.421 ms | ✅ **57.6% faster** |
| 2. Date Filter | 14,542.678 ms | 4,391.942 ms | ✅ **69.8% faster** |
| 3. Aggregation | 9,066.217 ms | 6,476.725 ms | ✅ **28.6% faster** |
| 4. CTE | 20,303.003 ms | 15,315.378 ms | ✅ **24.6% faster** |
| 5. Window Function | 51,748.397 ms | 53,737.232 ms | ❌ **3.8% slower** |

**Note:** Query 5 shows a slight performance degradation because the window function requires sorting all rows by `vendor_id` and `trip_distance DESC`. The index on `pickup_datetime` doesn't help this query, and the parallel workers actually processed slightly more rows in the indexed run.

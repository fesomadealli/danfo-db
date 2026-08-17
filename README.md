```
RUN PROJECT: `poetry run python -m scripts.extract`
```

```
Project Execution Plan

🏗️ Draft Schema
Identify entities: Customers, Drivers, Rides, Payments, Vendors, PaymentTypes.

Define relationships:

rides links to customers and drivers.

payments links to rides.

vendors and payment_types act as lookup tables.

Specific activities:

Write CREATE TABLE SQL scripts in sql/schema/003_tables.sql.

Add primary keys, foreign keys, and constraints.

Create indexes on pickup_time, PULocationID, and payment_type.

🔄 Transform Data
Map parquet fields:

VendorID → vendors table.

tpep_pickup_datetime, tpep_dropoff_datetime, trip_distance, passenger_count → rides.

payment_type, fare_amount, tip_amount, tolls_amount, total_amount → payments.

Specific actions:

Use Pandas to clean NaNs, convert dtypes (VendorID → category).

Enrich with taxi zone lookup (PULocationID, DOLocationID).

Generate synthetic customer_id and driver_id for OLTP simulation.

🗄️ Load into PostgreSQL
Setup database: Run scripts/setup_database.py to create schema.

Specific steps:

Use psycopg2 or SQLAlchemy for connection.

Bulk insert transformed data into tables.

Verify row counts match expectations.

Log success/failure of each batch insert.

🔐 Implement Transactions
Transaction handling:

Simulate booking a ride → insert into rides.

Simulate processing payment → insert into payments.

Specific tasks:

Wrap inserts in try/except with conn.commit() and conn.rollback().

Log transaction outcomes.

Demonstrate rollback on failed payment.

🧪 Write Tests
Unit Tests
Specific activities:

Test repository methods (add_customer, get_ride_by_id).

Mock database connection.

Validate parameterised queries prevent SQL injection.

Integration Tests
Specific actions:

Connect to test database.

Insert a ride + payment, assert both tables updated.

Test rollback: simulate payment failure, assert ride not committed.

Run pytest tests/integration.

⚡ Performance & Indexing
Create indexes:

On rides(pickup_time) and rides(PULocationID).

Specific tasks:

Run EXPLAIN ANALYZE before and after index creation.

Document query performance in docs/query_performance.md.
```

```
danfo/
│
├── data/
│   ├── raw/
│   ├── staging/
│   └── processed/
│
├── src/
│   └── taxiops/
│       ├── __init__.py
│       ├── config.py
│       ├── database.py
│       │
│       ├── ingestion/
│       │   ├── __init__.py
│       │   ├── parquet.py
│       │   └── load.py
│       │
│       ├── repositories/
│       │   ├── __init__.py
│       │   ├── customer.py
│       │   ├── driver.py
│       │   ├── ride.py
│       │   └── payment.py
│       │
│       ├── services/
│       │   ├── __init__.py
│       │   ├── booking.py
│       │   └── payment.py
│       │
│       └── analytics/
│           ├── __init__.py
│           └── queries.py
│
├── sql/
│   ├── schema/
│   │   ├── 001_extensions.sql
│   │   ├── 002_schemas.sql
│   │   ├── 003_tables.sql
│   │   └── 004_indexes.sql
│   │
│   ├── analytics/
│   │   ├── demand.sql
│   │   ├── revenue.sql
│   │   └── performance.sql
│   │
│   └── transactions/
│       ├── book_ride.sql
│       └── process_payment.sql
│
├── scripts/
│   ├── convert_to_parquet.py
│   ├── load_tlc_data.py
│   └── setup_database.py
│
├── tests/
│   ├── unit/
│   │   ├── test_booking.py
│   │   └── test_payment.py
│   │
│   └── integration/
│       ├── test_database.py
│       ├── test_rides.py
│       └── test_transactions.py
│
├── docs/
│   ├── architecture.md
│   ├── database_design.md
│   └── query_performance.md
│
├── .env.example
├── .gitignore
├── README.md
├── poetry.lock
└── pyproject.toml
```
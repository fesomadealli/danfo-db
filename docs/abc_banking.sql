
-- ============================================
-- WEEK 3 DATABASE OPERATIONS 
-- Banking Transaction System

-- ============================================
CREATE DATABASE abc_banking;


-- Clean up if running the script again
DROP TABLE IF EXISTS transactions;
DROP TABLE IF EXISTS accounts;
DROP TABLE IF EXISTS customers;

-- ============================================
-- CUSTOMERS
-- ============================================

CREATE TABLE customers (
    customer_id SERIAL PRIMARY KEY,
    first_name VARCHAR(100) NOT NULL,
    last_name VARCHAR(100) NOT NULL,
    email VARCHAR(255) NOT NULL UNIQUE,
    date_of_birth DATE,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- ============================================
-- ACCOUNTS
-- ============================================

CREATE TABLE accounts (
    account_id SERIAL PRIMARY KEY,
    customer_id INT NOT NULL,
    account_number VARCHAR(20) NOT NULL UNIQUE,
    account_type VARCHAR(20) NOT NULL,
    balance NUMERIC(12, 2) NOT NULL DEFAULT 0.00,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_accounts_customer
        FOREIGN KEY (customer_id)
        REFERENCES customers(customer_id),

    CONSTRAINT chk_account_type
        CHECK (account_type IN ('Checking', 'Savings')),

    CONSTRAINT chk_balance
        CHECK (balance >= 0)
);

-- ============================================
-- TRANSACTIONS
-- ============================================

CREATE TABLE transactions (
    transaction_id SERIAL PRIMARY KEY,
    account_id INT NOT NULL,
    transaction_type VARCHAR(20) NOT NULL,
    amount NUMERIC(12, 2) NOT NULL,
    transaction_date TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    description VARCHAR(255),

    CONSTRAINT fk_transactions_account
        FOREIGN KEY (account_id)
        REFERENCES accounts(account_id),

    CONSTRAINT chk_transaction_type
        CHECK (
            transaction_type IN (
                'Deposit',
                'Withdrawal',
                'Transfer'
            )
        ),

    CONSTRAINT chk_transaction_amount
        CHECK (amount > 0)
);
INSERT INTO customers (
    first_name,
    last_name,
    email,
    date_of_birth
)
VALUES
('John', 'Smith', 'john.smith@email.com', '1990-05-15'),
('Sarah', 'Johnson', 'sarah.johnson@email.com', '1988-08-22'),
('David', 'Williams', 'david.williams@email.com', '1995-02-10'),
('Emma', 'Brown', 'emma.brown@email.com', '1992-11-30'),
('Michael', 'Taylor', 'michael.taylor@email.com', '1985-06-18');


INSERT INTO accounts (
    customer_id,
    account_number,
    account_type,
    balance
)
VALUES
(1, 'ACC10001', 'Checking', 2500.00),
(1, 'ACC10002', 'Savings', 7500.00),

(2, 'ACC10003', 'Checking', 3200.00),
(2, 'ACC10004', 'Savings', 10000.00),

(3, 'ACC10005', 'Checking', 1800.00),

(4, 'ACC10006', 'Checking', 4200.00),
(4, 'ACC10007', 'Savings', 6500.00),

(5, 'ACC10008', 'Checking', 5100.00);

INSERT INTO transactions (
    account_id,
    transaction_type,
    amount,
    transaction_date,
    description
)
VALUES

-- John - Checking
(1, 'Deposit', 1000.00, '2026-08-01 09:15:00', 'Salary payment'),
(1, 'Withdrawal', 200.00, '2026-08-02 14:30:00', 'ATM withdrawal'),
(1, 'Transfer', 500.00, '2026-08-03 10:00:00', 'Transfer to savings'),
(1, 'Withdrawal', 150.00, '2026-08-05 16:20:00', 'Utility payment'),

-- John - Savings
(2, 'Deposit', 2000.00, '2026-08-01 10:00:00', 'Savings deposit'),
(2, 'Deposit', 1000.00, '2026-08-04 11:30:00', 'Monthly savings'),

-- Sarah - Checking
(3, 'Deposit', 2500.00, '2026-08-01 08:30:00', 'Salary payment'),
(3, 'Withdrawal', 300.00, '2026-08-03 13:45:00', 'Shopping'),
(3, 'Transfer', 700.00, '2026-08-06 15:00:00', 'Rent payment'),

-- Sarah - Savings
(4, 'Deposit', 3000.00, '2026-08-02 09:45:00', 'Savings deposit'),

-- David - Checking
(5, 'Deposit', 1800.00, '2026-08-01 09:00:00', 'Salary payment'),
(5, 'Withdrawal', 250.00, '2026-08-04 17:10:00', 'Cash withdrawal'),

-- Emma - Checking
(6, 'Deposit', 3500.00, '2026-08-01 08:45:00', 'Salary payment'),
(6, 'Withdrawal', 400.00, '2026-08-03 12:00:00', 'Shopping'),

-- Emma - Savings
(7, 'Deposit', 1500.00, '2026-08-05 10:30:00', 'Savings deposit'),

-- Michael - Checking
(8, 'Deposit', 4000.00, '2026-08-01 09:30:00', 'Salary payment'),
(8, 'Transfer', 1000.00, '2026-08-06 14:00:00', 'Investment transfer');


SELECT
    c.first_name,
    c.last_name,
    a.account_number,
    a.balance
FROM customers c
JOIN accounts a
    ON c.customer_id = a.customer_id;








-- ============================================================
-- 1. TRANSACTIONS
-- ============================================================

-- Check the current balances before starting.

SELECT
    account_id,
    account_number,
    balance
FROM accounts
WHERE account_id IN (1, 2)
ORDER BY account_id;


-- ------------------------------------------------------------
-- Successful transaction
-- Transfer £500 from Account 1 to Account 2
-- ------------------------------------------------------------

BEGIN;

UPDATE accounts
SET balance = balance - 500
WHERE account_id = 1;

UPDATE accounts
SET balance = balance + 500
WHERE account_id = 2;

COMMIT;


-- Verify the transaction.

SELECT
    account_id,
    account_number,
    balance
FROM accounts
WHERE account_id IN (1, 2)
ORDER BY account_id;


-- ------------------------------------------------------------
-- Transaction with ROLLBACK
-- ------------------------------------------------------------

BEGIN;

UPDATE accounts
SET balance = balance - 1000
WHERE account_id = 1;

-- Something goes wrong.
-- Undo the transaction.

ROLLBACK;


-- Verify that the balance returned to its
-- previous state.

SELECT
    account_id,
    account_number,
    balance
FROM accounts
WHERE account_id = 1;


-- ------------------------------------------------------------
-- Transaction involving INSERT + UPDATE
-- ------------------------------------------------------------

BEGIN;

-- Record the withdrawal.

INSERT INTO transactions (
    account_id,
    transaction_type,
    amount,
    description
)
VALUES (
    1,
    'Withdrawal',
    250.00,
    'ATM withdrawal'
);

-- Update the account balance.

UPDATE accounts
SET balance = balance - 250
WHERE account_id = 1;

COMMIT;


-- Verify both operations.

SELECT *
FROM transactions
WHERE account_id = 1
ORDER BY transaction_id DESC
LIMIT 1;

SELECT
    account_id,
    account_number,
    balance
FROM accounts
WHERE account_id = 1;


-- ============================================================
-- 2. ACID PROPERTIES
-- ============================================================

-- Atomicity:
-- The following two operations are treated as one unit.

BEGIN;

UPDATE accounts
SET balance = balance - 200
WHERE account_id = 1;

UPDATE accounts
SET balance = balance + 200
WHERE account_id = 2;

COMMIT;


-- Consistency:
-- The database prevents invalid balances because
-- accounts.balance has a CHECK constraint:
--
-- CHECK (balance >= 0)


-- This should fail.

-- BEGIN;

-- UPDATE accounts
-- SET balance = -500
-- WHERE account_id = 1;

-- COMMIT;


-- Durability:
-- Once COMMIT succeeds, the change remains stored
-- even after the transaction has finished.


-- ============================================================
-- 3. TRANSACTION ISOLATION OVERVIEW
-- ============================================================

-- -------------------------
-- WINDOW 1
-- -------------------------

BEGIN;

UPDATE accounts
SET balance = balance - 300
WHERE account_id = 1;


-- -------------------------
-- WINDOW 2
-- -------------------------


SELECT
    account_id,
    account_number,
    balance
FROM accounts
WHERE account_id = 1;


-- The second transaction does not simply see
-- uncommitted changes from the first transaction
-- under PostgreSQL's normal READ COMMITTED isolation.


-- Return to WINDOW 1:

ROLLBACK;


-- Check the final balance.

SELECT
    account_id,
    account_number,
    balance
FROM accounts
WHERE account_id = 1;


-- ------------------------------------------------------------
-- Check the current isolation level
-- ------------------------------------------------------------

SHOW transaction_isolation;


-- PostgreSQL normally returns:



-- ============================================================
-- 4. INDEXES
-- ============================================================

-- First investigate a query.

EXPLAIN ANALYZE
SELECT *
FROM transactions
WHERE account_id = 1;


-- Create an index on account_id.

CREATE INDEX IF NOT EXISTS idx_transactions_account_id
ON transactions(account_id);


-- Run the query again.

EXPLAIN ANALYZE
SELECT *
FROM transactions
WHERE account_id = 1;


-- Create an index for transaction dates.

CREATE INDEX IF NOT EXISTS idx_transactions_date
ON transactions(transaction_date);


-- Query using transaction date.

EXPLAIN ANALYZE
SELECT
    transaction_id,
    account_id,
    amount,
    transaction_date
FROM transactions
WHERE transaction_date >= '2026-08-01';


-- View indexes on the transactions table.

SELECT
    indexname,
    indexdef
FROM pg_indexes
WHERE tablename = 'transactions';


-- ============================================================
-- 5. QUERY EXECUTION PLANS
-- ============================================================


EXPLAIN
SELECT *
FROM transactions
WHERE account_id = 1;


-- EXPLAIN ANALYZE:
-- Executes the query and shows actual execution information.

EXPLAIN ANALYZE
SELECT *
FROM transactions
WHERE account_id = 1;


-- Query involving filtering and sorting.

EXPLAIN ANALYZE
SELECT
    transaction_id,
    account_id,
    amount,
    transaction_date
FROM transactions
WHERE account_id = 1
ORDER BY transaction_date DESC;


-- Query involving aggregation.

EXPLAIN ANALYZE
SELECT
    account_id,
    COUNT(*) AS transaction_count,
    SUM(amount) AS total_amount
FROM transactions
GROUP BY account_id;


-- ============================================================
-- 6. QUERY OPTIMISATION FUNDAMENTALS
-- ============================================================

-- ------------------------------------------------------------
-- Avoid unnecessary SELECT *
-- ------------------------------------------------------------

-- Less specific:

SELECT *
FROM transactions;


-- Better:

SELECT
    transaction_id,
    account_id,
    amount,
    transaction_date
FROM transactions;


-- ------------------------------------------------------------
-- Filter data
-- ------------------------------------------------------------

SELECT
    transaction_id,
    account_id,
    amount
FROM transactions
WHERE amount > 500;


-- ------------------------------------------------------------
-- Filter and sort
-- ------------------------------------------------------------

SELECT
    transaction_id,
    account_id,
    amount,
    transaction_date
FROM transactions
WHERE amount > 500
ORDER BY amount DESC;


-- ------------------------------------------------------------
-- Use aggregation when individual rows aren't required
-- ------------------------------------------------------------

SELECT
    account_id,
    COUNT(*) AS transaction_count,
    SUM(amount) AS total_transaction_value,
    AVG(amount) AS average_transaction_value
FROM transactions
GROUP BY account_id
ORDER BY total_transaction_value DESC;


-- ------------------------------------------------------------
-- Compare the execution plan
-- ------------------------------------------------------------

EXPLAIN ANALYZE
SELECT
    account_id,
    COUNT(*) AS transaction_count,
    SUM(amount) AS total_transaction_value
FROM transactions
GROUP BY account_id;


-- Key lesson:
-- Don't optimise blindly.
-- Measure using EXPLAIN ANALYZE.


-- ============================================================
-- 7. DATABASE CONNECTION MANAGEMENT
-- ============================================================




SELECT
    pid,
    usename,
    datname,
    client_addr,
    state,
    query
FROM pg_stat_activity
WHERE datname = current_database();


-- Count connections to the current database.

SELECT
    COUNT(*) AS connection_count
FROM pg_stat_activity
WHERE datname = current_database();


-- Explain the production architecture:
--
-- Application
--      |
--      v
-- Connection Pool
--      |
--      +---- Connection 1
--      +---- Connection 2
--      +---- Connection 3
--      |
--      v
-- PostgreSQL
--
-- The application should avoid creating
-- unlimited database connections.


-- ============================================================
-- 8. PYTHON DATABASE DRIVERS
-- ============================================================

-- This section is demonstrated using Python.
--
-- Install:
--
-- pip install "psycopg[binary]"
--
--
-- Example:
--
-- import psycopg
--
-- connection = psycopg.connect(
--     "dbname=week3_banking "
--     "user=postgres "
--     "password=YOUR_PASSWORD "
--     "host=localhost "
--     "port=5432"
-- )
--
-- cursor = connection.cursor()
--
-- cursor.execute("""
--     SELECT
--         customer_id,
--         first_name,
--         last_name
--     FROM customers
-- """)
--
-- customers = cursor.fetchall()
--
-- for customer in customers:
--     print(customer)
--
-- cursor.close()
-- connection.close();

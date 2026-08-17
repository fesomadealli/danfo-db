import sys
import os
import psycopg2
from psycopg2 import sql

# ---------------------------------------------------------
# IMPORT DATABASE CONFIG
# ---------------------------------------------------------

sys.path.append(
    os.path.abspath(
        os.path.join(os.path.dirname(__file__), "..")
    )
)

from config.db_config import DB_CONFIG


# ---------------------------------------------------------
# DATABASE CONNECTION
# ---------------------------------------------------------

def get_connection():
    """Create and return a PostgreSQL database connection."""
    return psycopg2.connect(**DB_CONFIG)


# ---------------------------------------------------------
# 1. READ ACCOUNTS
# ---------------------------------------------------------

def get_accounts():
    """Retrieve accounts 1 and 2."""

    conn = get_connection()

    try:
        with conn.cursor() as cursor:

            cursor.execute(
                """
                SELECT
                    account_id,
                    account_number,
                    account_type,
                    balance
                FROM public.accounts
                WHERE account_id IN (%s, %s)
                ORDER BY account_id;
                """,
                (1, 2)
            )

            accounts = cursor.fetchall()

            print("\n========== ACCOUNTS ==========")

            for account in accounts:
                print(account)

    finally:
        conn.close()


# ---------------------------------------------------------
# 2. GET A SINGLE ACCOUNT
# ---------------------------------------------------------

def get_account(account_id):
    """Retrieve one account using a parameterised query."""

    conn = get_connection()

    try:
        with conn.cursor() as cursor:

            cursor.execute(
                """
                SELECT
                    account_id,
                    account_number,
                    account_type,
                    balance
                FROM public.accounts
                WHERE account_id = %s;
                """,
                (account_id,)
            )

            account = cursor.fetchone()

            print("\n========== ACCOUNT ==========")

            if account:
                print(account)
            else:
                print("Account not found.")

    finally:
        conn.close()


# ---------------------------------------------------------
# 3. GET CUSTOMER + ACCOUNT INFORMATION
# ---------------------------------------------------------

def get_customer_accounts():
    """Retrieve customers and their accounts."""

    conn = get_connection()

    try:
        with conn.cursor() as cursor:

            cursor.execute(
                """
                SELECT
                    c.customer_id,
                    c.first_name,
                    c.last_name,
                    c.email,
                    a.account_number,
                    a.account_type,
                    a.balance
                FROM public.customers AS c
                INNER JOIN public.accounts AS a
                    ON c.customer_id = a.customer_id
                ORDER BY c.customer_id;
                """
            )

            rows = cursor.fetchall()

            print("\n========== CUSTOMER ACCOUNTS ==========")

            for row in rows:
                print(row)

    finally:
        conn.close()


# ---------------------------------------------------------
# 4. GET TRANSACTION HISTORY
# ---------------------------------------------------------

def get_transactions(account_id):
    """Retrieve transactions belonging to an account."""

    conn = get_connection()

    try:
        with conn.cursor() as cursor:

            cursor.execute(
                """
                SELECT
                    transaction_id,
                    account_id,
                    transaction_type,
                    amount,
                    transaction_date,
                    description
                FROM public.transactions
                WHERE account_id = %s
                ORDER BY transaction_date DESC;
                """,
                (account_id,)
            )

            transactions = cursor.fetchall()

            print("\n========== TRANSACTIONS ==========")

            for transaction in transactions:
                print(transaction)

    finally:
        conn.close()


# ---------------------------------------------------------
# 5. ACCOUNT TRANSACTION SUMMARY
# ---------------------------------------------------------

def get_transaction_summary():
    """Calculate transaction totals per account."""

    conn = get_connection()

    try:
        with conn.cursor() as cursor:

            cursor.execute(
                """
                SELECT
                    account_id,
                    COUNT(*) AS transaction_count,
                    SUM(amount) AS total_transaction_value,
                    AVG(amount) AS average_transaction_value
                FROM public.transactions
                GROUP BY account_id
                ORDER BY total_transaction_value DESC;
                """
            )

            rows = cursor.fetchall()

            print("\n========== TRANSACTION SUMMARY ==========")

            for row in rows:
                print(row)

    finally:
        conn.close()


# ---------------------------------------------------------
# 6. INSERT A TRANSACTION
# ---------------------------------------------------------

def create_transaction(
    account_id,
    transaction_type,
    amount,
    description
):
    """Insert a new transaction."""

    conn = get_connection()

    try:
        with conn.cursor() as cursor:

            cursor.execute(
                """
                INSERT INTO public.transactions (
                    account_id,
                    transaction_type,
                    amount,
                    description
                )
                VALUES (%s, %s, %s, %s)
                RETURNING transaction_id;
                """,
                (
                    account_id,
                    transaction_type,
                    amount,
                    description
                )
            )

            transaction_id = cursor.fetchone()[0]

            conn.commit()

            print(
                f"\nTransaction created successfully. "
                f"ID: {transaction_id}"
            )

    except Exception as error:

        conn.rollback()

        print(
            f"\nTransaction creation failed: {error}"
        )

    finally:
        conn.close()


# ---------------------------------------------------------
# 7. UPDATE ACCOUNT BALANCE
# ---------------------------------------------------------

def update_balance(account_id, amount):
    """Update an account balance."""

    conn = get_connection()

    try:
        with conn.cursor() as cursor:

            cursor.execute(
                """
                UPDATE public.accounts
                SET balance = balance + %s
                WHERE account_id = %s
                RETURNING account_id, balance;
                """,
                (amount, account_id)
            )

            result = cursor.fetchone()

            conn.commit()

            if result:
                print(
                    f"\nAccount {result[0]} "
                    f"new balance: £{result[1]}"
                )
            else:
                print("Account not found.")

    except Exception as error:

        conn.rollback()

        print(
            f"\nBalance update failed: {error}"
        )

    finally:
        conn.close()


# ---------------------------------------------------------
# 8. DELETE A TRANSACTION
# ---------------------------------------------------------

def delete_transaction(transaction_id):
    """Delete a transaction."""

    conn = get_connection()

    try:
        with conn.cursor() as cursor:

            cursor.execute(
                """
                DELETE FROM public.transactions
                WHERE transaction_id = %s
                RETURNING transaction_id;
                """,
                (transaction_id,)
            )

            deleted = cursor.fetchone()

            conn.commit()

            if deleted:
                print(
                    f"\nTransaction "
                    f"{deleted[0]} deleted."
                )
            else:
                print("Transaction not found.")

    except Exception as error:

        conn.rollback()

        print(
            f"\nDelete failed: {error}"
        )

    finally:
        conn.close()


# ---------------------------------------------------------
# 9. BANK TRANSFER USING A TRANSACTION
# ---------------------------------------------------------

def transfer_money(
    from_account,
    to_account,
    amount
):
    """
    Transfer money between two accounts.

    Demonstrates:
    - BEGIN
    - UPDATE
    - INSERT
    - COMMIT
    - ROLLBACK
    """

    conn = get_connection()

    try:

        with conn.cursor() as cursor:

            # -----------------------------------------
            # Check source account balance
            # -----------------------------------------

            cursor.execute(
                """
                SELECT balance
                FROM public.accounts
                WHERE account_id = %s
                FOR UPDATE;
                """,
                (from_account,)
            )

            source = cursor.fetchone()

            if not source:
                raise ValueError(
                    "Source account does not exist."
                )

            current_balance = source[0]

            if current_balance < amount:
                raise ValueError(
                    "Insufficient funds."
                )

            # -----------------------------------------
            # Lock destination account
            # -----------------------------------------

            cursor.execute(
                """
                SELECT account_id
                FROM public.accounts
                WHERE account_id = %s
                FOR UPDATE;
                """,
                (to_account,)
            )

            destination = cursor.fetchone()

            if not destination:
                raise ValueError(
                    "Destination account does not exist."
                )

            # -----------------------------------------
            # Remove money
            # -----------------------------------------

            cursor.execute(
                """
                UPDATE public.accounts
                SET balance = balance - %s
                WHERE account_id = %s;
                """,
                (amount, from_account)
            )

            # -----------------------------------------
            # Add money
            # -----------------------------------------

            cursor.execute(
                """
                UPDATE public.accounts
                SET balance = balance + %s
                WHERE account_id = %s;
                """,
                (amount, to_account)
            )

            # -----------------------------------------
            # Record transaction
            # -----------------------------------------

            cursor.execute(
                """
                INSERT INTO public.transactions (
                    account_id,
                    transaction_type,
                    amount,
                    description
                )
                VALUES
                    (%s, 'Transfer', %s, %s),
                    (%s, 'Deposit', %s, %s);
                """,
                (
                    from_account,
                    amount,
                    f"Transfer to account {to_account}",

                    to_account,
                    amount,
                    f"Transfer from account {from_account}"
                )
            )

            # -----------------------------------------
            # Commit everything
            # -----------------------------------------

            conn.commit()

            print(
                f"\n£{amount} successfully transferred "
                f"from account {from_account} "
                f"to account {to_account}."
            )

    except Exception as error:

        conn.rollback()

        print(
            f"\nTransfer failed."
        )

        print(
            f"Reason: {error}"
        )

    finally:
        conn.close()


# ---------------------------------------------------------
# 10. ROLLBACK
# ---------------------------------------------------------

def demonstrate_rollback(account_id, amount):
    """
    Demonstrate a transaction that is deliberately
    rolled back.
    """

    conn = get_connection()

    try:

        with conn.cursor() as cursor:

            # Get original balance

            cursor.execute(
                """
                SELECT balance
                FROM public.accounts
                WHERE account_id = %s;
                """,
                (account_id,)
            )

            original_balance = cursor.fetchone()[0]

            print(
                f"\nOriginal balance: "
                f"£{original_balance}"
            )

            # Start update

            cursor.execute(
                """
                UPDATE public.accounts
                SET balance = balance + %s
                WHERE account_id = %s;
                """,
                (amount, account_id)
            )

            # Check temporary value

            cursor.execute(
                """
                SELECT balance
                FROM public.accounts
                WHERE account_id = %s;
                """,
                (account_id,)
            )

            temporary_balance = cursor.fetchone()[0]

            print(
                f"Temporary balance: "
                f"£{temporary_balance}"
            )

            # Undo changes

            conn.rollback()

            # Check again

            cursor.execute(
                """
                SELECT balance
                FROM public.accounts
                WHERE account_id = %s;
                """,
                (account_id,)
            )

            final_balance = cursor.fetchone()[0]

            print(
                f"After ROLLBACK: "
                f"£{final_balance}"
            )

    except Exception as error:

        conn.rollback()

        print(
            f"Rollback demonstration failed: {error}"
        )

    finally:
        conn.close()


# ---------------------------------------------------------
# 11. MAIN PROGRAM
# ---------------------------------------------------------

if __name__ == "__main__":

    print("\n================================")
    print("WEEK 3 DATABASE DEMONSTRATION")
    print("================================")

    # 1. Read accounts
    get_accounts()

    # 2. Get a single account
    get_account(1)

    # 3. Customer + account JOIN
    get_customer_accounts()

    # 4. Transaction history
    get_transactions(1)

    # 5. Aggregation
    get_transaction_summary()

    # 6. Create transaction
    create_transaction(
        account_id=1,
        transaction_type="Deposit",
        amount=100,
        description="Demonstration"
    )

    # 7. Update account
    update_balance(
        account_id=1,
        amount=100
    )

    # 8. Demonstrate rollback
    demonstrate_rollback(
        account_id=1,
        amount=500
    )

    # 9. Transfer money
    transfer_money(
        from_account=1,
        to_account=2,
        amount=250
    )

    # 10. Show final account state
    get_accounts()

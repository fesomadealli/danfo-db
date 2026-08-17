import os
import sys
import pytest

# Ensure project root is importable
ROOT = os.path.dirname(os.path.dirname(__file__))
sys.path.insert(0, ROOT)

from scripts.connection import get_connection
from scripts.transactions import (
    create_ride_with_payment,
    demonstrate_failed_transaction,
)


def test_create_ride_with_payment_commits():
    conn = get_connection()
    ride_id = None

    try:
        ride_id = create_ride_with_payment(
            conn=conn,
            vendor_id=1,
            pickup_datetime="2026-08-17 10:00:00",
            dropoff_datetime="2026-08-17 10:15:00",
            trip_distance=1.2,
            pu_location_id=239,
            do_location_id=238,
            payment_type=1,
            fare_amount=10.00,
            extra=0.00,
            mta_tax=0.50,
            tip_amount=1.00,
            tolls_amount=0.00,
            improvement_surcharge=0.00,
            total_amount=11.50,
            cbd_congestion_fee=0.00,
        )

        # Verify ride exists
        cur = conn.cursor()
        cur.execute("SELECT ride_id FROM Rides WHERE ride_id = %s", (ride_id,))
        assert cur.fetchone() is not None

        # Verify payment exists
        cur.execute("SELECT payment_id FROM Payments WHERE ride_id = %s", (ride_id,))
        assert cur.fetchone() is not None

    finally:
        # Cleanup inserted rows if present
        if ride_id is not None:
            cur.execute("DELETE FROM Payments WHERE ride_id = %s", (ride_id,))
            cur.execute("DELETE FROM Rides WHERE ride_id = %s", (ride_id,))
            conn.commit()
        conn.close()


def test_failed_transaction_rolls_back():
    conn = get_connection()

    try:
        # capture state before
        cur = conn.cursor()
        cur.execute(
            "SELECT COUNT(*) FROM Rides WHERE pickup_datetime = %s AND vendor_id = %s",
            ("2026-08-17 11:00:00", 1),
        )
        before_count = cur.fetchone()[0]

        with pytest.raises(Exception):
            demonstrate_failed_transaction(conn)

        # after failure, ensure no new ride with that pickup exists
        cur.execute(
            "SELECT COUNT(*) FROM Rides WHERE pickup_datetime = %s AND vendor_id = %s",
            ("2026-08-17 11:00:00", 1),
        )
        after_count = cur.fetchone()[0]

        assert after_count == before_count

    finally:
        conn.close()

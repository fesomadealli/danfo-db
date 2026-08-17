import logging

from .connection import get_connection

logger = logging.getLogger(__name__)


def get_vendor(vendor_id: int):
    """Retrieve a vendor by ID using a parameterized query."""

    conn = get_connection()

    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT
                    vendor_id,
                    vendor_name
                FROM Vendors
                WHERE vendor_id = %s;
                """,
                (vendor_id,),
            )

            vendor = cur.fetchone()

            logger.info(
                "Retrieved vendor with vendor_id=%s",
                vendor_id,
            )

            return vendor

    except Exception:
        logger.exception(
            "Failed to retrieve vendor with vendor_id=%s",
            vendor_id,
        )
        raise

    finally:
        conn.close()


def get_ride(ride_id: int):
    """Retrieve a ride by ID using a parameterized query."""

    conn = get_connection()

    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT
                    ride_id,
                    vendor_id,
                    pickup_datetime,
                    dropoff_datetime,
                    trip_distance,
                    pu_location_id,
                    do_location_id
                FROM Rides
                WHERE ride_id = %s;
                """,
                (ride_id,),
            )

            ride = cur.fetchone()

            logger.info(
                "Retrieved ride with ride_id=%s",
                ride_id,
            )

            return ride

    except Exception:
        logger.exception(
            "Failed to retrieve ride with ride_id=%s",
            ride_id,
        )
        raise

    finally:
        conn.close()


def get_ride_payment(ride_id: int):
    """Retrieve a ride and its payment information."""

    conn = get_connection()

    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT
                    r.ride_id,
                    r.vendor_id,
                    r.pickup_datetime,
                    r.dropoff_datetime,
                    r.trip_distance,
                    p.payment_type,
                    p.fare_amount,
                    p.tip_amount,
                    p.total_amount
                FROM Rides AS r
                INNER JOIN Payments AS p
                    ON r.ride_id = p.ride_id
                WHERE r.ride_id = %s;
                """,
                (ride_id,),
            )

            result = cur.fetchone()

            logger.info(
                "Retrieved ride/payment data for ride_id=%s",
                ride_id,
            )

            return result

    except Exception:
        logger.exception(
            "Failed to retrieve ride/payment data for ride_id=%s",
            ride_id,
        )
        raise

    finally:
        conn.close()

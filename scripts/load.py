import argparse
import logging
from pathlib import Path

from .connection import get_connection
from .repo_vendors import VendorsRepository
from .repo_payment_methods import PaymentMethodsRepository
from .repo_locations import LocationsRepository
from .batch_loader import BatchLoader
from scripts.transform import STAGING_DIR  # type: ignore

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-8s | %(message)s",
)

logger = logging.getLogger(__name__)


def load_lookup_tables(conn):
    """Load lookup/reference tables."""

    vendors_repo = VendorsRepository(conn)
    vendors_repo.insert_many(
        [
            (1, "Creative Mobile Technologies, LLC"),
            (2, "Curb Mobility, LLC"),
            (6, "Myle Technologies Inc"),
            (7, "Helix"),
        ]
    )

    payment_methods_repo = PaymentMethodsRepository(conn)
    payment_methods_repo.insert_many(
        [
            (0, "Flex Fare"),
            (1, "Credit Card"),
            (2, "Cash"),
            (3, "No Charge"),
            (4, "Dispute"),
            (5, "Unknown"),
            (6, "Voided Trip"),
        ]
    )

    locations_repo = LocationsRepository(conn)
    locations_repo.load_from_csv(Path("data/taxi_zone_lookup.csv"))


def load_rides(batch_loader):
    """Load all staged ride files."""

    rides_dir = Path(STAGING_DIR / "rides")

    for rides_file in sorted(rides_dir.glob("*rides_*.parquet")):
        logger.info(f"\n========== Loading " f"{rides_file.name.upper()} ==========\n")

        batch_loader.load_table(
            rides_file,
            "Rides",
        )


def load_payments(batch_loader):
    """Load staged payments data only."""

    payments_dir = Path(STAGING_DIR / "payments")

    for payments_file in sorted(payments_dir.glob("*payments_*.parquet")):

        if not payments_file.exists():
            raise FileNotFoundError(
                f"{payments_file.name} payments file not found: {payments_file}"
            )

        logger.info(f"\n========== Loading " f"{payments_file.name.upper()} ==========\n")

        batch_loader.load_table(
            payments_file,
            "Payments",
        )

# =====================================================
# Load Rides FIRST
# =====================================================
#
# Payments.ride_id references Rides.ride_id.
# Therefore every Ride must exist before its
# corresponding Payment is inserted.
# =====================================================

def main():
    parser = argparse.ArgumentParser(description="Load Danfo data into PostgreSQL.")

    parser.add_argument(
        "--payments-only",
        action="store_true",
        help="Load staged payments data only.",
    )

    parser.add_argument(
        "--rides-only",
        action="store_true",
        help="Load all staged Rides without loading Payments.",
    )

    args = parser.parse_args()

    conn = get_connection()

    try:
        load_lookup_tables(conn)

        batch_loader = BatchLoader(
            conn,
            batch_size=50000,
        )

        if args.payments_only:
            logger.info(
                "PAYMENTS-ONLY MODE: Existing Rides data will not be reloaded."
            )

            load_payments(batch_loader)
            
        elif args.rides_only:
            logger.info(
                "RIDES-ONLY MODE: Payments will not be loaded."
            )

            load_rides(batch_loader)

        else:
            load_rides(batch_loader)
            load_payments(batch_loader)

    except Exception:
        logger.exception("PostgreSQL load failed.")
        raise

    finally:
        conn.close()
        logger.info("Database connection closed.")


if __name__ == "__main__":
    main()

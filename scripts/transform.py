from pathlib import Path
import logging
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
STAGING_DIR = PROJECT_ROOT / "data" / "staging"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-8s | %(name)s | %(funcName)s | %(message)s",
)

logger = logging.getLogger(__name__)

from scripts.extract import extract_monthly_trip_data, month_map, raw_data  # type: ignore


def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    """Clean raw TLC data and conform column names/types to the database schema."""

    drop_cols = [
        "passenger_count",
        "RatecodeID",
        "store_and_fwd_flag",
        "congestion_surcharge",
        "Airport_fee",
    ]

    df = df.drop(columns=drop_cols).copy()

    # ---------------------------------------------------------
    # Rename raw TLC columns to project/database snake_case
    # ---------------------------------------------------------
    df = df.rename(
        columns={
            "VendorID": "vendor_id",
            "tpep_pickup_datetime": "pickup_datetime",
            "tpep_dropoff_datetime": "dropoff_datetime",
            "PULocationID": "pu_location_id",
            "DOLocationID": "do_location_id",
        }
    )

    # ---------------------------------------------------------
    # Convert data types
    # ---------------------------------------------------------
    df["vendor_id"] = df["vendor_id"].astype("int32")

    df["payment_type"] = df["payment_type"].astype("int32")

    # Raw TLC timestamps are Unix timestamps in milliseconds
    df["pickup_datetime"] = pd.to_datetime(
        df["pickup_datetime"],
        unit="ms",
    )

    df["dropoff_datetime"] = pd.to_datetime(
        df["dropoff_datetime"],
        unit="ms",
    )

    df["trip_distance"] = df["trip_distance"].astype("float64")

    df["fare_amount"] = df["fare_amount"].astype("float64")
    df["extra"] = df["extra"].astype("float64")
    df["mta_tax"] = df["mta_tax"].astype("float64")
    df["tip_amount"] = df["tip_amount"].astype("float64")
    df["tolls_amount"] = df["tolls_amount"].astype("float64")
    df["improvement_surcharge"] = df["improvement_surcharge"].astype("float64")
    df["total_amount"] = df["total_amount"].astype("float64")
    df["cbd_congestion_fee"] = df["cbd_congestion_fee"].astype("float64")

    df["pu_location_id"] = df["pu_location_id"].astype("int32")
    df["do_location_id"] = df["do_location_id"].astype("int32")

    return df


def stage_data(
    df: pd.DataFrame,
    ride_id_start: int = 1,
) -> tuple[dict[str, pd.DataFrame], int]:
    """
    Split cleaned data into Rides and Payments staging tables.

    A synthetic ride_id is created because the original TLC data
    does not contain a ride identifier.

    The same ride_id is retained in both tables so that Payments
    can reference its corresponding Ride.
    """

    df = df.copy()

    # Create synthetic ride IDs.
    # ride_id_start allows IDs to remain unique across monthly files.
    df["ride_id"] = range(
        ride_id_start,
        ride_id_start + len(df),
    )

    rides_tbl = df[
        [
            "ride_id",
            "vendor_id",
            "pickup_datetime",
            "dropoff_datetime",
            "trip_distance",
            "pu_location_id",
            "do_location_id",
        ]
    ].copy()

    payments_tbl = df[
        [
            "ride_id",
            "payment_type",
            "fare_amount",
            "extra",
            "mta_tax",
            "tip_amount",
            "tolls_amount",
            "improvement_surcharge",
            "total_amount",
            "cbd_congestion_fee",
        ]
    ].copy()

    next_ride_id = ride_id_start + len(df)

    return {
            "rides": rides_tbl, #type: ignore
            "payments": payments_tbl,   #type: ignore
            }, next_ride_id     #type: ignore


def save_to_staging(
    tables: dict[str, pd.DataFrame],
    month_num: int,
    month_name: str,
    year: int = 2026,
):
    """Save each staging table to Parquet."""

    STAGING_DIR.mkdir(parents=True, exist_ok=True)

    for table_name, df in tables.items():

        table_dir = STAGING_DIR / table_name
        table_dir.mkdir(parents=True, exist_ok=True)

        file_path = (
            table_dir / f"{month_num:02d}_{table_name}_{month_name}_{year}.parquet"
        )

        df.to_parquet(file_path, index=False)

        logger.info(f"Saved {table_name} for {month_name} " f"to {file_path.name}")


def main():
    logger.info("Starting transformation pipeline...")

    next_ride_id = 1

    for index, file_path in enumerate(raw_data):  # type: ignore
        month_num = index + 1
        month_name = month_map.get(
            month_num,
            f"month-{month_num}",
        )

        logger.info(f"Processing {month_name}: {file_path.name}")

        # Load raw monthly data
        df = pd.read_parquet(file_path)

        # Clean and standardize
        df = clean_data(df)

        # Split into Rides and Payments
        tables, next_ride_id = stage_data(
            df,
            ride_id_start=next_ride_id,
        )

        # Save staging files
        save_to_staging(
            tables,
            month_num,
            month_name,
            year=2026,
        )

    logger.info("Transformation complete. " "Data staged for PostgreSQL load.")


if __name__ == "__main__":
    main()

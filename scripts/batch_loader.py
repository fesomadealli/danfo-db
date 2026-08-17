import logging
from pathlib import Path

import pandas as pd

logger = logging.getLogger(__name__)


TABLE_COLUMNS = {
    "Rides": [
        "ride_id",
        "vendor_id",
        "pickup_datetime",
        "dropoff_datetime",
        "trip_distance",
        "pu_location_id",
        "do_location_id",
    ],
    "Payments": [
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
    ],
}


class BatchLoader:
    def __init__(self, conn, batch_size: int = 50_000):
        self.conn = conn
        self.cur = conn.cursor()
        self.batch_size = batch_size

    def load_table(self, data_path: Path, table_name: str):
        """Load a Parquet file into a PostgreSQL table in batches."""

        if table_name not in TABLE_COLUMNS:
            raise ValueError(
                f"Unsupported table '{table_name}'. "
                f"Expected one of: {list(TABLE_COLUMNS)}"
            )

        logger.info(f"Loading {data_path.name} into {table_name}")

        df = pd.read_parquet(data_path)

        expected_columns = TABLE_COLUMNS[table_name]
        actual_columns = df.columns.tolist()

        # Make sure the staging file contains exactly what
        # this database table expects.
        if actual_columns != expected_columns:
            raise ValueError(
                f"Column mismatch for {table_name}.\n"
                f"Expected: {expected_columns}\n"
                f"Received: {actual_columns}"
            )

        # Explicitly select the columns in database order.
        df = df[expected_columns]

        columns = ", ".join(expected_columns)
        placeholders = ", ".join(["%s"] * len(expected_columns))

        sql = f"""
            INSERT INTO {table_name} ({columns})
            VALUES ({placeholders})
            ON CONFLICT DO NOTHING;
        """

        total_rows = len(df)
        inserted = 0

        for start in range(0, total_rows, self.batch_size):
            end = min(start + self.batch_size, total_rows)

            batch = df.iloc[start:end]

            try:
                self.cur.executemany(
                    sql,
                    batch.values.tolist(),
                )

                self.conn.commit()

                inserted += len(batch)

                logger.info(
                    f"{table_name:<20} "
                    f"Batch {start // self.batch_size + 1:<5} "
                    f"{inserted:,}/{total_rows:,} rows"
                )

            except Exception:
                self.conn.rollback()

                logger.exception(
                    f"Failed loading {table_name} "
                    f"batch {start // self.batch_size + 1}"
                )

                raise

        logger.info(f"Finished loading {table_name}: " f"{inserted:,} rows processed.")

    def close(self):
        """Close the database cursor."""

        self.cur.close()

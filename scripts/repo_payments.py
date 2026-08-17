import pandas as pd
import logging

logger = logging.getLogger(__name__)


class PaymentsRepository:
    def __init__(self, conn, batch_size=10_000):
        self.conn = conn
        self.cur = conn.cursor()
        self.batch_size = batch_size

    def insert_batch(self, df: pd.DataFrame):
        columns = ", ".join(df.columns)
        placeholders = ", ".join(["%s"] * len(df.columns))
        sql = f"""
            INSERT INTO Payments ({columns})
            VALUES ({placeholders})
            ON CONFLICT DO NOTHING;
        """
        total_rows = len(df)
        inserted = 0
        for start in range(0, total_rows, self.batch_size):
            end = min(start + self.batch_size, total_rows)
            batch = df.iloc[start:end]
            self.cur.executemany(sql, batch.values.tolist())
            self.conn.commit()
            inserted += len(batch)
            logger.info(
                f"Payments batch {start//self.batch_size + 1}: {inserted}/{total_rows}"
            )
        logger.info("✓ Finished loading Payments")

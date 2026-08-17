import pandas as pd
from pathlib import Path
import logging

logger = logging.getLogger(__name__)


class LocationsRepository:
    def __init__(self, conn):
        self.conn = conn
        self.cur = conn.cursor()

    def load_from_csv(self, csv_path: Path):
        df = pd.read_csv(csv_path)
        sql = """
            INSERT INTO Locations (location_id, borough, zone, service_zone)
            VALUES (%s, %s, %s, %s)
            ON CONFLICT (location_id) DO NOTHING;
            """
        self.cur.executemany(sql, df.values.tolist())
        self.conn.commit()
        logger.info(f"Inserted {self.cur.rowcount} location records.")

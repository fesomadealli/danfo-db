from typing import List, Tuple

import logging

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-8s | %(message)s",
)

logger = logging.getLogger(__name__)


class VendorsRepository:
    def __init__(self, conn):
        self.conn = conn
        self.cur = conn.cursor()

    def insert_many(self, vendors: List[Tuple[int, str]]):
        sql = """
              INSERT INTO Vendors (vendor_id, vendor_name)
              VALUES (%s, %s)
              ON CONFLICT (vendor_id) DO NOTHING;
              """
        self.cur.executemany(sql, vendors)
        self.conn.commit()
        logger.info(f"Inserted {self.cur.rowcount} vendor records.")

from typing import List, Tuple
import logging

logger = logging.getLogger(__name__)


class PaymentMethodsRepository:
    def __init__(self, conn):
        self.conn = conn
        self.cur = conn.cursor()

    def insert_many(self, methods: List[Tuple[int, str]]):
        sql = """
            INSERT INTO Payment_Methods (payment_type_id, method_name)
            VALUES (%s, %s)
            ON CONFLICT (payment_type_id) DO NOTHING;
        """
        self.cur.executemany(sql, methods)
        self.conn.commit()
        logger.info(f"Inserted {self.cur.rowcount} payment method records.")

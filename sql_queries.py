class SqlQueries:

    @staticmethod
    def CREATE_TABLE():
        return """
        CREATE TABLE IF NOT EXISTS fact_orders(
            order_id TEXT PRIMARY KEY,
            customer_id TEXT,
            region TEXT,
            amount REAL,
            status TEXT,
            event_ts TEXT,
            source_seq INTEGER,
            updated_at TEXT
        )
        """

    @staticmethod
    def SQL_UPSERT_ORDER():
        return """
        INSERT INTO fact_orders (
            order_id, customer_id, region, amount, status, event_ts, source_seq, updated_at
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(order_id) DO UPDATE SET
            customer_id = excluded.customer_id,
            region = excluded.region,
            amount = excluded.amount,
            status = excluded.status,
            event_ts = excluded.event_ts,
            source_seq = excluded.source_seq,
            updated_at = excluded.updated_at
        WHERE
            (excluded.event_ts > fact_orders.event_ts)
         OR (excluded.event_ts = fact_orders.event_ts AND excluded.source_seq > fact_orders.source_seq);
        """

    @staticmethod
    def REVENUE_REPORT():
        return """
        SELECT date(event_ts), region, SUM(amount)
        FROM fact_orders
        WHERE status = 'PAID'
        GROUP BY date(event_ts), region
        ORDER BY date(event_ts), region
        """

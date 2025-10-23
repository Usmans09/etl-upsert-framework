import csv
from datetime import datetime, UTC
from decimal import Decimal, InvalidOperation
import sqlite3

from sql_queries import SqlQueries

class ProcessOrders:
    def __init__(self, db_path=':memory:'):
        self.db_path = db_path
        self.conn = None
        self.cursor = None

    def execute(self):
        self.conn = sqlite3.connect(self.db_path)
        self.cursor = self.conn.cursor()

        try:
            self.create_table()
            self.process_csv_file()
            self.process_csv_file()
            self.conn.commit()
            self.generate_reports()
        finally:
            self.conn.close()

    def is_valid_amount(self, value):
        return isinstance(value, (int, float, Decimal)) or (
                    isinstance(value, str) and value.replace(".", "", 1).isdigit())

    def valid_order_row(self, row):
        try:
            if row['region'] not in ['AMER', 'EMEA', 'APAC']:
                return False

            if row['status'] not in ['CREATED', 'PAID', 'CANCELLED']:
                return False

            if self.is_valid_amount(row['amount']):
                return True

            datetime.fromisoformat(row['event_ts'])

            if int(row['source_seq']) < 1:
                return False
            return True
        except (ValueError, KeyError, TypeError, InvalidOperation):
            return False

    def create_table(self):
        self.cursor.execute(SqlQueries.CREATE_TABLE())

    def process_csv_file(self):
        latest_orders = {}

        with open('order_events.csv', 'r') as f:
            reader = csv.DictReader(f)
            for row in reader:
                if not self.valid_order_row(row):
                    continue

                order_data = {
                    'order_id': row['order_id'],
                    'customer_id': row['customer_id'],
                    'region': row['region'],
                    'amount': float(Decimal(row['amount'])),
                    'status': row['status'],
                    'event_ts': datetime.fromisoformat(row['event_ts']),
                    'source_seq': int(row['source_seq']),
                    'updated_at': datetime.now(UTC).isoformat()
                }

                order_id = order_data['order_id']
                if (order_id not in latest_orders
                    or self.is_newer(order_data, latest_orders[order_id])):
                    latest_orders[order_id] = order_data

        for order in latest_orders.values():
            self.upsert_order(order)

    def is_newer(self, incoming, existing):
        if incoming['event_ts'] > existing['event_ts']:
            return True
        if incoming['event_ts'] == existing['event_ts']:
            return incoming['source_seq'] > existing['source_seq']
        return False

    def upsert_order(self, order):
        self.cursor.execute(SqlQueries.SQL_UPSERT_ORDER(), (
            order['order_id'],
            order['customer_id'],
            order['region'],
            order['amount'],
            order['status'],
            order['event_ts'].isoformat(),
            order['source_seq'],
            order['updated_at']
        ))

    def generate_reports(self):
        self.cursor.execute(SqlQueries.REVENUE_REPORT())
        for date, region, amount in self.cursor.fetchall():
            print(f"{date} | {region} | {amount:.1f}")

if __name__ == '__main__':
    processor = ProcessOrders()
    processor.execute()

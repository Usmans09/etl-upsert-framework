# Order Upsert Pipeline

A **data engineering mini-project** that processes order data from a CSV file and performs **UPSERT operations** into a SQLite database.  
It ensures only the **latest version** of each order is stored and generates a **revenue summary** report by date and region.

---

##  Features

- Reads and validates order event data from CSV  
- Handles invalid data gracefully  
- Uses UPSERT logic to keep only the latest order event  
- Summarizes total revenue by region and date  
- Lightweight — uses only Python standard libraries and SQLite  

---

##  How It Works

1. **Extract:** Read order data from `order_events.csv`  
2. **Transform:** Validate rows (region, status, timestamps, etc.)  
3. **Load (Upsert):** Insert or update records in the database  
4. **Report:** Generate daily revenue by region for paid orders  

---

##  Project Structure
upsert-task/
│
├── fact_orders_seed.db # SQLite database file

├── order_events.csv # Input CSV file (order events)

├── process_orders.py # Main ETL script (reads, validates, upserts)

├── sql_queries.py # SQL statements (CREATE, UPSERT, REPORT)

├── README.md # Project documentation

└── .gitignore # Git ignore file

## Sample Output

2025-09-13 | AMER | 220.2

2025-09-13 | APAC | 423.2

2025-09-13 | EMEA | 384.3





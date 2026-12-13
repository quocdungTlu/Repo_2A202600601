
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
'''
Q3 — Create star schema for Sales analytics and Product price history.
Usage:
  python q3_star_schema.py --db analytics.db
'''
import sqlite3, argparse

DDL = """
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS Dim_Date(
  date_id INTEGER PRIMARY KEY,   -- YYYYMMDD
  full_date TEXT NOT NULL,       -- 'YYYY-MM-DD'
  day INTEGER, month INTEGER, quarter INTEGER, year INTEGER,
  week_of_year INTEGER, is_weekend INTEGER
);

CREATE TABLE IF NOT EXISTS Dim_Region(
  region_id INTEGER PRIMARY KEY,
  region_name TEXT NOT NULL,
  province TEXT, area TEXT
);

CREATE TABLE IF NOT EXISTS Dim_Customer(
  customer_id INTEGER PRIMARY KEY,
  customer_code TEXT, customer_name TEXT,
  region_id INTEGER REFERENCES Dim_Region(region_id),
  segment TEXT, type TEXT, created_date TEXT
);

CREATE TABLE IF NOT EXISTS Dim_Product(
  product_id INTEGER PRIMARY KEY,
  sku TEXT, product_name TEXT,
  category TEXT, uom TEXT
);

CREATE TABLE IF NOT EXISTS Fact_Sales(
  sales_id INTEGER PRIMARY KEY,
  order_id INTEGER, order_line_no INTEGER,
  customer_id INTEGER REFERENCES Dim_Customer(customer_id),
  product_id INTEGER REFERENCES Dim_Product(product_id),
  date_id INTEGER REFERENCES Dim_Date(date_id),
  qty REAL, unit_price REAL, line_amount REAL, discount_amount REAL
);

CREATE TABLE IF NOT EXISTS Fact_Product_Price_History(
  product_id INTEGER REFERENCES Dim_Product(product_id),
  effective_start_date TEXT NOT NULL,
  effective_end_date   TEXT,
  list_price REAL, cost REAL, currency TEXT,
  PRIMARY KEY (product_id, effective_start_date)
);

CREATE INDEX IF NOT EXISTS idx_sales_customer_date ON Fact_Sales(customer_id, date_id);
CREATE INDEX IF NOT EXISTS idx_sales_product_date  ON Fact_Sales(product_id, date_id);
CREATE INDEX IF NOT EXISTS idx_price_range ON Fact_Product_Price_History(product_id, effective_start_date, effective_end_date);
"""

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", required=True, help="Path to create/update SQLite DB for star schema")
    args = ap.parse_args()
    conn = sqlite3.connect(args.db)
    cur = conn.cursor()
    cur.executescript(DDL)
    conn.commit()
    conn.close()
    print(f"Star schema created in {args.db}")

if __name__ == "__main__":
    main()

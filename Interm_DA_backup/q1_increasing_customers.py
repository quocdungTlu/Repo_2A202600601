
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
'''
Q1 — Identify customers with increasing spend over 3 consecutive months.
Usage:
  python q1_increasing_customers.py --db orders.db
Requirements:
  SQLite DB with tables:
    customers(id INTEGER, name TEXT, region TEXT)
    orders(id INTEGER, customer_id INTEGER, created_at TEXT, total_price REAL)
'''
import sqlite3, argparse

SQL = """
WITH monthly AS (
  SELECT
    o.customer_id,
    c.region,
    strftime('%Y-%m', o.created_at) AS ym,
    (CAST(strftime('%Y', o.created_at) AS INTEGER)*12
     + CAST(strftime('%m', o.created_at) AS INTEGER)) AS m_idx,
    SUM(o.total_price) AS month_total
  FROM orders o
  JOIN customers c ON c.id = o.customer_id
  GROUP BY o.customer_id, c.region, strftime('%Y-%m', o.created_at)
),
seq AS (
  SELECT
    customer_id, region, ym, m_idx, month_total,
    LAG(ym)        OVER (PARTITION BY customer_id ORDER BY m_idx) AS ym_lag1,
    LAG(m_idx)     OVER (PARTITION BY customer_id ORDER BY m_idx) AS idx_lag1,
    LAG(month_total) OVER (PARTITION BY customer_id ORDER BY m_idx) AS t_lag1,
    LAG(ym,2)      OVER (PARTITION BY customer_id ORDER BY m_idx) AS ym_lag2,
    LAG(m_idx,2)   OVER (PARTITION BY customer_id ORDER BY m_idx) AS idx_lag2,
    LAG(month_total,2) OVER (PARTITION BY customer_id ORDER BY m_idx) AS t_lag2
  FROM monthly
),
picked AS (
  SELECT
    customer_id, region,
    ym_lag2 AS Thang_1, t_lag2 AS Total_1,
    ym_lag1 AS Thang_2, t_lag1 AS Total_2,
    ym      AS Thang_3, month_total AS Total_3
  FROM seq
  WHERE idx_lag2 IS NOT NULL AND idx_lag1 IS NOT NULL
    AND idx_lag1 = m_idx - 1
    AND idx_lag2 = m_idx - 2
    AND t_lag2 < t_lag1 AND t_lag1 < month_total
)
SELECT
  customer_id AS Customer_ID,
  region AS Khu_Vuc,
  Thang_1, Thang_2, Thang_3,
  (Total_1 + Total_2 + Total_3) AS Tong_Chi_Tieu
FROM picked
ORDER BY customer_id;
"""



def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", required=True, help="Path to SQLite DB containing orders and customers")
    args = ap.parse_args()
    conn = sqlite3.connect(args.db)
    cur = conn.cursor()
    cur.execute(SQL)
    rows = cur.fetchall()
    headers = [d[0] for d in cur.description]
    print(" | ".join(headers))
    for r in rows:
        print(" | ".join(str(x) for x in r))
    conn.close()

if __name__ == "__main__":
    main()

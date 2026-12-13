
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
'''
Q4 — Simple ETL: CSV -> SQLite
Usage:
  python q4_etl_csv_sqlite.py --csv sales.csv --db sales.db --table sales_data
Default table = sales_data.
CSV must have columns: userId, title, body
'''
import csv, sqlite3, argparse

def etl(csv_path: str, db_path: str, table: str = "sales_data"):
    mapping = {"userId":"user_id", "title":"post_title", "body":"post_content"}
    need = set(mapping.keys())
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    cur.execute(f"""
    CREATE TABLE IF NOT EXISTS {table} (
      user_id TEXT,
      post_title TEXT,
      post_content TEXT
    );""")
    with open(csv_path, newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        if not reader.fieldnames or not need.issubset(reader.fieldnames):
            raise ValueError(f"CSV missing columns. Need: {sorted(need)}. Got: {reader.fieldnames}")
        rows = [(row.get("userId",""), row.get("title",""), row.get("body","")) for row in reader]
    cur.executemany(f"INSERT INTO {table} (user_id, post_title, post_content) VALUES (?,?,?)", rows)
    conn.commit()
    conn.close()
    print(f"Loaded {len(rows)} rows into {db_path}:{table}")

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--csv", required=True, help="Path to input CSV")
    ap.add_argument("--db", required=True, help="Path to output SQLite DB")
    ap.add_argument("--table", default="sales_data", help="Destination table name")
    args = ap.parse_args()
    etl(args.csv, args.db, args.table)

if __name__ == "__main__":
    main()

import sqlite3

DB_PATH = "nifty100.db"
SQL_FILE = "exploratory_queries.sql"

conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

with open(SQL_FILE, "r", encoding="utf-8") as f:
    sql_script = f.read()

# split queries by semicolon
queries = sql_script.split(";")

for i, query in enumerate(queries, 1):
    query = query.strip()
    if query:
        print(f"\n\n RUNNING QUERY {i}")
        print("-" * 50)
        try:
            cursor.execute(query)
            rows = cursor.fetchall()
            for row in rows[:10]:  # show top 10 only
                print(row)
        except Exception as e:
            print("Error:", e)

conn.close()
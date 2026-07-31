from src.dashboard.utils.db import get_connection
import pandas as pd

conn = get_connection()

print(pd.read_sql_query(
    "PRAGMA table_info(companies)",
    conn
))

conn.close()
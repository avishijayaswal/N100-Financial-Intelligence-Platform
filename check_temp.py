from src.utils.data_loader import get_connection
import pandas as pd

conn = get_connection()

df = pd.read_sql_query(
    "SELECT * FROM analysis LIMIT 10",
    conn
)

conn.close()

print(df.to_string(index=False))
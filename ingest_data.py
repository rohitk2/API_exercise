import pandas as pd
import sqlite3

# (1) Ingest the CSV data using Pandas
df = pd.read_csv("sample_data.csv")

# (2) Write the dataframe to an SQLite database
db_path = "sample_data.db"
conn = sqlite3.connect(db_path)
df.to_sql("sample_data", conn, if_exists="replace", index=False)
conn.close()

print(f"Ingested {len(df)} rows from sample_data.csv into {db_path}")

import os
import pandas as pd
from app import get_db_connection

# Config
DB_PASS = os.environ.get("DB_PASSWORD", "Qbertq!1")
engine = get_db_connection(DB_PASS)

def backup_table(table_name):
    print(f"Backing up {table_name}...")
    try:
        df = pd.read_sql_table(table_name, engine)
        # Drop vector columns to save space/complexity for demo backup if needed, 
        # or keep them if they are text.
        # Vector columns might fail to serialize to JSON easily if they are objects.
        # Let's inspect types.
        print(f"Columns: {df.columns.tolist()}")
        
        # Convert simple types to JSON/CSV
        # Vector columns from pgvector are likely strings or lists in pandas if handled by driver,
        # or raw strings.
        
        df.to_csv(f"{table_name}_backup.csv", index=False)
        print(f"Saved {table_name}_backup.csv with {len(df)} rows.")
    except Exception as e:
        print(f"Failed to backup {table_name}: {e}")

if __name__ == "__main__":
    tables = ["products", "inventory_items"]
    for t in tables:
        backup_table(t)

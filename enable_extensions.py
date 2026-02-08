import os
import sqlalchemy
from sqlalchemy import text
from google.cloud.alloydb.connector import Connector, IPTypes

PROJECT_ID = "alloydbtest-374215"
REGION = "us-central1"
CLUSTER = "hybridsearch"
INSTANCE = "hybridsearch-primary"
DATABASE = "ecom"
DB_USER = "postgres"
DB_PASS = os.environ.get("DB_PASSWORD", "Qbertq!1")

def enable_extension():
    connector = Connector()
    try:
        conn = connector.connect(
            f"projects/{PROJECT_ID}/locations/{REGION}/clusters/{CLUSTER}/instances/{INSTANCE}",
            "pg8000",
            user=DB_USER,
            password=DB_PASS,
            db=DATABASE,
            ip_type=IPTypes.PUBLIC
        )
        cursor = conn.cursor()
        
        print("Checking extensions...")
        cursor.execute("SELECT extname FROM pg_extension WHERE extname = 'google_ml_integration'")
        if cursor.fetchone():
            print("Extension 'google_ml_integration' is already installed.")
        else:
            print("Installing 'google_ml_integration'...")
            cursor.execute("CREATE EXTENSION IF NOT EXISTS google_ml_integration CASCADE")
            conn.commit()
            print("Extension installed successfully!")
            
        cursor.close()
        conn.close()
        
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    enable_extension()

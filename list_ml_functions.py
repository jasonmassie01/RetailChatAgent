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

def list_functions():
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
        
        print("Listing functions matching '%rank%' in ALL schemas...")
        cursor.execute("""
            SELECT routine_schema, routine_name 
            FROM information_schema.routines 
            WHERE routine_name LIKE '%rank%'
        """)
        rows = cursor.fetchall()
        for row in rows:
            print(f"{row[0]}.{row[1]}")
            
        cursor.close()
        conn.close()
        
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    list_functions()

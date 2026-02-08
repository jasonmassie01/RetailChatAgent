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

def inspect_function():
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
        
        print("Listing all ai.rank signatures...")
        cursor.execute("""
            SELECT 
                p.proname as function_name, 
                pg_get_function_arguments(p.oid) as arguments
            FROM pg_proc p
            JOIN pg_namespace n ON p.pronamespace = n.oid
            WHERE n.nspname = 'ai' AND p.proname = 'rank';
        """)
        rows = cursor.fetchall()
        for row in rows:
            print(f"{row[0]}({row[1]})")
        
        # Also check google_ml.rank just in case
        # cursor.execute("SELECT pg_get_function_arguments('google_ml.rank'::regproc)") 
        # distinct signatures might cause ambiguity if I just cast string to regproc without schema, 
        # but 'ai.rank' is qualified.
        
        cursor.close()
        conn.close()
        
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    inspect_function()

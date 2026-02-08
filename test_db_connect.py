import os
from google.cloud.alloydb.connector import Connector, IPTypes
import pg8000
import sqlalchemy

PROJECT_ID = "alloydbtest-374215"
REGION = "us-central1"
CLUSTER = "hybridsearch"
INSTANCE = "hybridsearch-primary"
DATABASE = "ecom"
DB_USER = "postgres"
DB_PASS = os.environ.get("DB_PASSWORD", "QbertQ!1")

print(f"Connecting to {PROJECT_ID}/{REGION}/{CLUSTER}/{INSTANCE} as {DB_USER}...")
# print(f"Password length: {len(DB_PASS)}") 

try:
    connector = Connector()
    conn = connector.connect(
        f"projects/{PROJECT_ID}/locations/{REGION}/clusters/{CLUSTER}/instances/{INSTANCE}",
        "pg8000",
        user=DB_USER,
        password=DB_PASS,
        db=DATABASE,
        ip_type=IPTypes.PUBLIC
    )
    print("Connection successful!")
    
    cursor = conn.cursor()
    cursor.execute("SELECT version()")
    print(f"Version: {cursor.fetchone()[0]}")
    conn.close()
    
except Exception as e:
    print(f"Connection failed: {e}")

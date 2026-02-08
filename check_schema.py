import sqlalchemy
from sqlalchemy import text
from google.cloud.alloydb.connector import Connector, IPTypes
import os

PROJECT_ID = "alloydbtest-374215"
REGION = "us-central1"
CLUSTER = "hybridsearch"
INSTANCE = "hybridsearch-primary"
DATABASE = "ecom"
DB_USER = "postgres"
DB_PASS = "Qbertq!1" # From start.sh

def check_schema():
    connector = Connector()
    def getconn():
        return connector.connect(
            f"projects/{PROJECT_ID}/locations/{REGION}/clusters/{CLUSTER}/instances/{INSTANCE}",
            "pg8000",
            user=DB_USER,
            password=DB_PASS,
            db=DATABASE,
            ip_type=IPTypes.PUBLIC
        )
    
    pool = sqlalchemy.create_engine("postgresql+pg8000://", creator=getconn)
    
    with pool.connect() as conn:
        # Check columns in products table
        result = conn.execute(text("""
            SELECT column_name, data_type 
            FROM information_schema.columns 
            WHERE table_name = 'products'
        """))
        
        print("Columns in 'products' table:")
        for row in result:
            print(f"- {row[0]} ({row[1]})")

if __name__ == "__main__":
    check_schema()

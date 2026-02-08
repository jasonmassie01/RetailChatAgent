import os
import sqlalchemy
from sqlalchemy import text
from google.cloud.alloydb.connector import Connector, IPTypes
import json

PROJECT_ID = "alloydbtest-374215"
REGION = "us-central1"
CLUSTER = "hybridsearch"
INSTANCE = "hybridsearch-primary"
DATABASE = "ecom"
DB_USER = "postgres"
DB_PASS = os.environ.get("DB_PASSWORD", "Qbertq!1")

def test_rerank():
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
        
        print("Testing google_ml.re_rank (or rerank)...")
        
        # Test 1: Try google_ml.re_rank
        try:
            print("Attempting 'google_ml.re_rank'...")
            query = """
                SELECT google_ml.re_rank(
                    model_id => 'semantic-ranker-512@latest',
                    query => 'dress',
                    inputs => array['red dress', 'blue shoes']
                )
            """
            cursor.execute(query)
            result = cursor.fetchone()
            print("Success (re_rank)!")
            print(result)
            return
        except Exception as e:
            print(f"re_rank failed: {e}")
            # conn.rollback() # pg8000 might need rollback?
            
        # Test 2: Try google_ml.rerank
        try:
            print("Attempting 'google_ml.rerank'...")
            query = """
                SELECT google_ml.rerank(
                    model_id => 'semantic-ranker-512@latest',
                    query => 'dress',
                    inputs => array['red dress', 'blue shoes']
                )
            """
            cursor.execute(query)
            result = cursor.fetchone()
            print("Success (rerank)!")
            print(result)
        except Exception as e:
            print(f"rerank failed: {e}")

        cursor.close()
        conn.close()
        
    except Exception as e:
        print(f"Connection Error: {e}")

if __name__ == "__main__":
    test_rerank()

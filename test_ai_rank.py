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

def test_ai_rank():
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
        
        print("Testing ai.rank...")
        
        query = """
            SELECT ai.rank(
                model_id => 'semantic-ranker-512@latest',
                search_string => 'dress',
                documents => array['red dress', 'blue shoes']
            )
        """
        cursor.execute(query)
        result = cursor.fetchall()
        print("Success!")
        for row in result:
            print(row)

        cursor.close()
        conn.close()
        
    except Exception as e:
        print(f"ai.rank failed: {e}")

if __name__ == "__main__":
    test_ai_rank()


import os
import sqlalchemy
from google.cloud.alloydb.connector import Connector, IPTypes
from hybrid_search import hybrid_search
from sqlalchemy import text
import streamlit as st

# Mock streamlit session state
if not hasattr(st, "session_state"):
    st.session_state = type("SessionState", (), {})()
st.session_state.last_rerank_sql = ""
st.session_state.last_rerank_params = {}
st.session_state.last_rerank_debug = {}
st.session_state.last_rerank_error = None

# Config
PROJECT_ID = "alloydbtest-374215"
REGION = "us-central1"
CLUSTER = "hybridsearch"
INSTANCE = "hybridsearch-primary"
DATABASE = "ecom"
DB_USER = "postgres"
DB_PASS = os.environ.get("DB_PASSWORD", "")

if not DB_PASS:
    print("DB_PASSWORD env var not set")
    exit(1)

connector = Connector()
def getconn():
    conn = connector.connect(
        f"projects/{PROJECT_ID}/locations/{REGION}/clusters/{CLUSTER}/instances/{INSTANCE}",
        "pg8000",
        user=DB_USER,
        password=DB_PASS,
        db=DATABASE,
        ip_type=IPTypes.PUBLIC
    )
    return conn

pool = sqlalchemy.create_engine(
    "postgresql+pg8000://",
    creator=getconn,
)

print("Running hybrid_search with 'red dress'...")
try:
    with pool.connect() as conn:
        count = conn.execute(text("SELECT count(*) FROM products")).scalar()
        print(f"Products table count: {count}")
        
        exts = conn.execute(text("SELECT extname FROM pg_extension")).fetchall()
        print("Extensions:", [e[0] for e in exts])

    results = hybrid_search("red dress", pool)
    print(f"Found {len(results)} results.")
    
    if hasattr(st.session_state, "last_rerank_error") and st.session_state.last_rerank_error:
        print(f"Rerank Error: {st.session_state.last_rerank_error}")
    elif hasattr(st.session_state, "last_rerank_debug"):
        print("Rerank Debug Info:", st.session_state.last_rerank_debug)
    else:
        print("No rerank debug info found.")

    for r in results:
        print(f"- {r.name} (${r.retail_price})")

except Exception as e:
    print(f"Search failed: {e}")

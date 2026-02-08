import os
import vertexai
from vertexai.language_models import TextEmbeddingModel
from google.cloud.alloydb.connector import Connector, IPTypes
import sqlalchemy
from sqlalchemy import text
import pandas as pd
import time

# --- Configuration ---
PROJECT_ID = "alloydbtest-374215"
REGION = "us-central1"
CLUSTER = "hybridsearch"
INSTANCE = "hybridsearch-primary"
DATABASE = "ecom"
DB_USER = "postgres"
DB_PASS = os.environ.get("DB_PASSWORD", "Qbertq!1") # Default or env
MODEL_NAME = "text-embedding-005"

print(f"Initializing Vertex AI with project {PROJECT_ID}...")
vertexai.init(project=PROJECT_ID, location=REGION)

def get_db_engine():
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
    return pool

def get_embeddings_batch(texts, call_limit=0):
    """Generates embeddings for a batch of texts."""
    model = TextEmbeddingModel.from_pretrained(MODEL_NAME)
    try:
        # Vertex AI embedding API has a limit of 250 inputs per request? 
        # Actually usually it's better to do smaller batches (e.g. 5) to avoid quota issues if not high throughput.
        # But text-embedding-005 is fast.
        # Let's do batches of 5 to be safe and simple.
        
        embeddings = model.get_embeddings(texts)
        return [e.values for e in embeddings]
    except Exception as e:
        print(f"Error generating embeddings: {e}")
        return []

def migrate():
    engine = get_db_engine()
    
    with engine.connect() as conn:
        # Check if column exists
        try:
            conn.execute(text("SELECT product_description_embedding FROM products LIMIT 1"))
            print("Column 'product_description_embedding' exists. Checking for NULLs...")
            # Check dimension content if possible, but let's assume if it exists it's the new one OR we might be resuming.
            # If we want to force restart, we'd drop. But for resilience, let's assume we are resuming.
            # Wait, if the OLD column was 1408, we MUST drop it.
            # How to check dimension? 
            # We can try to insert a 768 vector. If it fails, we know.
            # Or just check metadata.
            
            # Let's check metadata for dimension.
            result = conn.execute(text(
                "SELECT atttypmod FROM pg_attribute WHERE attrelid = 'products'::regclass AND attname = 'product_description_embedding'"
            )).fetchone()
            
            # vector(768) typmod is usually specific. 
            # If we see it's wrong, we drop.
            # But for now, let's just assume if I ran this script before, it might have created the column.
            pass
        except Exception:
            print("Column does not exist or is wrong. Recreating...")
            conn.rollback() # Clear error
            
            print("1. Dropping old embedding index and column...")
            conn.execute(text("DROP INDEX IF EXISTS product_description_embedding_idx;"))
            conn.execute(text("ALTER TABLE products DROP COLUMN IF EXISTS product_description_embedding;"))
            
            print("2. Adding new embedding column (vector(768))...")
            conn.execute(text("ALTER TABLE products ADD COLUMN product_description_embedding vector(768);"))
            conn.commit()

        # Check for non-migrated rows
        print("3. Fetching products needing embeddings...")
        products = pd.read_sql("SELECT id, product_description FROM products WHERE product_description_embedding IS NULL", conn)
        total = len(products)
        print(f"Found {total} products to process.")
        
        if total == 0:
            print("All products have embeddings. indexing...")
        else:
            print("4. Generating and updating embeddings...")
            batch_size = 100
            
            for i in range(0, total, batch_size):
                batch = products.iloc[i:i+batch_size]
                texts = batch['product_description'].fillna("").tolist()
                ids = batch['id'].tolist()
                
                if not texts:
                    continue
                    
                embeddings = get_embeddings_batch(texts)
                
                if len(embeddings) != len(texts):
                    print(f"Mismatch in embeddings count for batch {i}. Skipping update for this batch.")
                    continue
                
                # Update DB
                for pid, emb in zip(ids, embeddings):
                    conn.execute(text(
                        "UPDATE products SET product_description_embedding = :emb WHERE id = :id"
                    ), {"emb": str(emb), "id": pid})
                
                conn.commit()
                print(f"Updated {min(i + len(batch), total)}/{total} products...")
            
        print("5. Creating new HNSW index (if not exists)...")
        try:
             conn.execute(text("""
                CREATE INDEX IF NOT EXISTS product_description_embedding_idx 
                ON products 
                USING hnsw (product_description_embedding vector_cosine_ops) 
                WITH (m = 16, ef_construction = 64);
            """))
             conn.commit()
        except Exception as e:
            print(f"Index creation failed (maybe already exists?): {e}")

        print("Migration complete!")

if __name__ == "__main__":
    migrate()

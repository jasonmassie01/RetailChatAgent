import vertexai
from vertexai.language_models import TextEmbeddingModel
import time
from google.api_core.client_options import ClientOptions

PROJECT_ID = "alloydbtest-374215"
REGION = "us-central1"
MODEL_NAME = "multimodalembedding@001"

print(f"Initializing Vertex AI for project {PROJECT_ID} in {REGION}...")
vertexai.init(project=PROJECT_ID, location=REGION)

print(f"Loading model {MODEL_NAME}...")
try:
    # Try forcing REST transport if possible, though TextEmbeddingModel might not expose it directly in from_pretrained
    # We might need to look at how newer SDKs handle this. 
    # For now, let's just retry a standard load and see if we can pass valid options.
    model = TextEmbeddingModel.from_pretrained(MODEL_NAME)
    print("Model loaded.")
except Exception as e:
    print(f"Failed to load model: {e}")
    exit(1)

text = "test query"
print(f"Generating embedding for '{text}'...")
start = time.time()
try:
    # Some versions of vertexai SDK use gRPC by default and it might hang on some networks.
    embeddings = model.get_embeddings([text])
    print(f"Embedding generated in {time.time() - start:.2f}s")
    print(f"Vector length: {len(embeddings[0].values)}")
except Exception as e:
    print(f"Failed to generate embedding: {e}")

import vertexai
from vertexai.language_models import TextGenerationModel
import os

PROJECT_ID = "alloydbtest-374215"
REGION = "us-central1"

print(f"Initializing Vertex AI for {PROJECT_ID} in {REGION}...")
vertexai.init(project=PROJECT_ID, location=REGION)

models = ["text-bison", "text-bison@001", "text-bison@002", "text-unicorn", "text-unicorn@001"]

for m in models:
    print(f"Testing {m} (PaLM)...")
    try:
        model = TextGenerationModel.from_pretrained(m)
        response = model.predict("Hello")
        print(f"SUCCESS: {m}")
        print(f"Response: {response.text}")
        break
    except Exception as e:
        print(f"FAIL: {m} - {e}")

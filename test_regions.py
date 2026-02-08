import vertexai
from vertexai.generative_models import GenerativeModel
import os

PROJECT_ID = "alloydbtest-374215"
REGIONS = ["us-central1", "us-east1", "us-east4", "us-west1", "us-west4", "northamerica-northeast1"]

print(f"Testing regions for {PROJECT_ID}...")

for region in REGIONS:
    print(f"--- Testing {region} ---")
    try:
        vertexai.init(project=PROJECT_ID, location=region)
        model = GenerativeModel("gemini-1.5-flash-001")
        response = model.generate_content("Hello")
        print(f"SUCCESS in {region}!")
        print(response.text)
        break
    except Exception as e:
        print(f"failed in {region}: {e}")

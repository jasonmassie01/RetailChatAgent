import vertexai
from vertexai.generative_models import GenerativeModel
import os

PROJECT_ID = "alloydbtest-374215"
REGION = "us-central1"

def test_gen_ai():
    try:
        vertexai.init(project=PROJECT_ID, location=REGION)
        model = GenerativeModel("gemini-1.5-flash-001")
        response = model.generate_content("Hello")
        print(f"Success: {response.text}")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test_gen_ai()

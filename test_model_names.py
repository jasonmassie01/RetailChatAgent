import vertexai
from vertexai.generative_models import GenerativeModel

PROJECT_ID = "alloydbtest-374215"
REGION = "us-central1"

vertexai.init(project=PROJECT_ID, location=REGION)

model_names = ["gemini-2.0-flash-exp", "gemini-2.0-flash-001", "gemini-1.5-flash"]

for name in model_names:
    print(f"Testing {name}...")
    try:
        model = GenerativeModel(name)
        response = model.generate_content("Hello")
        print(f"SUCCESS: {name} worked. Response: {response.text}")
        break
    except Exception as e:
        print(f"FAILED: {name}. Error: {e}")

import vertexai
from vertexai.generative_models import GenerativeModel

PROJECT_ID = "alloydbtest-374215" 
REGION = "us-central1"

vertexai.init(project=PROJECT_ID, location=REGION)

# Trying hypothetical or other recent models
model_names = [
    "gemini-3.0-flash-exp", 
    "gemini-2.5-flash-exp", 
    "gemini-2.0-pro-exp",
    "gemini-2.0-flash", # maybe non-exp is out?
    "gemini-exp-1206" # recent-ish
]

for name in model_names:
    print(f"Testing {name}...")
    try:
        model = GenerativeModel(name)
        response = model.generate_content("Hello")
        print(f"SUCCESS: {name} worked.")
    except Exception as e:
        print(f"FAILED: {name}.")

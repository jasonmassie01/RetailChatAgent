import google.auth
from google.auth.transport.requests import Request
import requests
import json

def list_models():
    credentials, project = google.auth.default()
    credentials.refresh(Request())
    token = credentials.token
    
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    
    # Try different endpoints
    endpoints = [
        # This one is usually for Model Garden
        "https://us-central1-aiplatform.googleapis.com/ui/publishers/google/models",
        # Standard API
        "https://us-central1-aiplatform.googleapis.com/v1/publishers/google/models",
        "https://us-central1-aiplatform.googleapis.com/v1/projects/alloydbtest-374215/locations/us-central1/publishers/google/models"
    ]
    
    for url in endpoints:
        print(f"Trying {url}...")
        try:
            response = requests.get(url, headers=headers)
            print(f"Status: {response.status_code}")
            if response.status_code == 200:
                data = response.json()
                models = data.get("publisherModels", [])
                if not models:
                    # UI endpoint might have different structure
                    models = data.get("models", [])
                
                print(f"Found {len(models)} models.")
                for m in models:
                    # Name is usually resource path, displayName is readable
                    # Just printing display names containing Gemini
                    name = m.get("name", "")
                    # Extract ID from resource name if possible
                    model_id = name.split('/')[-1]
                    if "gemini" in model_id.lower():
                         print(f" - {model_id}")
                return
            else:
                print(f"Response: {response.text[:200]}")
        except Exception as e:
            print(f"Error: {e}")

if __name__ == "__main__":
    list_models()

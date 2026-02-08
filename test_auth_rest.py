import google.auth
from google.auth.transport.requests import Request
import requests
import json

SCOPES = ['https://www.googleapis.com/auth/cloud-platform']

print("Getting credentials...")
try:
    credentials, project = google.auth.default(scopes=SCOPES)
    print(f"Credentials obtained for project: {project}")
    
    # Refresh credentials to get token
    print("Refreshing credentials...")
    credentials.refresh(Request())
    print("Credentials refreshed.")
    print(f"Token present: {bool(credentials.token)}")
    
    # Try REST API call
    token = credentials.token
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json; charset=utf-8"
    }
    
    url = "https://us-central1-aiplatform.googleapis.com/v1/projects/alloydbtest-374215/locations/us-central1/publishers/google/models/multimodalembedding@001:predict"
    data = {
        "instances": [{
            "text": "test query"
        }]
    }
    
    print(f"Making request to {url}...")
    response = requests.post(url, headers=headers, json=data, timeout=10)
    print(f"Response Status: {response.status_code}")
    print(f"Response Body: {response.text[:200]}...")
    
except Exception as e:
    print(f"Auth/Request failed: {e}")

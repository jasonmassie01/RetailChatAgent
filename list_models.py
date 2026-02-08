from google.cloud import aiplatform
import vertexai

PROJECT_ID = "alloydbtest-374215"
# Try listing in us-central1 first
REGION = "us-central1"

print(f"Initializing for {PROJECT_ID} in {REGION}...")
aiplatform.init(project=PROJECT_ID, location=REGION)

try:
    # Use the Model Garden service to list publisher models
    # Note: The SDK might not have a direct "list_publisher_models" easily accessible in high-level.
    # We can use the lower level GAPIC client.
    # Correct import for newer google-cloud-aiplatform versions might differ, 
    # but let's try a more robust way or just use the base ModelServiceClient which is more standard.
    from google.cloud import aiplatform_v1

    # Use regional endpoint
    client_options = {"api_endpoint": f"{REGION}-aiplatform.googleapis.com"}
    client = aiplatform_v1.ModelGardenServiceClient(client_options=client_options)

    parent = f"projects/{PROJECT_ID}/locations/{REGION}/publishers/google"
    request = aiplatform_v1.ListPublisherModelsRequest(parent=parent)
    
    print(f"Listing models in {parent}...")
    # Iterate over pages
    page_result = client.list_publisher_models(request=request)
    
    found_any = False
    for response in page_result:
        print(f"Model: {response.name}")
        found_any = True
        # Print only first 5 to avoid spam, unless we filter for gemini
        if "gemini" in response.name or "bison" in response.name:
             print(f"  -> FOUND INTERESTING MODEL: {response.name}")
             
    if not found_any:
        print("No models found!")

except Exception as e:
    print(f"Error listing models: {e}")

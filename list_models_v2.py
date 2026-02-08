from google.cloud import aiplatform_v1

def list_publisher_models(project_id, location):
    # Create a client
    client_options = {"api_endpoint": f"{location}-aiplatform.googleapis.com"}
    client = aiplatform_v1.ModelGardenServiceClient(client_options=client_options)

    # Initialize request argument(s)
    parent = f"publishers/google"
    # parent = f"projects/{project_id}/locations/{location}/publishers/google" # Using pure publisher parent for now

    request = aiplatform_v1.ListPublisherModelsRequest(
        parent=parent,
    )

    # Make the request
    try:
        page_result = client.list_publisher_models(request=request)
        print("Models found:")
        count = 0 
        for response in page_result:
            # Filter somewhat to avoid thousands of entries if any
            if "gemini" in response.name.lower():
                print(f"- {response.name}")
                count += 1
        print(f"Total Gemini models found: {count}")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    list_publisher_models("alloydbtest-374215", "us-central1")

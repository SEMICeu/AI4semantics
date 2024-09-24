import os
import requests
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Get the values of the environment variables
AZURE_SEARCH_SERVICE_ENDPOINT = os.getenv("AZURE_SEARCH_SERVICE_ENDPOINT")
AZURE_SEARCH_INDEX_NAME = os.getenv("AZURE_SEARCH_INDEX_NAME")
AZURE_SEARCH_ADMIN_KEY = os.getenv("AZURE_SEARCH_ADMIN_KEY")


def search_index(search_term):
    # Define the endpoint and API key
    base_url = AZURE_SEARCH_SERVICE_ENDPOINT
    api_version = "2023-11-01"
    index_name = AZURE_SEARCH_INDEX_NAME
    api_key = AZURE_SEARCH_ADMIN_KEY

    # Construct the URL
    url = f"{base_url}/indexes/{index_name}/docs/search?api-version={api_version}"

    # Define the headers
    headers = {
        "Content-Type": "application/json",
        "api-key": api_key
    }

    # Define the query
    query = {
        "search": search_term,
        "count": True
    }

    # Make the POST request
    response = requests.post(url, headers=headers, json=query)

    # Check if the request was successful
    if response.status_code == 200:
        # Parse the response JSON
        results = response.json()
        return results
    else:
        print(f"Error: {response.status_code}")
        print(response.text)
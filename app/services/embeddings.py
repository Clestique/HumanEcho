import requests
from ..config import settings

# Step 1. Define a helper function to generate embeddings using Jina AI's API.
JINAAI_API_KEY = settings.jina_api_key
assert JINAAI_API_KEY is not None


def generate_embeddings(text: str):
    JINAAI_API_URL = "https://api.jina.ai/v1/embeddings"
    JINAAI_HEADERS = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {JINAAI_API_KEY}",
    }
    JINAAI_REQUEST_DATA = {
        "input": [text],
        "model": "jina-embeddings-v2-base-en",  # with dimisions 768.
    }
    response = requests.post(
        JINAAI_API_URL, headers=JINAAI_HEADERS, json=JINAAI_REQUEST_DATA
    )
    return response.json()["data"][0]["embedding"]
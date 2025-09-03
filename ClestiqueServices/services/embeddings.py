from openai import OpenAI
from config import settings

# OpenAI API configuration for text-embedding-3-large
OPENAI_API_KEY = settings.openai_api_key
assert OPENAI_API_KEY is not None

# Initialize OpenAI client
client = OpenAI(api_key=OPENAI_API_KEY)

def generate_embeddings(text: str):
    """
    Generate embeddings using OpenAI's text-embedding-3-large model.
    Returns a 3072-dimensional vector.
    """
    try:
        response = client.embeddings.create(
            model="text-embedding-3-large",
            input=text,
            encoding_format="float",
        )
        return response.data[0].embedding
    except Exception as e:
        print(f"Error generating embeddings: {e}")
        raise
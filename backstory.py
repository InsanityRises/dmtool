import os
from dotenv import load_dotenv
from openai import OpenAI, AuthenticationError

load_dotenv()
BASE_URL = "https://openrouter.ai/api/v1"

def get_client(api_key=None):
    api_key = api_key or os.environ.get("OPENROUTER_API_KEY")
    if not api_key:
        raise RuntimeError("Missing OPENROUTER_API_KEY. Add it to your .env file.")
    return OpenAI(api_key=api_key, base_url=BASE_URL)

def check_openai_api_key(api_key):
    try:
        get_client(api_key).models.list()
    except AuthenticationError:
        return False
    return True

def generate_backstory(name, species="Any"):
    client = get_client()
    prompt = (
        f"Write a backstory of no more than 3 paragraphs for a D&D character named {name}, "
        f"who is a {species}. Do not introduce an alternate name."
    )
    response = client.chat.completions.create(
        model="openrouter/free",
        messages=[
            {"role": "system", "content": "You are a helpful assistant for a D&D Dungeon Master."},
            {"role": "user", "content": prompt},
        ],
        temperature=0.7,
    )
    return response.choices[0].message.content
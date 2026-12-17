import os
from dotenv import load_dotenv
from openai import OpenAI, AuthenticationError

load_dotenv()
api_key = os.environ.get("OPENROUTER_API_KEY")
if api_key is None:
    raise RuntimeError("missing api key")

def check_openai_api_key(api_key):
    client = OpenAI(
        api_key=api_key,
        base_url="https://openrouter.ai/api/v1",
        )
    try:
        client.models.list()
    except AuthenticationError:
        return False
    else:
        return True

client = OpenAI(
    api_key=api_key,
    base_url="https://openrouter.ai/api/v1",
)

def generate_backstory(name, species="Any"):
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
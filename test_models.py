import os
from dotenv import load_dotenv
from google import genai

load_dotenv()  # 👈 esto es obligatorio

api_key = os.getenv("GOOGLE_API_KEY")

print("API KEY cargada:", bool(api_key))  # debug

client = genai.Client(api_key=api_key)

for m in client.models.list():
    print(m.name)
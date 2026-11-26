from dotenv import load_dotenv
load_dotenv(override=True)

from google import genai

client = genai.Client()
for m in client.models.list():
    print(m.name)
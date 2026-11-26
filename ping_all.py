from dotenv import load_dotenv
load_dotenv(override=True)

from google import genai

client = genai.Client()
CANDIDATES = [
    "gemini-3.5-flash-lite",
    "gemini-3.1-flash-lite",
    "gemini-3.5-flash",
    "gemini-3.6-flash",
    "gemini-3.7-flash",
    "gemini-3.8-flash",
]

for m in CANDIDATES:
    try:
        r = client.models.generate_content(model=m, contents="Say hello in 3 words.")
        print(f"OK    {m}: {r.text.strip()}")
    except Exception as e:
        print(f"FAIL  {m}: {str(e)[:80]}")
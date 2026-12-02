import os, json, urllib.request
from dotenv import load_dotenv

load_dotenv()
url = f"https://generativelanguage.googleapis.com/v1beta/models?key={os.getenv('GOOGLE_API_KEY')}&pageSize=100"

with urllib.request.urlopen(url) as r:
    data = json.load(r)

for m in data["models"]:
    if "generateContent" in m.get("supportedGenerationMethods", []):
        print(m["name"])
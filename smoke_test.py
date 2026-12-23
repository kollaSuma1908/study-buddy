from dotenv import load_dotenv
from google import genai
import os

load_dotenv()
client = genai.Client()
resp = client.models.generate_content(
    model=os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite"),
    contents="Say hello in one short sentence.",
)
print(resp.text)

# #This is to check the model list
# for m in client.models.list():
#     if "generateContent" in (m.supported_actions or []):
#         print(m.name)
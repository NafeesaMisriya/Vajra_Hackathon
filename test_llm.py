from google import genai
import os

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

models = client.models.list()

response = client.models.generate_content(
    model="gemini-2.5-flash",
    contents="Say hello in JSON format"
)

print(response.text)

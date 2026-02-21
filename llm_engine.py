import os
from google import genai

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

def analyze_with_llm(text):
    prompt = f"""
Return ONLY valid JSON.
Do NOT include markdown.
Do NOT include explanations.
Do NOT wrap in triple backticks.
Keep risk indicators in English.
Always return the output strictly in English language,
even if the input conversation is in another language.

Fields:
summary
detected_language
sentiment (Positive/Neutral/Negative)
primary_intent
key_entities (array of strings)

Conversation:
{text}
"""

    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt
    )

    return response.text
import json
from llm_engine import analyze_with_llm


def analyze_conversation(text):

    llm_output = analyze_with_llm(text)

    cleaned = llm_output.strip()

    # Remove markdown formatting if Gemini wraps JSON
    if cleaned.startswith("```"):
        cleaned = cleaned.replace("```json", "").replace("```", "").strip()

    try:
        parsed = json.loads(cleaned)
    except Exception as e:
        print("JSON parsing failed:", e)
        print("LLM Output:", cleaned)
        raise Exception("Invalid LLM JSON output")

    parsed["analysis_source"] = "LLM"

    return parsed


def generate_executive_summary(analysis, alerts):
    base_summary = analysis.get("summary", "")

    if alerts:
        return base_summary + " Policy violations detected requiring attention."
    else:
        return base_summary + " No compliance violations detected."
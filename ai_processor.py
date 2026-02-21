import re
from langdetect import detect
from textblob import TextBlob
import nltk
from nltk.tokenize import sent_tokenize

nltk.download('punkt')

# Basic Intent Mapping
INTENT_KEYWORDS = {
    "Fraud Complaint": ["fraud", "scam", "unauthorized"],
    "Billing Issue": ["charged", "payment", "bill", "refund"],
    "Technical Issue": ["error", "not working", "issue", "problem"],
    "General Inquiry": ["information", "details", "know about"]
}


def detect_language(text):
    try:
        return detect(text)
    except:
        return "unknown"


def analyze_sentiment(text):
    polarity = TextBlob(text).sentiment.polarity
    if polarity > 0.2:
        return "Positive"
    elif polarity < -0.2:
        return "Negative"
    else:
        return "Neutral"


def detect_intent(text):
    text_lower = text.lower()
    for intent, keywords in INTENT_KEYWORDS.items():
        for word in keywords:
            if word in text_lower:
                return intent
    return "Unknown"


def extract_entities(text):
    amounts = re.findall(r"\₹?\d+", text)
    dates = re.findall(r"\b\d{1,2}/\d{1,2}/\d{2,4}\b", text)
    return amounts + dates


def summarize_text(text):
    sentences = sent_tokenize(text)
    return " ".join(sentences[:2])  # simple extractive summary


def analyze_text(text):
    return {
        "summary": summarize_text(text),
        "detected_language": detect_language(text),
        "sentiment": analyze_sentiment(text),
        "primary_intent": detect_intent(text),
        "key_entities": extract_entities(text),
        "risk_indicators": []
    }
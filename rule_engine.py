import json


def load_config(client_id):
    with open("config.json", "r") as f:
        configs = json.load(f)
    return configs.get(client_id)


def calculate_risk(analysis, config):
    score = 0
    triggers = []

    # Sentiment based scoring
    if analysis["sentiment"] == "Negative":
        score += 0.3
        triggers.append("Negative sentiment detected")

    # Risk keyword detection
    text_combined = analysis["summary"].lower()

    for word in config["risk_keywords"]:
        if word in text_combined:
            score += 0.4
            triggers.append(f"Risk keyword detected: {word}")

    # Cap score at 1
    score = min(score, 1.0)

    escalation = score >= config["escalation_threshold"]

    return {
        "risk_score": round(score, 2),
        "risk_level": "High" if score > 0.7 else "Medium" if score > 0.4 else "Low",
        "escalation_required": escalation,
        "triggered_rules": triggers
    }


def check_compliance(analysis, config):
    violations = []

    # Simple compliance check (example)
    if analysis["primary_intent"] == "Fraud Complaint":
        violations.append("Fraud case requires supervisor notification")

    return {
        "violations_detected": violations
    }
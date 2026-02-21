import json

def load_policies(client_id):
    with open("policies.json", "r") as f:
        data = json.load(f)
    return data.get(client_id)


def evaluate_policies(agent_text, full_text, policies):
    alerts = []

    for policy in policies["policies"]:

        # Prohibited phrase by agent
        if policy["type"] == "prohibited_phrase":
            for phrase in policy["trigger_phrases"]:
                if phrase in agent_text.lower():
                    alerts.append({
                        "policy_id": policy["policy_id"],
                        "policy_name": policy["policy_name"],
                        "severity": policy["severity"],
                        "reason": f"Agent used prohibited phrase: {phrase}"
                    })

        # Risk trigger from conversation
        elif policy["type"] == "risk_phrase":
            for phrase in policy["trigger_phrases"]:
                if phrase in full_text.lower():
                    alerts.append({
                        "policy_id": policy["policy_id"],
                        "policy_name": policy["policy_name"],
                        "severity": policy["severity"],
                        "reason": f"Risk trigger detected: {phrase}"
                    })

        # Mandatory phrase missing
        elif policy["type"] == "mandatory_phrase":
            found = any(p in agent_text.lower() for p in policy["required_phrases"])
            if not found:
                alerts.append({
                    "policy_id": policy["policy_id"],
                    "policy_name": policy["policy_name"],
                    "severity": policy["severity"],
                    "reason": "Mandatory phrase missing in agent response"
                })

    return alerts

def calculate_risk_from_alerts(alerts):
    score = 0

    for alert in alerts:
        if alert["severity"] == "High":
            score += 0.5
        elif alert["severity"] == "Medium":
            score += 0.3
        else:
            score += 0.1

    score = min(score, 1.0)

    return {
        "risk_score": round(score, 2),
        "risk_level": "High" if score > 0.7 else "Medium" if score > 0.4 else "Low",
        "red_flag": score > 0.6
    }

def calculate_priority(analysis, alerts, policies):
    score = 0

    # Weight based on policy violations
    for alert in alerts:
        if alert["severity"] == "High":
            score += 5
        elif alert["severity"] == "Medium":
            score += 3
        else:
            score += 1

    # Sentiment weight
    if analysis.get("sentiment") == "Negative":
        score += 2

    # Critical keywords
    critical_keywords = ["fraud", "legal", "court", "police"]
    summary = analysis.get("summary", "").lower()
    if any(word in summary for word in critical_keywords):
        score += 5

    # Domain-specific thresholds
    thresholds = policies.get("priority_thresholds", {})

    if score >= thresholds.get("P1", 8):
        return "P1 - Critical"
    elif score >= thresholds.get("P2", 5):
        return "P2 - High"
    elif score >= thresholds.get("P3", 3):
        return "P3 - Medium"
    else:
        return "P4 - Low"
def estimate_resolution_time(analysis, policies):
    intent = analysis.get("primary_intent", "").lower()

    sla_rules = policies.get("sla_rules", {})

    for key in sla_rules:
        if key in intent:
            return {
                "estimated_resolution_hours": sla_rules[key],
                "sla_category": key
            }

    return {
        "estimated_resolution_hours": 72,
        "sla_category": "default"
    }
def detect_resolution_status(full_text):
    text = full_text.lower()

    solved_phrases = [
        "issue resolved",
        "problem solved",
        "thank you that helps",
        "it is working now",
        "thanks for resolving"
    ]

    unresolved_phrases = [
        "still not working",
        "not resolved",
        "this is unacceptable",
        "i will escalate",
        "i am not satisfied"
    ]

    for phrase in unresolved_phrases:
        if phrase in text:
            return {
                "resolved": False,
                "resolution_confidence": 0.9
            }

    for phrase in solved_phrases:
        if phrase in text:
            return {
                "resolved": True,
                "resolution_confidence": 0.9
            }

    return {
        "resolved": False,
        "resolution_confidence": 0.5
    }
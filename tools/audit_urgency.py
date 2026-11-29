import json

path = "data/train_combined_finetuning_exp3_clean.jsonl"

records = [
    json.loads(line)
    for line in open(path, encoding="utf-8")
]

# Signals that may indicate high urgency
high_urgency_signals = [
    "urgent", "urgently", "immediately", "asap", "right away",
    "today", "within 24 hours", "within 48 hours",
    "deadline", "emergency", "safety", "unsafe", "danger",
    "injury", "injured", "fire", "overheated", "melted",
    "unauthorised", "unauthorized", "fraud", "stolen",
    "chargeback", "tribunal", "lawyer", "legal action",
    "police", "report you", "complaint", "escalate",
    "supervisor", "manager", "repeatedly", "again",
    "still unresolved", "multiple times"
]

# Signals that may indicate low urgency
low_urgency_signals = [
    "no rush", "when convenient", "whenever possible",
    "just wondering", "just checking", "curious",
    "for future reference", "not urgent"
]

# Signals that may indicate human escalation
human_escalation_signals = [
    "escalate", "supervisor", "manager", "human",
    "agent", "complaint", "tribunal", "lawyer",
    "legal action", "chargeback", "police",
    "fraud", "unauthorized", "unauthorised",
    "safety", "danger", "injury", "injured",
    "repeatedly", "multiple times", "still unresolved",
    "second time", "again"
]

candidates = []

for i, record in enumerate(records, start=1):
    messages = record["messages"]
    message = messages[1]["content"]
    label = json.loads(messages[2]["content"])

    text = message.lower()

    high_signals = [
        keyword for keyword in high_urgency_signals
        if keyword in text
    ]

    low_signals = [
        keyword for keyword in low_urgency_signals
        if keyword in text
    ]

    escalation_signals = [
        keyword for keyword in human_escalation_signals
        if keyword in text
    ]

    reasons = []

    # Possible urgency inconsistencies
    if label["urgency"] == "low" and high_signals:
        reasons.append("LOW urgency but high-urgency signals detected")

    if label["urgency"] == "high" and low_signals:
        reasons.append("HIGH urgency but low-urgency signals detected")

    if label["urgency"] == "medium" and high_signals:
        reasons.append("MEDIUM urgency with possible high-urgency signals")

    # Possible human-escalation inconsistencies
    if label["needs_human"] is False and escalation_signals:
        reasons.append("needs_human=False but escalation signals detected")

    if label["needs_human"] is True and not escalation_signals:
        reasons.append("needs_human=True but no obvious escalation signal detected")

    if reasons:
        candidates.append({
            "line": i,
            "message": message,
            "label": label,
            "reasons": reasons
        })

print(f"Total dataset: {len(records)}")
print(f"Potential review candidates: {len(candidates)}")
print("=" * 80)

for item in candidates:
    print(f"\nLine: {item['line']}")
    print(f"Message: {item['message']}")
    print(f"Current label: {item['label']}")

    for reason in item["reasons"]:
        print(f"REVIEW: {reason}")

    print("-" * 80)
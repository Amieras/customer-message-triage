import json

path = "data/train_combined_finetuning_exp3_clean.jsonl"

records = [
    json.loads(line)
    for line in open(path, encoding="utf-8")
]

# Keywords that may indicate category ambiguity
review_keywords = {
    "product_fault": [
        "broken", "defective", "faulty", "damaged",
        "not working", "malfunction", "problem", "issue",
        "doesn't work", "cannot work", "can't work"
    ],
    "refund_return": [
        "refund", "return", "exchange", "money back",
        "replacement", "cancel order"
    ],
    "delivery": [
        "parcel", "package", "delivery", "courier",
        "tracking", "shipment", "shipped", "arrived",
        "late", "missing parcel"
    ],
    "payment_billing": [
        "payment", "charged", "charge", "bill",
        "billing", "paid", "transaction", "invoice"
    ],
}

candidates = []

for i, record in enumerate(records, start=1):
    messages = record["messages"]

    user_message = messages[1]["content"]
    label = json.loads(messages[2]["content"])
    category = label["category"]

    message_lower = user_message.lower()

    matched_categories = []

    for keyword_category, keywords in review_keywords.items():
        if any(keyword in message_lower for keyword in keywords):
            matched_categories.append(keyword_category)

    # Flag messages where the detected topic may overlap
    if len(matched_categories) >= 2:
        candidates.append({
            "line": i,
            "message": user_message,
            "label": label,
            "matched_topics": matched_categories
        })

print(f"Total dataset: {len(records)}")
print(f"Potentially ambiguous examples: {len(candidates)}")

print("\n" + "=" * 80)

for item in candidates[:50]:
    print(f"\nLine: {item['line']}")
    print(f"Message: {item['message']}")
    print(f"Current label: {item['label']}")
    print(f"Matched topics: {item['matched_topics']}")
    print("-" * 80)
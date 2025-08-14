import json
import matplotlib.pyplot as plt

# Load intent report JSON
with open('results/intent_report.json') as f:
    report = json.load(f)

# Filter only intents with full metric info
intent_metrics = []
for intent, metrics in report.items():
    if isinstance(metrics, dict) and "f1-score" in metrics:
        intent_metrics.append({
            "intent": intent,
            "precision": metrics.get("precision", 0),
            "recall": metrics.get("recall", 0),
            "f1": metrics.get("f1-score", 0),
            "support": metrics.get("support", 0)
        })

# Sort by F1 score (ascending)
sorted_by_f1 = sorted(intent_metrics, key=lambda x: x["f1"])

# Print 5 intents with lowest F1-score
print("🔻 5 Intents with Lowest F1-Score:")
for i in sorted_by_f1[:5]:
    print(f"- {i['intent']} | F1: {i['f1']:.2f} | Support: {i['support']}")

# Bar chart visualization
intents = [i["intent"] for i in sorted_by_f1]
f1_scores = [i["f1"] for i in sorted_by_f1]

plt.figure(figsize=(12, 6))
bars = plt.barh(intents, f1_scores, color='skyblue')
plt.xlabel("F1-Score")
plt.title("F1-Score per Intent")
plt.grid(axis='x', linestyle='--', alpha=0.7)

# Highlight low-performing bars (< 0.7)
for bar, f1 in zip(bars, f1_scores):
    if f1 < 0.7:
        bar.set_color('salmon')

plt.tight_layout()
plt.savefig("f1_per_intent.png")
plt.show()

import json

with open('results/intent_report.json') as f:
    report = json.load(f)

total_support = 0
total_correct = 0
weighted_precision = 0
weighted_recall = 0
weighted_f1 = 0

for intent, metrics in report.items():
    if not isinstance(metrics, dict):
        continue  # skip jika metrics bukan dictionary

    support = metrics.get("support", 0)
    precision = metrics.get("precision", 0)
    recall = metrics.get("recall", 0)
    f1 = metrics.get("f1-score", 0)
    confused_with = sum(metrics.get("confused_with", {}).values())

    total_support += support
    total_correct += support - confused_with

    weighted_precision += precision * support
    weighted_recall += recall * support
    weighted_f1 += f1 * support

# Final global scores
precision_total = weighted_precision / total_support
recall_total = weighted_recall / total_support
f1_total = weighted_f1 / total_support
accuracy_total = total_correct / total_support

print(f"Global Precision: {precision_total:.4f}")
print(f"Global Recall: {recall_total:.4f}")
print(f"Global F1-Score: {f1_total:.4f}")
print(f"Global Accuracy: {accuracy_total:.4f}")

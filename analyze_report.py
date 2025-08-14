import json
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
import pandas as pd

# Load JSON file
with open("results/intent_report.json", "r") as f:
    data = json.load(f)

# Extract confusion data
intents = []
conf_matrix = []

# Filter intent names (skip macro/micro/avg/accuracy keys)
for intent_name, metrics in data.items():
    if intent_name in ['accuracy', 'macro avg', 'weighted avg', 'micro avg']:
        continue
    intents.append(intent_name)

# Create a mapping from intent to index
intent2idx = {intent: idx for idx, intent in enumerate(intents)}
n_intents = len(intents)
matrix = np.zeros((n_intents, n_intents), dtype=int)

# Fill confusion matrix using 'confused_with'
for true_intent in intents:
    i = intent2idx[true_intent]
    confused_with = data[true_intent].get("confused_with", {})
    matrix[i, i] = data[true_intent]["support"] - sum(confused_with.values())
    for pred_intent, count in confused_with.items():
        if pred_intent in intent2idx:
            j = intent2idx[pred_intent]
            matrix[i, j] = count

# Normalize per row (i.e., per true label)
norm_matrix = matrix.astype(float)
row_sums = norm_matrix.sum(axis=1, keepdims=True)
norm_matrix = np.divide(norm_matrix, row_sums, where=row_sums != 0)

# Plot the normalized confusion matrix
plt.figure(figsize=(16, 14))
sns.heatmap(norm_matrix, annot=False, xticklabels=intents, yticklabels=intents, cmap="Blues", fmt=".2f")
plt.title("Normalized Confusion Matrix for Intents")
plt.xlabel("Predicted")
plt.ylabel("True")
plt.xticks(rotation=90)
plt.yticks(rotation=0)
plt.tight_layout()
plt.show()

# Optional: Show precision/recall/f1 table
print("\nClassification Metrics (excerpt):\n")
df = pd.DataFrame.from_dict({k: v for k, v in data.items() if isinstance(v, dict)}, orient='index')
print(df[['precision', 'recall', 'f1-score']].sort_values(by='f1-score', ascending=True).round(3))

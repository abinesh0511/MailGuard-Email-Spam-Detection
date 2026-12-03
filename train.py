
import os
import re
import joblib
import pandas as pd

from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    classification_report,
    confusion_matrix
)

# ==========================================
# 1. LOAD DATASET
# ==========================================

print("Loading dataset...")

df = pd.read_csv("dataset/emails.csv")

# ==========================================
# 2. DATA CLEANING
# ==========================================

print("Cleaning dataset...")

df["Subject"] = df["Subject"].fillna("")
df["Message"] = df["Message"].fillna("")

# Combine subject and message
df["Email_Text"] = (
    df["Subject"].astype(str) + " " +
    df["Message"].astype(str)
)

# Clean target labels
df["Spam/Ham"] = df["Spam/Ham"].astype(str).str.strip().str.lower()

# Keep only valid labels
df = df[df["Spam/Ham"].isin(["spam", "ham"])].copy()

# Remove empty email content
df["Email_Text"] = df["Email_Text"].str.strip()
df = df[df["Email_Text"] != ""]

# Remove duplicate email text
df = df.drop_duplicates(subset=["Email_Text"])

# Convert labels into readable categories
df["Label"] = df["Spam/Ham"].map({
    "spam": "Spam",
    "ham": "Legitimate"
})

print("\nDataset after cleaning:")
print("Total emails:", len(df))
print("\nClass distribution:")
print(df["Label"].value_counts())

# ==========================================
# 3. PREPARE FEATURES AND TARGET
# ==========================================

X = df["Email_Text"]
y = df["Spam/Ham"]

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

print("\nTraining emails:", len(X_train))
print("Testing emails:", len(X_test))

# ==========================================
# 4. DEFINE MACHINE LEARNING MODELS
# ==========================================

models = {
    "Multinomial Naive Bayes": MultinomialNB(),

    "Logistic Regression": LogisticRegression(
        max_iter=1000,
        class_weight="balanced"
    )
}

results = []
trained_models = {}

# ==========================================
# 5. TRAIN AND EVALUATE MODELS
# ==========================================

for model_name, algorithm in models.items():

    print("\n====================================")
    print("Training:", model_name)
    print("====================================")

    pipeline = Pipeline([
        (
            "tfidf",
            TfidfVectorizer(
                lowercase=True,
                stop_words="english",
                ngram_range=(1, 2),
                min_df=2,
                max_features=100000,
                sublinear_tf=True
            )
        ),
        ("classifier", algorithm)
    ])

    pipeline.fit(X_train, y_train)

    predictions = pipeline.predict(X_test)

    accuracy = accuracy_score(y_test, predictions)
    precision = precision_score(
        y_test, predictions, pos_label="spam", zero_division=0
    )
    recall = recall_score(
        y_test, predictions, pos_label="spam", zero_division=0
    )
    f1 = f1_score(
        y_test, predictions, pos_label="spam", zero_division=0
    )

    results.append({
        "Algorithm": model_name,
        "Accuracy": accuracy,
        "Spam Precision": precision,
        "Spam Recall": recall,
        "Spam F1 Score": f1
    })

    trained_models[model_name] = pipeline

    print("\nAccuracy:", round(accuracy * 100, 2), "%")
    print("Spam Precision:", round(precision * 100, 2), "%")
    print("Spam Recall:", round(recall * 100, 2), "%")
    print("Spam F1 Score:", round(f1 * 100, 2), "%")

    print("\nClassification Report:")
    print(classification_report(
        y_test,
        predictions,
        zero_division=0
    ))

    print("Confusion Matrix:")
    print(confusion_matrix(
        y_test,
        predictions,
        labels=["ham", "spam"]
    ))

# ==========================================
# 6. COMPARE MODELS
# ==========================================

results_df = pd.DataFrame(results)

results_df = results_df.sort_values(
    by="Spam F1 Score",
    ascending=False
)

print("\n========== MODEL COMPARISON ==========")
print(results_df.to_string(index=False))

os.makedirs("models", exist_ok=True)

results_df.to_csv(
    "models/model_results.csv",
    index=False
)

# ==========================================
# 7. SELECT AND SAVE BEST MODEL
# ==========================================

best_model_name = results_df.iloc[0]["Algorithm"]
best_model = trained_models[best_model_name]

model_path = "models/spam_detection_model.pkl"

joblib.dump(best_model, model_path)

print("\n========== TRAINING COMPLETED ==========")
print("Best Algorithm:", best_model_name)
print("Saved Model:", model_path)
print("Model comparison saved: models/model_results.csv")

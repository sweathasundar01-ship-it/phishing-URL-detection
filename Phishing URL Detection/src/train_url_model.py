
from pathlib import Path

import joblib
import pandas as pd

from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    classification_report,
    confusion_matrix,
)


# ============================================================
# PHISHLENS - URL-ONLY MODEL TRAINING
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent

DATASET_PATH = BASE_DIR / "dataset" / "phishingdata_clean.csv"
MODEL_DIR = BASE_DIR / "models"
MODEL_PATH = MODEL_DIR / "url_only_model.joblib"

# The nine URL features used by the URL-only model.
URL_FEATURES = [
    "having_IPhaving_IP_Address",
    "URLURL_Length",
    "Shortining_Service",
    "having_At_Symbol",
    "double_slash_redirecting",
    "Prefix_Suffix",
    "having_Sub_Domain",
    "port",
    "HTTPS_token",
]


def train_url_model():
    print("=" * 60)
    print("PHISHLENS - URL-ONLY RANDOM FOREST TRAINING")
    print("=" * 60)

    # 1. Check that the dataset exists.
    if not DATASET_PATH.exists():
        print("\nERROR: Cleaned dataset was not found.")
        print(f"Expected path: {DATASET_PATH}")
        return

    # 2. Load the dataset.
    print("\nLoading cleaned dataset...")
    df = pd.read_csv(DATASET_PATH)
    df.columns = df.columns.str.strip()

    # Remove an unnecessary index column if present.
    if "index" in df.columns:
        df = df.drop(columns=["index"])

    # 3. Validate the target column.
    if "Result" not in df.columns:
        print("ERROR: Target column 'Result' is missing.")
        return

    # 4. Check all nine required features.
    missing_features = [
        feature for feature in URL_FEATURES
        if feature not in df.columns
    ]

    if missing_features:
        print("ERROR: Required URL features are missing:")
        for feature in missing_features:
            print(f"  - {feature}")
        return

    # 5. Select only the nine URL features and target.
    X = df[URL_FEATURES].copy()
    y = df["Result"].copy()

    if X.isnull().any().any() or y.isnull().any():
        print(
            "ERROR: Missing values were found in the selected "
            "features or target. Inspect the dataset before training."
        )
        return

    unexpected_labels = set(y.unique()) - {-1, 1}

    if unexpected_labels:
        print("ERROR: Unexpected target labels:", unexpected_labels)
        print("Expected labels: -1 (phishing), 1 (legitimate).")
        return

    print(f"\nDataset records: {len(df)}")
    print(f"Selected URL features: {len(URL_FEATURES)}")
    print("\nFeatures used:")
    for feature in URL_FEATURES:
        print(f"  - {feature}")

    print("\nTarget distribution:")
    print(y.value_counts().sort_index())

    # 6. Split into training and test sets.
    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.20,
        random_state=42,
        stratify=y,
    )

    print(f"\nTraining records: {len(X_train)}")
    print(f"Testing records: {len(X_test)}")

    # 7. Configure the Random Forest classifier.
    model = RandomForestClassifier(
        n_estimators=100,
        class_weight="balanced",
        random_state=42,
        n_jobs=-1,
    )

    # 8. Train the model.
    print("\nTraining URL-only model...")
    model.fit(X_train, y_train)

    # 9. Evaluate on the held-out test set.
    predictions = model.predict(X_test)

    accuracy = accuracy_score(y_test, predictions)

    # Label -1 represents phishing in this project.
    precision = precision_score(
        y_test,
        predictions,
        pos_label=-1,
        zero_division=0,
    )

    recall = recall_score(
        y_test,
        predictions,
        pos_label=-1,
        zero_division=0,
    )

    f1 = f1_score(
        y_test,
        predictions,
        pos_label=-1,
        zero_division=0,
    )

    print("\n" + "=" * 60)
    print("URL-ONLY MODEL EVALUATION")
    print("=" * 60)
    print(f"Accuracy:  {accuracy:.4f}")
    print(f"Precision: {precision:.4f}")
    print(f"Recall:    {recall:.4f}")
    print(f"F1-score:  {f1:.4f}")

    print("\nClassification report:")
    print(
        classification_report(
            y_test,
            predictions,
            labels=[-1, 1],
            target_names=["Phishing", "Legitimate"],
            zero_division=0,
        )
    )

    print("Confusion matrix (labels: -1, 1):")
    print(
        confusion_matrix(
            y_test,
            predictions,
            labels=[-1, 1],
        )
    )

    # 10. Save the URL-only model for the dashboard.
    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, MODEL_PATH)

    print("\nTraining completed successfully.")
    print(f"Saved URL-only model to:\n{MODEL_PATH}")
    print("The full-feature model was not changed.")
    print("=" * 60)


if __name__ == "__main__":
    train_url_model()

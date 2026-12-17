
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
# PHISHLENS - FULL DATASET MODEL TRAINING
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent

DATASET_PATH = BASE_DIR / "dataset" / "phishingdata_clean.csv"
MODEL_DIR = BASE_DIR / "models"
MODEL_PATH = MODEL_DIR / "random_forest_model.joblib"


def train_model():
    print("=" * 60)
    print("PHISHLENS - RANDOM FOREST MODEL TRAINING")
    print("=" * 60)

    # 1. Check that the dataset exists
    if not DATASET_PATH.exists():
        print("\nERROR: Cleaned dataset not found.")
        print(f"Expected location: {DATASET_PATH}")
        return

    # 2. Load the cleaned dataset
    print("\nLoading dataset...")
    df = pd.read_csv(DATASET_PATH)

    # Remove accidental whitespace from column names
    df.columns = df.columns.str.strip()

    # Remove an unnecessary index column, if present
    if "index" in df.columns:
        df = df.drop(columns=["index"])

    # 3. Check the target column
    if "Result" not in df.columns:
        print("ERROR: Target column 'Result' is missing.")
        return

    # Check for missing values
    if df.isnull().any().any():
        print(
            "ERROR: Dataset contains missing values. "
            "Please inspect the dataset before training."
        )
        print(df.isnull().sum()[df.isnull().sum() > 0])
        return

    # Separate input features and target labels
    X = df.drop(columns=["Result"])
    y = df["Result"]

    # Confirm the expected target labels
    unexpected_labels = set(y.unique()) - {-1, 1}

    if unexpected_labels:
        print(
            "ERROR: Unexpected target labels found:",
            unexpected_labels,
        )
        print("Expected labels are -1 (phishing) and 1 (legitimate).")
        return

    print(f"\nDataset records: {len(df)}")
    print(f"Input features: {X.shape[1]}")
    print("\nTarget label distribution:")
    print(y.value_counts().sort_index())

    # 4. Split data into training and testing sets
    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.20,
        random_state=42,
        stratify=y,
    )

    print(f"\nTraining records: {len(X_train)}")
    print(f"Testing records: {len(X_test)}")

    # 5. Create the Random Forest model
    print("\nTraining Random Forest model...")

    model = RandomForestClassifier(
        n_estimators=100,
        class_weight="balanced",
        random_state=42,
        n_jobs=-1,
    )

    # 6. Train the model
    model.fit(X_train, y_train)

    # 7. Generate predictions on the held-out test set
    y_pred = model.predict(X_test)

    # 8. Calculate evaluation metrics
    accuracy = accuracy_score(y_test, y_pred)

    precision = precision_score(
        y_test,
        y_pred,
        pos_label=-1,
        zero_division=0,
    )

    recall = recall_score(
        y_test,
        y_pred,
        pos_label=-1,
        zero_division=0,
    )

    f1 = f1_score(
        y_test,
        y_pred,
        pos_label=-1,
        zero_division=0,
    )

    print("\n" + "=" * 60)
    print("MODEL EVALUATION RESULTS")
    print("=" * 60)

    print(f"Accuracy:  {accuracy:.4f}")
    print(f"Precision: {precision:.4f}")
    print(f"Recall:    {recall:.4f}")
    print(f"F1-score:  {f1:.4f}")

    print("\nClassification report:")
    print(
        classification_report(
            y_test,
            y_pred,
            labels=[-1, 1],
            target_names=["Phishing", "Legitimate"],
            zero_division=0,
        )
    )

    print("Confusion matrix (labels: -1, 1):")
    print(confusion_matrix(y_test, y_pred, labels=[-1, 1]))

    # 9. Save the trained full-feature model
    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, MODEL_PATH)

    print("\nTraining completed successfully.")
    print(f"Saved model to:\n{MODEL_PATH}")
    print("\nThis script does not overwrite url_only_model.joblib.")
    print("=" * 60)


if __name__ == "__main__":
    train_model()

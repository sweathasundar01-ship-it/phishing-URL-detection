
from pathlib import Path
import sys

import joblib
import pandas as pd


# ============================================================
# PHISHLENS - MODEL PREDICTION TEST
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent
SRC_DIR = BASE_DIR / "src"
MODEL_PATH = BASE_DIR / "models" / "url_only_model.joblib"

if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

try:
    from url_analyzer import extract_url_features
except ImportError as exc:
    print("ERROR: Could not import the URL feature extractor.")
    print(exc)
    sys.exit(1)


def prepare_features(url, model):
    """Extract URL features and arrange them for the trained model."""

    extracted = extract_url_features(url)

    # Display extracted values for debugging.
    print("\nExtracted feature values:")

    if isinstance(extracted, dict):
        for name, value in extracted.items():
            print(f"  {name}: {value}")

    elif isinstance(extracted, pd.Series):
        print(extracted.to_string())

    elif isinstance(extracted, pd.DataFrame):
        print(extracted.to_string(index=False))

    else:
        print(extracted)

    # Convert extracted features to a DataFrame.
    if isinstance(extracted, pd.DataFrame):
        features = extracted.copy()

    elif isinstance(extracted, pd.Series):
        features = extracted.to_frame().T

    elif isinstance(extracted, dict):
        features = pd.DataFrame([extracted])

    else:
        features = pd.DataFrame(extracted)

    # Match the feature order expected by the saved model.
    expected_features = list(
        getattr(model, "feature_names_in_", [])
    )

    if expected_features:
        missing = [
            name for name in expected_features
            if name not in features.columns
        ]

        if missing:
            raise ValueError(
                "Missing required model features: "
                + ", ".join(missing)
            )

        features = features.reindex(columns=expected_features)

    if features.empty:
        raise ValueError("No URL features were extracted.")

    if features.isnull().any().any():
        raise ValueError("Extracted features contain missing values.")

    return features


def predict_url(url, model):
    """Predict whether a URL resembles phishing or legitimate data."""

    features = prepare_features(url, model)

    prediction = model.predict(features)[0]

    # Dataset label mapping:
    # -1 = Phishing
    #  1 = Legitimate
    if str(prediction).strip() in ("-1", "-1.0"):
        classification = "PHISHING"

    elif str(prediction).strip() in ("1", "1.0"):
        classification = "LEGITIMATE"

    else:
        classification = f"UNKNOWN LABEL ({prediction})"

    confidence = None

    # Display probabilities and find the predicted class probability.
    if hasattr(model, "predict_proba"):
        probabilities = model.predict_proba(features)[0]
        classes = list(model.classes_)

        print("\nDEBUG - Raw model probabilities:")

        for label, probability in zip(classes, probabilities):
            print(f"  Class {label}: {probability:.8f}")

        matching_index = next(
            (
                i for i, label in enumerate(classes)
                if str(label) == str(prediction)
            ),
            None,
        )

        if matching_index is not None:
            confidence = float(
                probabilities[matching_index]
            ) * 100

    return classification, confidence, features


def main():
    print("=" * 60)
    print("PHISHLENS - MODEL PREDICTION TEST")
    print("=" * 60)

    # Check whether the saved model exists.
    if not MODEL_PATH.exists():
        print("\nERROR: Trained model not found.")
        print(f"Expected path: {MODEL_PATH}")
        print("Train the URL-only model before running this test.")
        return

    # Load the saved model.
    try:
        model = joblib.load(MODEL_PATH)

    except Exception as exc:
        print("\nERROR: Could not load the trained model.")
        print(exc)
        return

    print("\nModel loaded successfully.")
    print(f"Model file: {MODEL_PATH.name}")

    if hasattr(model, "feature_names_in_"):
        print(f"Expected features: {len(model.feature_names_in_)}")

    # Benign demonstration URLs.
    # Predictions are not guaranteed to be correct.
    test_urls = [
        "https://example.com",
        "https://example.org",
        "https://www.python.org",
    ]

    print("\nRunning prediction tests...\n")

    passed = 0
    failed = 0

    for number, url in enumerate(test_urls, start=1):
        print("\n" + "-" * 60)
        print(f"Test {number}")
        print(f"URL: {url}")

        try:
            classification, confidence, features = predict_url(
                url, model
            )

            print(f"\nPrediction: {classification}")

            if confidence is not None:
                print(
                    "Model-estimated confidence: "
                    f"{confidence:.2f}%"
                )
            else:
                print("Model-estimated confidence: unavailable")

            print(f"Features extracted: {features.shape[1]}")
            print("Test status: PASSED")
            passed += 1

        except Exception as exc:
            print("Test status: FAILED")
            print(f"Reason: {exc}")
            failed += 1

    print("\n" + "=" * 60)
    print("TEST SUMMARY")
    print("=" * 60)
    print(f"Tests passed: {passed}")
    print(f"Tests failed: {failed}")
    print(f"Total tests: {len(test_urls)}")

    print(
        "\nNote: PASSED means the script completed the prediction. "
        "It does not guarantee that the classification is correct."
    )

    print(
        "\nSecurity note: A LEGITIMATE prediction or 100% model "
        "confidence does not prove that a website is safe."
    )


if __name__ == "__main__":
    main()
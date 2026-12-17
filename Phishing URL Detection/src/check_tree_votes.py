
from pathlib import Path
import sys

import joblib
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
MODEL_PATH = BASE_DIR / "models" / "url_only_model.joblib"

sys.path.insert(0, str(Path(__file__).resolve().parent))
from url_analyzer import extract_url_features


def main():
    model = joblib.load(MODEL_PATH)
    expected_features = list(model.feature_names_in_)

    test_urls = [
        "https://example.com",
        "https://example.org",
        "https://www.python.org",
        "http://192.168.1.1/login",
        "http://secure-account-verify.example.com/login?user=test@example.com",
    ]

    print("=" * 55)
    print("PHISHLENS - CORRECTED TREE VOTE CHECK")
    print("=" * 55)

    for url in test_urls:
        features = pd.DataFrame(
            [extract_url_features(url)]
        ).reindex(columns=expected_features)

        if features.isnull().any().any():
            print(f"\nMissing features for: {url}")
            continue

        # Individual trees use encoded class indices:
        # 0 corresponds to model class -1 (PHISHING)
        # 1 corresponds to model class  1 (LEGITIMATE)
        votes = [
            int(tree.predict(features.to_numpy())[0])
            for tree in model.estimators_
        ]

        probabilities = model.predict_proba(features)[0]

        print(f"\nURL: {url}")
        print(f"Phishing tree votes:   {votes.count(0)}/100")
        print(f"Legitimate tree votes: {votes.count(1)}/100")
        print(f"Phishing probability:  {probabilities[0] * 100:.2f}%")
        print(f"Legitimate probability: {probabilities[1] * 100:.2f}%")

    print("\nDiagnostic complete.")


if __name__ == "__main__":
    main()

from pathlib import Path
import sys

import joblib
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
MODEL_PATH = BASE_DIR / "models" / "url_only_model.joblib"

sys.path.insert(0, str(Path(__file__).resolve().parent))
from url_analyzer import extract_url_features


def main():
    model = joblib.load(MODEL_PATH)
    expected_features = list(model.feature_names_in_)

    test_urls = [
        "https://example.com",
        "https://example.org",
        "https://www.python.org",
        "http://192.168.1.1/login",
        "http://secure-account-verify.example.com/login?user=test@example.com",
    ]

    print("=" * 55)
    print("PHISHLENS - CORRECTED TREE VOTE CHECK")
    print("=" * 55)

    for url in test_urls:
        features = pd.DataFrame(
            [extract_url_features(url)]
        ).reindex(columns=expected_features)

        if features.isnull().any().any():
            print(f"\nMissing features for: {url}")
            continue

        # Individual trees use encoded class indices:
        # 0 corresponds to model class -1 (PHISHING)
        # 1 corresponds to model class  1 (LEGITIMATE)
        votes = [
            int(tree.predict(features.to_numpy())[0])
            for tree in model.estimators_
        ]

        probabilities = model.predict_proba(features)[0]

        print(f"\nURL: {url}")
        print(f"Phishing tree votes:   {votes.count(0)}/100")
        print(f"Legitimate tree votes: {votes.count(1)}/100")
        print(f"Phishing probability:  {probabilities[0] * 100:.2f}%")
        print(f"Legitimate probability: {probabilities[1] * 100:.2f}%")

    print("\nDiagnostic complete.")


if __name__ == "__main__":
    main()

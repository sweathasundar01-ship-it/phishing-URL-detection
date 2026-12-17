
from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
DATASET_PATH = BASE_DIR / "dataset" / "phishingdata_clean.csv"

FEATURES = [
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

def main():
    if not DATASET_PATH.exists():
        print(f"Dataset not found: {DATASET_PATH}")
        return

    df = pd.read_csv(DATASET_PATH)
    df.columns = df.columns.str.strip()

    print("=" * 60)
    print("PHISHLENS - URL DATASET INSPECTION")
    print("=" * 60)
    print(f"Dataset rows: {len(df)}")

    missing = [
        feature for feature in FEATURES
        if feature not in df.columns
    ]

    if missing:
        print("Missing columns:", missing)
        return

    print("\nFeature values by class:")
    for feature in FEATURES:
        print(f"\n{feature}")
        print(pd.crosstab(df[feature], df["Result"]))

    print("\nClass mapping: -1 = phishing, 1 = legitimate")
    print("\nInspection completed. No files were changed.")

if __name__ == "__main__":
    main()

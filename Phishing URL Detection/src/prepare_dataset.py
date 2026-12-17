
from pathlib import Path
import pandas as pd


# ============================================================
# PHISHLENS - DATASET PREPARATION
# ============================================================

# Project root directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Dataset file paths
INPUT_PATH = BASE_DIR / "dataset" / "PhishingData.csv"
OUTPUT_PATH = BASE_DIR / "dataset" / "phishingdata_clean.csv"


def prepare_dataset():
    print("=" * 60)
    print("PHISHLENS - DATASET PREPARATION")
    print("=" * 60)

    # Check whether the original dataset exists
    if not INPUT_PATH.exists():
        print("\nERROR: Original dataset was not found.")
        print(f"Expected location: {INPUT_PATH}")
        return

    # Load the original dataset
    print("\nLoading original dataset...")

    df = pd.read_csv(INPUT_PATH)

    print(f"Original dataset shape: {df.shape}")

    # Remove accidental spaces from column names
    df.columns = df.columns.str.strip()

    # Remove only the unnecessary index column, if present
    if "index" in df.columns:
        df = df.drop(columns=["index"])
        print("Removed the unnecessary 'index' column.")
    else:
        print("No extra 'index' column found.")

    # Confirm the target column exists
    if "Result" not in df.columns:
        print("\nERROR: Target column 'Result' was not found.")
        print("Please check the original dataset headers.")
        return

    # Report missing values without silently deleting rows
    missing_values = int(df.isnull().sum().sum())

    print(f"\nCleaned dataset shape: {df.shape}")
    print(f"Total missing values: {missing_values}")

    print("\nTarget column distribution:")
    print(df["Result"].value_counts().sort_index())

    # Save the prepared dataset
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)

    df.to_csv(OUTPUT_PATH, index=False)

    print("\nDataset preparation completed.")
    print(f"Saved dataset to:\n{OUTPUT_PATH}")
    print("=" * 60)


if __name__ == "__main__":
    prepare_dataset()

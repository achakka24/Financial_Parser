import pandas as pd
from pathlib import Path

# Reads synthetic dataset from publicly available file, this file was downloaded manually
# This method keeps two columns ("merchant", "merchant_category") and filters out unessecary columns and values
def build_merchants_dataset(input_path: str) -> None:
    input_path = Path(input_path)

    df = pd.read_csv(input_path, dtype=str)

    required_cols = ["merchant", "merchant_category"]

    merchants_df = (
        df[required_cols]
        .drop_duplicates()
        .sort_values(required_cols)
        .reset_index(drop=True)
    )

    merchants_df.to_csv(
        "data/synthetic_data/merchants_dataset.csv", index=False)


if __name__ == "__main__":
    build_merchants_dataset("data/synthetic_data/synthetic_transactions_truncated.csv")

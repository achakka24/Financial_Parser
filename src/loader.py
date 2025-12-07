from pathlib import Path
import pandas as pd

# Load a CSV file and return a pandas DataFrame with all values as strings.
# Helper Method:
def load_csv(filename):
    path = Path(filename)

    if not path.exists():
        raise FileNotFoundError(f"Transactions CSV file not found: {filename}")

    df = pd.read_csv(filename, dtype=str, keep_default_na=False)

    return df

# Convenient wrapper for loading the 'dirty' transactions CSV.
def load_transactions(path):
    df = load_csv(path)
    df.columns = df.columns.str.strip().str.lower()

    validate_required_columns(path, df)
    return df

# This method validates the input columns per columns names and length and coverts to lowercase headers
def validate_required_columns(path, df):
    REQUIRED_COLS = ["date", "merchant", "amount"]
    if (len(df.columns) != 3):
        raise ValueError(
            f"Misalligned Header and Values in Transcations CSV file:{path}")
    for col in df.columns:
        lower_case_col = col.lower()
        if lower_case_col in REQUIRED_COLS:
            continue
        else:
            raise ValueError(
                f"Missing Columns in Transcations CSV file:{path}")

# Wrapper for loading the merchant->category mapping CSV.
def load_merchant_mapping(path):
    return load_csv(path)

import argparse
import sys
import traceback
import pandas as pd
import json
from typing import Dict, Any, Optional
from src.loader import load_transactions, load_merchant_mapping
from src.normalize_dates_relaxed import normalize_date_relaxed
from src.normalize_amounts import normalize_amount
from src.normalize_merchant import normalize_merchant
from src.normalize_categories import normalize_categories
from src.report import analyze_spending_save_to_report

MERCHANTS_DATASET = "data/synthetic_data/merchants_dataset.csv"
CURRENCIES_PATH = "data/currencies.json"

# Main driver program  which orchestrates the workflow for reading dirty transcations in order to generate spending report
# Input: dirty transcation file, Output: Report file
def main(input_path: str, output_file: str):
    # Loading  dirty transaction file
    tx_df = load_transactions(input_path)

    # Loading merchant and merchant categories configuration file
    merchant_df = load_merchant_mapping(MERCHANTS_DATASET)

    # Goes throug various steps to normalize columns in dataframe and generate spending report
    normalize(tx_df, merchant_df, output_file)


# Helper method to load currency key value pairs from JSON file
def load_currency_config() -> Dict[str, Dict[str, Any]]:
    with open(CURRENCIES_PATH, "r", encoding="utf-8") as f:
        return json.load(f)

# This method iterates through all columns and normalizes(removes inconsistencies from dataframe) to generate report
def normalize(transactions_df, categories_df, output_file):

    # Removing date inconsistencies
    transactions_df['date_normalized'] = transactions_df['date'].apply(
        normalize_date_relaxed)
    
    # Reading currencies from configuration
    currency_config: Dict[str, Dict[str, Any]] = load_currency_config()

    # Removing amount inconsistencies
    transactions_df['amount_normalized'] = transactions_df['amount'].apply(
        normalize_amount,
        args=(currency_config,))

    # Creating base list of merchants
    canonical_list = categories_df['merchant'].tolist()

    # Removing inconsistencies in merchant names
    transactions_df['merchant_normalized'] = transactions_df['merchant'].apply(
        normalize_merchant,
        args=(canonical_list,))
    
    # Alligning merchant to merchant categories
    transactions_df = normalize_categories(transactions_df, categories_df)

    # Creating clean transaction file
    save_normalized_data(transactions_df)

    # Generating spending report
    analyze_spending_save_to_report(transactions_df, output_file)

    return transactions_df

# Creates clean transaction file from clean dataframe
def save_normalized_data(transactions_df):
    cols = ["date_normalized", "amount_normalized",
            "merchant_normalized", "merchant_category"]

    clean_df = transactions_df[cols].rename(columns={
        "merchant_normalized": "Merchant",
        "amount_normalized": "Amount",
        "date_normalized": "Date",
        "merchant_category": "Category"
    }).to_csv("data/transactions_clean.csv", index=False)

    return clean_df

# Helper method to parse CLI arguments
def parse_args():
    parser = argparse.ArgumentParser(
        description="Smart Financial Parser CLI"
    )

    parser.add_argument(
        "-t", "--transaction",
        required=True,
        help="Path to messy transactions CSV (e.g. data/transactions_dirty.csv)",
    )

    parser.add_argument(
        "-r", "--report",
        required=True,
        help="Path to output report file (e.g. data/report.txt)",
    )

    return parser.parse_args()

# Main method to start processing transactions
if __name__ == "__main__":
    try:
        args = parse_args()
        main(args.transaction, args.report)
    except (FileNotFoundError, ValueError) as exc:
        print(f"[ERROR] {exc}")
        sys.exit(1)
    except Exception as exc:
        print(f"[UNEXPECTED ERROR] {exc}")
        traceback.print_exc()
        sys.exit(1)

import re
from collections import defaultdict
from datetime import datetime

from dateutil import parser as dateparser
import pandas as pd

OUTPUT_FILE = "data/transactions_dirty.csv"

# Creates a dummy CSV file where the data isinconsistent.
def create_messy_csv(filename: str) -> None:
    """Step 1: Create a dummy CSV with inconsistent formats using pandas."""
    rows = [
        # date,             merchant,              amount
        ["2023-01-01",      "UBER *TRIP",          "$ 12.34"],
        ["Jan 1st 23",      "Uber Technologies",   " 12.34 USD"],
        ["01/01/2023",      "UBER EATS",           " $8.90"],
        ["2023/02/14",      "STARBUCKS 123",       "$5.00 "],
        ["14 Feb 2023",     "Starbucks Coffee",    "USD 4.50"],
        ["02-14-23",        "STARBUCKS",           " 6.00"],
        ["2023.03.01",      "Amazon Marketplace",  "$120.00"],
        ["Mar 1st, 2023",   "AMZN Mktp US*",       " 45.67"],
        ["03/02/23",        "WHOLEFDS #441",       " $30.00"],
        ["3rd March 2023",  "Whole Foods Market",  "USD 25.50"],
        ["2023-03-03",      "Netflix.com",         "$ 15.99"],
        ["03-03-23",        "NETFLIX",             "15.99 USD"],
        ["2023/03/04",      "Lyft Rideshare",      "$ 9.75"],
        ["4 Mar 23",        "LYFT *TRIP",          " 11.25 USD"],
        ["2023-03-05",      "Shell Gas Station",   "$45.00"],
        ["05/03/23",        "SHELL OIL 1234",      " USD 35.00"],
        ["2023-03-06",      "UBER *UBER EATS",     "$ 22.35"],
    ]

    df = pd.DataFrame(rows, columns=["date", "merchant", "amount"])
    df.to_csv(filename, index=False)


def main():
    create_messy_csv(OUTPUT_FILE)


if __name__ == "__main__":
    main()

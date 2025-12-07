import pandas as pd
from pathlib import Path

# Uses pandas library to calculate top spending categories (Identifies top category) and creates report file
def analyze_spending_save_to_report(transaction_df: pd.DataFrame, output_file):
    output = ""
    totals = transaction_df.groupby("merchant_category")[
        "amount_normalized"].sum().sort_values(ascending=False)

    if totals.empty:
        output += "No data to analyze.\n"
        write_to_file(output)
        return

    output += "=== Spending by Category ===\n"
    for cat, amt in totals.items():
        output += f"{cat:15s} : ${amt:0.2f}\n"

    top_category = totals.index[0]
    top_amount = totals.iloc[0]
    output += "\n=== Top Spending Category ===\n"
    output += f"{top_category} with total spend of ${top_amount:0.2f}\n"

    write_to_file(output, output_file)

# Helper method to create output file and directories if required
def write_to_file(output: str, output_file):

    path = Path(output_file)

    if path.parent and not path.parent.exists():
        path.parent.mkdir(parents=True, exist_ok=True)

    with path.open("w", encoding="utf-8") as f:
        f.write(output)

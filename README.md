# Smart Financial Parser 💰
## Palo Alto Networks – FY26 Product Intern Case Study (Option 2)

This project ingests a messy CSV of financial transactions and normalizes it into a clean dataset plus a human-readable spending report. It focuses on:

- Using leverage (pandas library and fuzzy logic) instead of 50+ if/else rules
- Being robust against weird dates, merchants, and amounts
- Testing with messy sample data and tests


### 1. Overview

Input:

A "dirty" transactions CSV, for example: data/transactions_dirty.csv, with:

- Dates in many formats, such as:
  - 2023-01-01
  - 01/01/2023
  - Jan 1st 23
  - 2023/02/14
  - Relaxed formats like:
    - Mon, 21 Jan 2017
    - September 22nd
    - 1st April 2001

- Merchant names with noise, such as:
  - UBER *TRIP
  - UBER EATS
  - Uber Technologies
  - STARBUCKS 123
  - Starbucks Coffee

- Amounts in inconsistent formats, currencies such as:
  - $ 12.34
  - 12.34 USD
  - EUR 4.50
  - 1,234.56
  - € 9.50
  - Extra spaces, mixed symbols, etc.

There are also small edge-case files (like empty or missing-column CSVs) to show how the code behaves on bad inputs.


Output:

1) Normalized CSV (for example: data/transactions_clean.csv) with columns like:

   - date_normalized
       - Format: YYYY-MM-DD or UNKNOWN_DATE
   - amount_normalized
       - Numeric float
   - merchant_normalized
       - Canonical merchant name
   - merchant_category
       - Category label or UNKNOWN

2) Report file (for example: data/report.txt) summarizing:

   - Total spend by category (sorted descending)
   - Which category had the highest spend
   - A clear "No data to analyze." message if the input is empty or invalid


### 2. Setup and Installation

Install dependencies
From the project root:

  pip install -r requirements.txt

The requirements.txt includes:

  pandas
  python-dateutil
  thefuzz
  dateparser
  unittest ( testing)


### 3. How to Run

CLI usage
From the project root:

  *python main.py -t data/transactions_dirty.csv -r data/report.txt*

What this does:

- Input
    - Loads the messy CSV (data/transactions_dirty.csv)
- Output:
  - creates data/transactions_clean.csv
  - creates text report to data/report.txt (creating directories automatically if needed)
- Logic:
    - Reads Merchant Names and Categories from data folder in csv format
    - Reads Currency details and conversion rates from data folder in json format
    - Normalizes dates, amounts, and merchants
    - Assigns merchant categories
    - Creates Spending report


###  4. Design Choices (Technical Rationale)

- Pandas for CSV loading and writing rather than manual csv loops

Rationale: Using pandas lets me load CSVs into DataFrames and apply vectorized operations (group-bys, merges, joins) instead of iterating row by row in Python. This scales better to large datasets (tens or hundreds of thousands of transactions).

- Centralized loader (src/loader.py):

Rationale: I wanted one dedicated place that deals with loading data and checking that it contains the required columns. That way, if the file is missing, empty, or has the wrong columns, the program fails fast with a clear explanation and exists gracefully with exit status 1.

- The main driver logic to orchestrate the workflow is in main.py

Rationale: I separated the core logic from how you actually run it. The main script just decides which files to read and where to write the results, so the rest of the code can focus purely on cleaning and normalizing data. This makes it easier to reuse the same logic in other contexts later (like another script, a CI job, or even a web service).


#### 4.1 Date Handling (Including Relaxed Dates)

I normalize dates in two steps, both using existing libraries instead of hand-writing a bunch of patterns.

First pass: “normal but messy” dates
I start with python-dateutil, which is good at handling common real-world variations like different separators, month names, and suffixes. This covers most dates you’d expect to see in exported CSVs without me having to maintain a long list of custom formats.

Second pass: relaxed dates
If that fails, I fall back to dateparser, which is designed for more “relaxed” inputs. This helps with things like:

- September 22nd
- Mon, 21 Jan 2017
- 1st April 2001

In other words, if the date still looks like something a human would write, I give dateparser a chance to interpret it.

Failure policy:
If both libraries fail, I don’t crash the execution. Instead, I mark the value as UNKNOWN_DATE. This keeps the row in the dataset, makes the failure obvious, and avoids silently dropping or corrupting data when the date is too ambiguous to safely interpret.

For example, my parser is not smart enough to reliably interpret a fully natural-language string like "The first Monday of April 2000". When it encounters a date that complex or ambiguous, it fails both parsing passes and falls back to UNKNOWN_DATE instead of guessing a wrong value.


#### 4.2 Amount Normalization

The amount normalization (src/normalize_amounts.py) uses regex-based cleanup:

- Strip currency symbols ($, €,) and alphabetic currency codes (USD, EUR etc.).
- Normalize whitespaces, tabs.
- Convert the remaining string to float.

Example behaviors:

- "$ 12.34"       → 12.34
- "USD 4.50"      → 4.50
- "1,234.56"      → 1234.56
- "  6.00 "       → 6.00

**Converts all currencies to USD by default for consistency**

Failure policy:
- If parsing fails or the string is empty, the amount becomes 0.00

Reasoning:
- This is intentionally lenient: the execution doesn’t die because of one bad amount.
- In a real system, suspicious values could be logged and/or a strict mode could be enabled that raises an error instead.


#### 4.3 Merchant Canonicalization

Merchant canonicalization (src/normalize_merchant.py) is done in two steps:

1) Pre-cleaning (clean_merchant_string):
   - Uppercase
   - Remove digits
   - Remove special characters and extra spaces

2) Fuzzy matching with thefuzz:
   - Compare the cleaned name to a list base names from merchants_dataset.csv.
   - Use the best fuzzy match above a tunable threshold (for example, 70).
   - If no match beats the threshold, mark merchant_normalized as UNKNOWN.

Why fuzzy matching instead of if/else chains:
- Real merchant strings are extremely noisy.
- Fuzzy matching is:
  - More expressive than manual substring checks
  - Easier to tune (adjust threshold)
  - More maintainable as the merchant set grows


#### 4.4 Categories & Reporting

Categories:

- Dervied merchant category by using config csv file, Used simple left join between normalized merchants and a mapping (merchant → category).
- Unknown merchants get merchant_category = "UNKNOWN".

Reporting (src/report.py):

- Group by merchant_category, sum amount_normalized, and sort descending.
- Print totals and highlight the top-spend category.
- If there is no data, print "No data to analyze."

The write_to_file helpers ensure parent directories are created so --report can
be any valid path.


###  5. Testing
Used Unittest librarry for functional testings.
- Postive test scenarios
- Negative test scenarios

#### Test Results:
- Command: python3 -m tests.test_financial_parser
- Output: 

    "Running test for amount_invalid

    Running test for amount_with_different_currencies

    Running test for amount_with_spaces

    Running test for date_invalid

    Running test for date_relaxed

    Running test for date_unformatted

    Running test for merchant_category_unknown

    Running test for merchant_cluster_uber

    Running test for transactions_dirty


    Ran 1 test in 1.460s
    
    OK"

- Command: Coverage report
- Output: 

    | File                           |  Stmts  |  Miss  |  Cover  |
    | ------------------------------ | :-----: | :----: | :-----: |
    | main.py                        |    58   |   14   |   76%   |
    | src/loader.py                  |    25   |    3   |   88%   |
    | src/normalize_amounts.py       |    46   |    6   |   87%   |
    | src/normalize_categories.py    |    5    |    0   |   100%  |
    | src/normalize_dates.py         |    8    |    6   |   25%   |
    | src/normalize_dates_relaxed.py |    13   |    0   |   100%  |
    | src/normalize_merchant.py      |    24   |    2   |   92%   |
    | src/report.py                  |    25   |    5   |   80%   |
    | tests/test_financial_parser.py |    21   |    1   |   95%   |
    | **TOTAL**                      | **225** | **37** | **84%** |



### 6. Methodology

**Tools Used**

- Python 3.x
  - Core language and standard library (argparse, pathlib, re, sys, traceback)

- pandas
  - CSV loading/writing
  - Grouping and joining (for categories and reporting)

- python-dateutil (dateutil.parser)
  - First-line parser for standard date formats
  - Reduces custom date-format handling

- dateparser
  - Handles relaxed / natural-language-style dates

- thefuzz
  - Fuzzy string matching for merchant canonicalization
  - Allows a tunable threshold instead of brittle string rules

- unittest
  - Standard library test framework; no extra infrastructure needed
  - Used for simple positive/negative tests on critical helpers

**Dataset Used**

I used www.kaggle.com ( publicly owned) to download credit card transactions and filtered the columns to extract Merchants and Merchat Category

**Data Generation Commands:**
- python scirpt/gen.py (generated dirty transaction file with sample data)

    -   Output File: data/transactions_dirty.csv

- python script/filter_dataset.py

    - Reads configuration from data/synthetic_data/synthetic_transactions_truncated.csv 
    - Output File: data/synthetic_data/merchants_dataset.csv


### 7. AI Usage

I used AI assistance while working on this project.

I used ChatGPT to:

- Help structure the project architecure( normalize methods)
- Draft or refine small code snippets (for example, regexes for cleaning amounts)
- Documentation editing and improvements (README.md)

How I kept ownership of the solution:

- I reviewed and edited all AI-suggested code before using it.
- I re-factored or simplified logic where it felt overcomplicated.
- I added my own edge-case handling, tests, and error messages based on running
  the code locally.
- I did not copy any complete pre-built solution for this specific assignment.


### 8. Verification Strategy

To verify the behavior (and not just trust tools/AI), I used the following steps:

Manual runs with different inputs

- Ran the CLI on:
  - transactions_dirty.csv (main messy dataset)
  - An empty CSV
  - A CSV with missing columns

- Confirmed:
  - No crashes
  - Sensible messages when the data is empty or invalid

Intermediate inspection

- Printed or logged intermediate DataFrames to confirm:
  - Dates are properly normalized or marked UNKNOWN_DATE.
  - Amounts are numeric.
  - Merchant variants map to the same canonical merchant when expected.
  - Unknown merchants/categories correctly fall back to UNKNOWN.

Unit tests

- Used small, focused tests for amount, date, merchants and category  normalization.
- Observed how strict vs. lenient behavior would change failure modes.

Reasonableness checks

- Confirmed that the top-spend category in the report matches expectations from the sample data.
- Verified that creating new output paths works (directory gets created automatically).

import re
from collections import defaultdict
import pandas as pd
from thefuzz import process

# This method uses fuzzy matching (thefuzz) to map noisy merchants to canonical names.
# This is "AI-ish" / library-based approach.
def normalize_merchant(raw_merchant: str, canonical_list: list) -> str:
    base = clean_merchant_string(raw_merchant)
    if not base:
        return "UNKNOWN"

    for canon in canonical_list:
        if canon in base:
            return canon

    best_match, score = process.extractOne(base, canonical_list)

    if score >= 70:
        return best_match

    return base

#Uppercase, strip digits and extra symbols to prepare for fuzzy matching.s
def clean_merchant_string(merchant: str) -> str:
    if pd.isna(merchant):
        return ""
    m = merchant.upper()
    m = re.sub(r"\d+", " ", m)
    m = m.replace("*", " ")
    m = re.sub(r"[^\w\s]", " ", m)
    m = re.sub(r"\s+", " ", m).strip()
    return m

import re
from typing import Dict, Any, Optional

# Try to detect the currency code from the raw text based on JSON file
def _detect_currency(
    text: str,
    currency_config: Dict[str, Dict[str, Any]],
    default_currency: str = "USD",
) -> str:

    uppered = text.upper()

    for code, meta in currency_config.items():
        # Check symbol presence
        for sym in meta.get("symbols", []):
            if sym and sym in text:
                return code

        # Check textual codes 
        for c in meta.get("codes", []):
            pattern = r"(?<![A-Z])" + re.escape(c.upper()) + r"(?![A-Z])"
            if re.search(pattern, uppered):
                return code

    return default_currency


# Normalize and convert amount to valid USD amount
def normalize_amount(raw_amount: str, currency_config: Optional[Dict[str, Dict[str, Any]]] = None) -> float:

    target_currency = "USD"

    # Handle None / NaN / non-string
    if raw_amount is None:
        return 0.00

    if not isinstance(raw_amount, str):
        raw_amount = str(raw_amount)

    # Handles all spaces
    text = raw_amount.strip()
    if not text:
        return 0.00
    # Retrive currency type from cell in dataframe
    currency_code = _detect_currency(
        text, currency_config, default_currency=target_currency)

    metadata = currency_config.get(currency_code, {})

    # Remove symbols
    for sym in metadata.get("symbols", []):
        if sym:
            text = text.replace(sym, " ")

    # Remove codes (case-insensitive)
    for c in metadata.get("codes", []):
        if c:
            text = re.sub(r"\b" + re.escape(c) + r"\b",
                          " ", text, flags=re.IGNORECASE)

    # Collapse multiple spaces
    text = re.sub(r"\s+", " ", text).strip()

    # Keep only digits, minus, dot, comma
    numeric = re.sub(r"[^0-9.,\-]", "", text)
    if not numeric:
        return 0.0

    # Normalize thousands separators and decimal point
    numeric = numeric.replace(",", "")

    # If multiple dots, treat last as decimal point
    if numeric.count(".") > 1:
        parts = numeric.split(".")
        numeric = "".join(parts[:-1]) + "." + parts[-1]

    try:
        amount = float(numeric)
    except ValueError:
        return 0.00

    # Convert to USD using rate_to_usd
    rate_to_usd = currency_config.get(
        currency_code, {}).get("rate_to_usd", 1.0)
    amount_in_usd = amount * rate_to_usd

    # Truncate to two decimal places and returns
    return float("{:.2f}".format(amount_in_usd))

import dateparser
from dateutil import parser as dateutil_parser

# This method parses messy and relaxed dates to consistent format, NLP style (realtive dates) and incorrect dates default to UNKNOWN
def normalize_date_relaxed(raw_date: str) -> str:
    s = raw_date.strip()
    try:
        dt = dateutil_parser.parse(s, dayfirst=False, yearfirst=False)
        return dt.strftime("%Y-%m-%d")
    except Exception:
        pass

    dt = dateparser.parse(s)
    if dt is not None:
        return dt.strftime("%Y-%m-%d")

    return "UNKNOWN_DATE"

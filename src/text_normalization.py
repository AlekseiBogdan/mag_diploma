import unicodedata

import pandas as pd


ZERO_WIDTH_CHARS = {
    "\u200b",
    "\u200c",
    "\u200d",
    "\ufeff",
}


def normalize_text(value: object) -> str:
    text = "" if pd.isna(value) else str(value)
    text = unicodedata.normalize("NFKC", text)
    for char in ZERO_WIDTH_CHARS:
        text = text.replace(char, "")
    return " ".join(text.split())


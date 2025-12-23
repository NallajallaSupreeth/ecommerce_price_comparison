import re

def clean_price(price_text):
    """
    Converts price string to integer.
    Example: '₹79,999' → 79999
    """
    if price_text is None:
        return None

    # Remove currency symbols and commas
    price_text = re.sub(r"[^\d]", "", price_text)

    if price_text == "":
        return None

    return int(price_text)

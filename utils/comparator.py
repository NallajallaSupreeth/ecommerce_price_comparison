def find_best_deal(products):
    """
    Finds product with lowest price.
    """
    valid_products = [p for p in products if p["price"] is not None]

    if not valid_products:
        return None

    best_product = min(valid_products, key=lambda x: x["price"])
    return best_product

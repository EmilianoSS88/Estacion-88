def commercial_round(price: float) -> int:
    """Receive the price of a product and return the rounded value to the nearest integer"""

    cents = price - int(price)

    if cents >= 0.5:

        return int(price) + 1
    
    else:
        return int(price)

def calculate_sale_price(cost: float, margin: float) -> int:
    """Receive the cost and the margin to calculate the sale price of a product"""

    sale_price = cost / max(1 - margin / 100, 0.01)

    return commercial_round(sale_price)
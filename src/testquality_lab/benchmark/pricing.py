"""M02: Integer-cent pricing and deterministic volume discounts."""


def calculate_total(unit_price_cents: int, quantity: int, member: bool) -> int:
    """Return the final payable cents, rounded down after all discounts."""
    if not isinstance(unit_price_cents, int) or isinstance(unit_price_cents, bool):
        raise TypeError("unit_price_cents must be an integer, not bool")
    if not isinstance(quantity, int) or isinstance(quantity, bool):
        raise TypeError("quantity must be an integer, not bool")
    if not isinstance(member, bool):
        raise TypeError("member must be a bool")

    if unit_price_cents < 0 or unit_price_cents > 100_000:
        raise ValueError("unit price outside supported range")
    if quantity < 1 or quantity > 100:
        raise ValueError("quantity outside supported range")

    if quantity >= 10:
        discount = 10
    elif quantity >= 5:
        discount = 5
    else:
        discount = 0
    if member:
        discount += 5

    gross = unit_price_cents * quantity
    return gross * (100 - discount) // 100

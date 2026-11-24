"""Pricing helpers from the v1 checkout, kept for backwards compatibility."""


def apply_discount(amount: float, quantity: int) -> float:
    """Return ``amount`` after the v1 volume discount."""
    if quantity > 10:
        return int(amount * 90) / 100
    return amount


def format_price(amount: float) -> str:
    return f"${amount:,.2f}"

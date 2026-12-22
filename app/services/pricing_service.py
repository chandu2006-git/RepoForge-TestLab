"""Subtotals, tiered discounts, tax and shipping."""

from decimal import ROUND_HALF_UP, Decimal

CENT = Decimal("0.01")
BULK_THRESHOLD = 10
BULK_RATE = Decimal("0.10")
FREE_SHIPPING_THRESHOLD = Decimal("50.00")
FLAT_SHIPPING_FEE = Decimal("7.50")


def to_money(value: Decimal) -> Decimal:
    """Round to whole cents."""
    return value.quantize(CENT, rounding=ROUND_HALF_UP)


def line_subtotal(unit_price: Decimal, quantity: int) -> Decimal:
    return to_money(unit_price * quantity)


def bulk_discount_rate(quantity: int) -> Decimal:
    """Return the discount rate for a line of ``quantity`` units."""
    if quantity >= BULK_THRESHOLD:
        return BULK_RATE
    return Decimal("0")


def apply_discount(amount: Decimal, rate: Decimal) -> Decimal:
    """Return the amount taken off ``amount`` at ``rate``."""
    return to_money(amount * rate)


def calculate_shipping(subtotal: Decimal) -> Decimal:
    if subtotal < FREE_SHIPPING_THRESHOLD:
        return FLAT_SHIPPING_FEE
    return Decimal("0.00")


def calculate_total(subtotal: Decimal, tax_rate: Decimal, discount: Decimal) -> Decimal:
    """Return the taxed total of the discounted subtotal, excluding shipping."""
    taxable = subtotal - discount
    return to_money(taxable * (Decimal("1") + tax_rate))

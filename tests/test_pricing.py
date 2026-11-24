"""Unit tests for pricing rules."""

from decimal import Decimal

from app.services import pricing_service


def test_line_subtotal():
    assert pricing_service.line_subtotal(Decimal("12.00"), 3) == Decimal("36.00")


def test_small_quantity_has_no_discount():
    assert pricing_service.bulk_discount_rate(2) == Decimal("0")


def test_large_quantity_is_discounted():
    assert pricing_service.bulk_discount_rate(25) == Decimal("0.10")


def test_calculate_total_applies_discount_then_tax():
    total = pricing_service.calculate_total(Decimal("100.00"), Decimal("0.08"), Decimal("10.00"))
    assert total == Decimal("97.20")


def test_shipping_fee_for_small_order():
    assert pricing_service.calculate_shipping(Decimal("20.00")) == Decimal("5.00")


def test_free_shipping_at_threshold():
    assert pricing_service.calculate_shipping(Decimal("50.00")) == Decimal("0.00")

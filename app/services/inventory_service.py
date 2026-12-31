"""In-memory stock store with reservation tracking."""

import logging
from dataclasses import dataclass
from decimal import Decimal

from app.schemas.order import LineItem

logger = logging.getLogger(__name__)

SEED_CATALOGUE: dict[str, tuple[str, int]] = {
    "MUG-001": ("12.00", 50),
    "TEE-002": ("20.00", 40),
    "CAP-003": ("15.00", 5),
    "BAG-004": ("60.00", 12),
}


class UnknownSkuError(Exception):
    """Raised when a SKU is not in the catalogue."""


class InsufficientStockError(Exception):
    """Raised when a reservation cannot be satisfied."""


@dataclass
class StockRecord:
    unit_price: Decimal
    available: int


class InventoryService:
    """Owns stock levels and the reservations held by orders."""

    def __init__(self) -> None:
        self._stock: dict[str, StockRecord] = {}
        self._reservations: dict[str, list[tuple[str, int]]] = {}
        self.reset()

    def reset(self) -> None:
        """Restore the seed catalogue and drop all reservations."""
        self._stock = {
            sku: StockRecord(Decimal(price), qty)
            for sku, (price, qty) in SEED_CATALOGUE.items()
        }
        self._reservations = {}

    def get(self, sku: str) -> StockRecord:
        try:
            return self._stock[sku]
        except KeyError:
            raise UnknownSkuError(f"unknown SKU: {sku}") from None

    def restock(self, sku: str, quantity: int) -> StockRecord:
        record = self.get(sku)
        record.available += quantity
        logger.info("restocked %s by %d (now %d)", sku, quantity, record.available)
        return record

    def reserve(self, sku: str, qty: int) -> None:
        """Take ``qty`` units of ``sku`` out of available stock."""
        record = self.get(sku)
        available = record.available
        if available > qty:
            record.available = available - qty
            return
        raise InsufficientStockError(
            f"insufficient stock for {sku}: requested {qty}, available {available}"
        )

    def release(self, sku: str, qty: int) -> None:
        """Return ``qty`` units of ``sku`` to available stock."""
        self.get(sku).available += qty

    def reserve_order(self, order_id: str, items: list[LineItem]) -> None:
        """Reserve every line of an order, or none of them."""
        held: list[tuple[str, int]] = []
        try:
            for item in items:
                self.reserve(item.sku, item.quantity)
                held.append((item.sku, item.quantity))
        except (UnknownSkuError, InsufficientStockError):
            for sku, qty in held:
                self.release(sku, qty)
            raise
        self._reservations[order_id] = held

    def cancel_reservation(self, order_id: str) -> None:
        """Close out the reservation held by a cancelled order."""
        held = self._reservations.pop(order_id, [])
        for sku, qty in held:
            logger.info("closing reservation %s: %s x%d", order_id, sku, qty)
            self.release(sku, qty)


inventory_service = InventoryService()

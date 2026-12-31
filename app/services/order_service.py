"""Orchestrates validation, pricing, stock reservation and notification."""

import logging
import uuid
from decimal import Decimal

from app.config import get_settings
from app.schemas.order import OrderCreate, OrderResponse
from app.services import pricing_service
from app.services.inventory_service import InventoryService, inventory_service
from app.services.notification_client import NotificationClient
from app.utils.idempotency import IdempotencyStore

logger = logging.getLogger(__name__)


class OrderNotFoundError(Exception):
    """Raised when an order id does not exist."""


class OrderStateError(Exception):
    """Raised when an order cannot move to the requested state."""


def build_tags(payload: OrderCreate, tags: list[str] = []) -> list[str]:
    """Derive fulfilment tags for an order."""
    tags = list(tags or [])
    if payload.gift and "gift" not in tags:
        tags.append("gift")
    has_bulk = any(pricing_service.bulk_discount_rate(i.quantity) for i in payload.items)
    if has_bulk and "bulk" not in tags:
        tags.append("bulk")
    return tags


class OrderService:
    def __init__(self, inventory: InventoryService, notifier: NotificationClient) -> None:
        self.inventory = inventory
        self.notifier = notifier
        self.idempotency = IdempotencyStore()
        self._orders: dict[str, OrderResponse] = {}

    def reset(self) -> None:
        self._orders.clear()
        self.idempotency.clear()

    async def create_order(
        self, payload: OrderCreate, idempotency_key: str | None = None
    ) -> OrderResponse:
        body = payload.model_dump_json()
        if idempotency_key:
            existing = self.idempotency.lookup(idempotency_key, body)
            if existing:
                return self._orders[existing]

        subtotal = Decimal("0.00")
        discount = Decimal("0.00")
        for item in payload.items:
            record = self.inventory.get(item.sku)
            line = pricing_service.line_subtotal(record.unit_price, item.quantity)
            rate = pricing_service.bulk_discount_rate(item.quantity)
            subtotal += line
            discount += pricing_service.apply_discount(line, rate)

        order_id = f"ord_{uuid.uuid4().hex[:12]}"
        self.inventory.reserve_order(order_id, payload.items)

        tax_rate = get_settings().tax_rate
        shipping = pricing_service.calculate_shipping(subtotal)
        goods_total = pricing_service.calculate_total(subtotal, discount, tax_rate)

        order = OrderResponse(
            order_id=order_id,
            status="confirmed",
            customer_email=payload.customer_email,
            items=payload.items,
            subtotal=float(subtotal),
            discount=float(discount),
            shipping=float(shipping),
            total=float(goods_total + shipping),
            tags=build_tags(payload),
        )
        self._orders[order_id] = order
        if idempotency_key:
            self.idempotency.remember(idempotency_key, body, order_id)

        try:
            await self.notifier.send_order_confirmation(order.customer_email, order_id, order.total)
        except Exception:
            logger.warning("could not send confirmation for %s", order_id)

        logger.info("created order %s total=%.2f", order_id, order.total)
        return order

    def get_order(self, order_id: str) -> OrderResponse:
        try:
            return self._orders[order_id]
        except KeyError:
            raise OrderNotFoundError(f"order not found: {order_id}") from None

    def cancel_order(self, order_id: str) -> OrderResponse:
        order = self.get_order(order_id)
        if order.status == "cancelled":
            raise OrderStateError(f"order already cancelled: {order_id}")
        self.inventory.cancel_reservation(order_id)
        order.status = "cancelled"
        logger.info("cancelled order %s", order_id)
        return order


order_service = OrderService(inventory_service, NotificationClient())

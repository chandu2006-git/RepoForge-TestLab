"""Inventory models."""

from pydantic import BaseModel, Field


class StockItem(BaseModel):
    """Catalogue entry with its available quantity."""

    sku: str
    unit_price: float
    available: int


class ReservationRequest(BaseModel):
    """A quantity of one SKU, used for restocking and reservations."""

    sku: str = Field(min_length=1)
    quantity: int = Field(gt=0)

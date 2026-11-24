"""Order request and response models."""

from pydantic import BaseModel, Field


class LineItem(BaseModel):
    """A single SKU and quantity on an order."""

    sku: str = Field(min_length=1)
    quantity: int = Field(gt=0)


class OrderCreate(BaseModel):
    """Payload for creating an order."""

    customer_email: str = Field(pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
    items: list[LineItem] = Field(min_length=1)
    gift: bool = False


class OrderResponse(BaseModel):
    """A priced and reserved order."""

    order_id: str
    status: str
    customer_email: str
    items: list[LineItem]
    subtotal: float
    discount: float
    shipping: float
    total: float
    tags: list[str]

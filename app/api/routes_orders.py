"""Order endpoints."""

from fastapi import APIRouter, Header

from app.schemas.order import OrderCreate, OrderResponse
from app.services.order_service import order_service

router = APIRouter(prefix="/orders", tags=["orders"])


@router.post("", response_model=OrderResponse, status_code=201)
async def create_order(
    payload: OrderCreate,
    idempotency_key: str | None = Header(default=None),
) -> OrderResponse:
    return await order_service.create_order(payload, idempotency_key)


@router.get("/{order_id}", response_model=OrderResponse)
async def get_order(order_id: str) -> OrderResponse:
    return order_service.get_order(order_id)


@router.post("/{order_id}/cancel", response_model=OrderResponse)
async def cancel_order(order_id: str) -> OrderResponse:
    return order_service.cancel_order(order_id)

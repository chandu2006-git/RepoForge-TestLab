"""Inventory endpoints."""

from fastapi import APIRouter

from app.schemas.inventory import ReservationRequest, StockItem
from app.services.inventory_service import inventory_service

router = APIRouter(prefix="/inventory", tags=["inventory"])


def _to_item(sku: str) -> StockItem:
    record = inventory_service.get(sku)
    return StockItem(sku=sku, unit_price=float(record.unit_price), available=record.available)


@router.get("/{sku}", response_model=StockItem)
async def get_stock(sku: str) -> StockItem:
    return _to_item(sku)


@router.post("/restock", response_model=StockItem)
async def restock(request: ReservationRequest) -> StockItem:
    inventory_service.restock(request.sku, request.quantity)
    return _to_item(request.sku)

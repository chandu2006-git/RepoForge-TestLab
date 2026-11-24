"""FastAPI application entrypoint."""

import logging

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.api import routes_inventory, routes_orders
from app.config import get_settings
from app.services.inventory_service import InsufficientStockError, UnknownSkuError
from app.services.order_service import OrderNotFoundError, OrderStateError
from app.utils.idempotency import IdempotencyConflictError

logging.basicConfig(
    level=get_settings().log_level,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)

app = FastAPI(title="orderflow-api", version="0.4.0")
app.include_router(routes_orders.router)
app.include_router(routes_inventory.router)

ERROR_STATUS: dict[type[Exception], int] = {
    UnknownSkuError: 404,
    OrderNotFoundError: 404,
    InsufficientStockError: 409,
    OrderStateError: 409,
    IdempotencyConflictError: 409,
}


async def handle_domain_error(request: Request, exc: Exception) -> JSONResponse:
    return JSONResponse(status_code=ERROR_STATUS[type(exc)], content={"detail": str(exc)})


for error_type in ERROR_STATUS:
    app.add_exception_handler(error_type, handle_domain_error)


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}

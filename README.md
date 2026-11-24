# orderflow-api

A small order, pricing and inventory fulfillment service built with FastAPI.
All data is held in memory and resets on restart.

## Quick start

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
cp .env.example .env
uvicorn app.main:app --reload
pytest
```

## Endpoints

| Method | Path | Purpose |
|---|---|---|
| POST | `/orders` | Create an order (optional `Idempotency-Key` header) |
| GET | `/orders/{order_id}` | Fetch an order |
| POST | `/orders/{order_id}/cancel` | Cancel an order and return its stock |
| GET | `/inventory/{sku}` | Current available stock |
| POST | `/inventory/restock` | Add stock to a SKU |
| GET | `/health` | Liveness check |

```bash
curl -X POST localhost:8000/orders -H 'Content-Type: application/json' \
  -d '{"customer_email":"sam@example.com","items":[{"sku":"MUG-001","quantity":2}]}'
```

## Business rules

- **Bulk discount:** a line with 10 or more units gets 10% off that line.
- **Tax:** `ORDERFLOW_TAX_RATE` is applied to the discounted subtotal.
- **Shipping:** $7.50 when the subtotal (before discount) is under $50.00, otherwise free. Shipping is not taxed.
- **Stock:** any quantity up to and including the available amount can be ordered.
- **Tags:** each order carries only its own tags (`gift`, `bulk`).
- **Notifications:** a confirmation is sent for every new order. In `live` mode this needs `SMTP_API_KEY`; set `ORDERFLOW_NOTIFICATIONS_MODE=log` to only log it.

## Seed catalogue

| SKU | Price | Stock |
|---|---|---|
| MUG-001 | 12.00 | 50 |
| TEE-002 | 20.00 | 40 |
| CAP-003 | 15.00 | 5 |
| BAG-004 | 60.00 | 12 |

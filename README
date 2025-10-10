# InventoryBuddy

A basic inventory management API built with **FastAPI + SQLite (aiosqlite)** to explore features similar to production - eg) testing, schema validation, and strong RESTful practices.

## Features
- CRUD operations for items (`/v1/items`)
- Order creation and automatic stock decrement (`/v1/orders`)
- Restocking endpoint and low-stock listing (`/v1/restock`, `/v1/low-stock`)
- Basic pagination and caching using `cachetools.TTLCache`
- Testing with `pytest` + `fastapi.testclient`

## Quick Start

### Setup
```bash
git clone https://github.com/yourusername/inventorybuddy
cd inventorybuddy
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### Testing
```bash
rm inv.db # existing database to avoid conflict on tests
uvicorn inventorybuddy.app:app --reload
pytest -q
```

### Use
#### Add item
```bash
curl -X POST http://localhost:8000/v1/items \
 -H "Content-Type: application/json" \
 -d '{"sku":"BURGER-1","name":"Cheeseburger","price_cents":1200,"quantity":6,"reorder_threshold":5}'
```

#### Restock
```bash
curl -X POST http://localhost:8000/v1/restock \
 -H "Content-Type: application/json" \
 -d '{"sku":"BURGER-1","qty":5}'
```

#### View low stock
```bash
curl http://localhost:8000/v1/low-stock
```

The specifications of the other endpoints can be found in the docs after hosting at http://localhost:8000/docs.

## Potential Improvements
- Better caching - this one is very basic
- Endpoint to get pages of items (exists for orders, but not items currently)
- Migrate db to something else more robust (and industry standard), like Postgres
- Login system per user








from fastapi import FastAPI
from inventorybuddy.core import db
from inventorybuddy.routes.items import router as items_router
from inventorybuddy.routes.orders import router as orders_router
from inventorybuddy.routes.inventory_extras import router as extras_router

app = FastAPI(title="InventoryBuddy",
              version="1.1.0",
              description=(
                  "Rudimentary inventory management API built wiht FastAPI. Features at this stage include "
                  "item and order management, as well as low stock/restocking endpoints."
              ),
              contact={
                  "name": "Albert Yu",
                  "url": "https://github.com/albertyu03/InventoryBuddy"
              },
)

# on app start
@app.on_event("startup")
async def startup():
    await db.init_db()

app.include_router(items_router)
app.include_router(orders_router)
app.include_router(extras_router)

# status
@app.get("/healthz")
async def healthz():
    return {"status": "ok"}


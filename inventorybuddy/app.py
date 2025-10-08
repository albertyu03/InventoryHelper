from fastapi import FastAPI
from inventorybuddy.core import db
from inventorybuddy.routes.items import router as items_router

app = FastAPI(title="InventoryBuddy")

# on app start
@app.on_event("startup")
async def startup():
    await db.init_db()

app.include_router(items_router)

# status
@app.get("/healthz")
async def healthz():
    return {"status": "ok"}


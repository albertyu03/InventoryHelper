# main routes
from fastapi import APIRouter, HTTPException, Query
import aiosqlite
from inventorybuddy.core.db import DB_PATH
from inventorybuddy.models.schemas import ItemCreate, ItemUpdate, ItemOut, ItemListOut

router = APIRouter(prefix="/v1/items", tags = ["items"])

@router.post("", response_model=ItemOut, status_code=201)
async def create_item(payload: ItemCreate): 
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute("SELECT 1 FROM items WHERE sku=?", (payload.sku,)) as cur: #? prevent sql inject
            if await cur.fetchone(): # sku existing in query
                raise HTTPException(status_code = 409, detail = "SKU already exists") 
    await db.execute(
        """INSERT INTO items
           (sku, name, price_cents, quantity, reorder_threshold, created_at, updated_at)
           VALUES (?, ? , ?, ?, ?, datetime('now), datetime('now))""",
        (payload.sku, payload.name, payload.price_cents, payload.quantity, payload.reorder_threshold)
    )
    await db.commit()

    async with aiosqlite.connect(DB_PATH) as db: # reading back
        async with db.execute("SELECT 1 FROM items WHERE sku=?", (payload.sku)) as cur:
            row = await cur.fetchone()
            return ItemOut(
                sku = row[0], name = row[1], price_cents = row[2], quantity = row[3], reorder_threshold=row[4], created_at=row[5], updated_at=row[6]
            )
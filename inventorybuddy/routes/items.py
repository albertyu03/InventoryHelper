# main routes
from fastapi import APIRouter, HTTPException, Query
import aiosqlite
from inventorybuddy.core.db import DB_PATH
from inventorybuddy.models.schemas import ItemCreate, ItemUpdate, ItemOut

# status code:
# 201 - Created, 404 - Not Found, 409 - Conflict, 204 - Deleted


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
            VALUES (?, ? , ?, ?, ?, datetime('now'), datetime('now'))""",
            (payload.sku, payload.name, payload.price_cents, payload.quantity, payload.reorder_threshold)
        )
        await db.commit()

        async with db.execute(
            """
            SELECT sku, name, price_cents, quantity, reorder_threshold, created_at, updated_at
            FROM items where sku=?
            """,
            (payload.sku,),
        ) as cur:
            row = await cur.fetchone()
            return ItemOut(
                sku = row[0], name = row[1], price_cents = row[2], quantity = row[3], reorder_threshold=row[4], created_at=row[5], updated_at=row[6]
        )
    

@router.get("/{sku}", response_model=ItemOut)
async def get_item(sku: str):
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute("""SELECT sku, name, price_cents, quantity, reorder_threshold, created_at, updated_at
                            FROM items WHERE sku=?""", (sku,)) as cur:
            row = await cur.fetchone()

            if not row:
                raise HTTPException(status_code=404, detail="Item not found")
                
            return ItemOut(
                sku=row[0],
                name=row[1],
                price_cents=row[2],
                quantity=row[3],
                reorder_threshold=row[4],
                created_at=row[5],
                updated_at=row[6]
            )

@router.patch("/{sku}", response_model=ItemOut)
async def update_item(sku: str, payload: ItemUpdate):
    fields, values = [], []

    if payload.name is not None:
        fields.append("name = ?")
        values.append(payload.name)
    if payload.price_cents is not None:
        fields.append("price_cents = ?")
        values.append(payload.price_cents)
    if payload.reorder_threshold is not None:
        fields.append("reorder_threshold = ?")
        values.append(payload.reorder_threshold)

    if not fields: # nothing to update
        raise HTTPException(status_code=400, detail="nothing to update")
    
    set_clause = ", ".join(fields) + ", updated_at = datetime('now')"
    values.append(sku)

    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute("SELECT 1 FROM items WHERE sku=?", (sku,)) as cur:
            if not await cur.fetchone():
                raise HTTPException(status_code=404, detail="Item not found")
        
        await db.execute(f"UPDATE items SET {set_clause} WHERE sku=?", tuple(values))
        await db.commit()
    
        return await get_item(sku)

@router.delete("/{sku}", status_code=204)
async def delete_item(sku: str):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("DELETE FROM items WHERE sku=?", (sku,))
        await db.commit()
    return None


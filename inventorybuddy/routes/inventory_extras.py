from fastapi import APIRouter, HTTPException, Query
import aiosqlite
from cachetools import TTLCache
from typing import Optional, List

from inventorybuddy.core.db import DB_PATH
from inventorybuddy.models.schemas import RestockCreate, RestockOut, LowStockOut, ItemOut

router = APIRouter(prefix="/v1", tags=["Inventory"])

#experimenting with caching --> 128 entires, 5s TTL so we don't hit entire table every time restock
low_stock_cache = TTLCache(maxsize=128, ttl=5)

def row_to_item(row):
    return ItemOut(sku=row[0], name=row[1], price_cents=row[2], quantity=row[3], reorder_threshold=row[4], created_at=row[5], updated_at=row[6])

@router.post("/restock", response_model=RestockOut, status_code=200)
async def restock(payload: RestockCreate):
    sku, qty = payload.sku, payload.qty
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute(
            """
            SELECT quantity FROM items WHERE sku=?
            """,
            (sku,)
        ) as cur:
            row = await cur.fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Item not found")
        
        await db.execute(
            "UPDATE items SET quantity = quantity + ?, updated_at = datetime('now') WHERE sku=?",
            (qty, sku),
        )
        await db.commit()

        # read back 
        async with db.execute(
            "SELECT quantity, updated_at FROM items WHERE sku=?",
            (sku,)
        ) as cur:
            quant_row = await cur.fetchone() 
            new_quant, updated_at = quant_row[0], quant_row[1]
        
        low_stock_cache.clear() # update invalidates cache

        return RestockOut(sku=sku, new_quantity=new_quant, updated_at=updated_at)

@router.get("/low-stock", response_model=LowStockOut)
async def low_stock(
    threshold: Optional[int] = Query(default=None, ge=0, description="Reorder threshold override"),
    page: int = 1,
    limit:int = 20, # per page
):
    cache_key = f"low-stock:{threshold}:{page}:{limit}"
    if cache_key in low_stock_cache:
        return low_stock_cache[cache_key]
    
    offset = max(page - 1, 0) * max(1, limit)

    if threshold is None:
        where = "quantity <= reorder_threshold"
        params_count: tuple = ()
        params_rows: tuple = (limit, offset)
    else:
        where = "quantity <= ?"
        params_count = (threshold,)
        params_rows = (threshold, limit, offset)
    count_sql = f"SELECT COUNT(*) FROM items WHERE {where}"
    rows_sql = f"""
        SELECT sku, name, price_cents, quantity, reorder_threshold, created_at, updated_at FROM items
        WHERE {where}
        ORDER BY quantity ASC, created_at ASC
        LIMIT ? OFFSET ?
    """

    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute(count_sql, params_count) as cur:
            total = (await cur.fetchone())[0]
        async with db.execute(rows_sql, params_rows) as cur:
            rows = await cur.fetchall()
    
    result = LowStockOut(count=total, items=[row_to_item(i) for i in rows])
    low_stock_cache[cache_key] = result
    return result
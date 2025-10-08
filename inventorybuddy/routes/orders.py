# main routes
from fastapi import APIRouter, HTTPException, Query
import aiosqlite
from inventorybuddy.core.db import DB_PATH
from inventorybuddy.models.schemas import OrderCreate, OrderOut, OrderListOut
from typing import Optional

# status code:
# 201 - Created, 404 - Not Found, 409 - Conflict, 204 - Deleted


router = APIRouter(prefix="/v1/orders", tags = ["orders"])

def row_to_order(row):
    return OrderOut(id=row[0], sku=row[1], qty=row[2], total_cents=row[3], created_at=row[4])

@router.post("", response_model=OrderOut, status_code=201)
async def create_order(payload: OrderCreate):
    async with aiosqlite.connect(DB_PATH) as db:
        sku, qty = payload.sku, payload.qty

        async with db.execute(
            """
            SELECT price_cents, quantity FROM items WHERE sku=?
            """, 
            (sku,)
        ) as cur:
            row = await cur.fetchone() # top
        
        price_cents, stock = row
        if(stock < qty):
            raise HTTPException(
                status_code=409, detail={"error": "insufficient stock", "available": stock, "needed": qty}
            )
        
        total_price = price_cents * qty
        
        # update
        await db.execute("BEGIN") # atomic, will execute all together
        try:
            await db.execute(
                """
                UPDATE items SET quantity = quantity - ?, updated_at = datetime('now') WHERE sku = ? AND quantity >= ?
                """,
                (qty, sku, qty),
            )
            async with db.execute("SELECT changes()") as cur:
                changed = (await cur.fetchone())[0] # how many rows were updated
            if changed == 0:
                await db.execute("ROLLBACK") # undo all transactions
                raise HTTPException(
                    status_code=409, detail={"error": "insufficient stock", "available": stock, "needed": qty}
                )
            
            await db.execute(
                """
                INSERT INTO orders (sku, qty, total_cents, created_at) VALUES (?, ?, ?, datetime('now'))
                """,
                (sku, qty, total_price), 
            )

            # get row id
            async with db.execute("SELECT last_insert_rowid()") as cur:
                order_id = (await cur.fetchone())[0]
            
            await db.execute("COMMIT") # finalizes action
        except Exception:
            await db.execute("ROLLBACK")
            raise
    
        # read order
        async with db.execute("""
            SELECT id, sku, qty, total_cents, created_at FROM orders WHERE id=?
                              """, 
            (order_id,),
        ) as cur:
            row = await cur.fetchone()
            return row_to_order(row)        
        

@router.get("", response_model=OrderListOut)
async def list_orders(
    sku: Optional[str] = None,
    page: int = 1,
    limit: int = 20
):
    offset = max(page - 1, 0) * max(1, limit) # getting page x of orders with some limit, optinal sku
    
    # will calc total matching rows in db
    async with aiosqlite.connect(DB_PATH) as db:
        if sku:
            async with db.execute(
                """
                SELECT id, sku, qty, total_cents, created_at FROM orders
                WHERE sku=? ORDER BY created_at DESC LIMIT ? OFFSET ?
                """,
                (sku, limit, offset),
            ) as cur:
                rows = await cur.fetchall()
            async with db.execute("SELECT COUNT(*) FROM orders WHERE sku=?", (sku,)) as cur:
                total = (await cur.fetchone())[0]
        else:
            async with db.execute(
                """
                SELECT id, sku, qty, total_cents, created_at FROM orders 
                ORDER BY created_at DESC LIMIT ? OFFSET ?
                """,
                (limit, offset),
            ) as cur:
                rows = await cur.fetchall()
            async with db.execute("SELECT COUNT(*) FROM orders") as cur:
                total = (await cur.fetchone())[0]
        
    return OrderListOut(count=total, orders=[row_to_order(i) for i in rows])
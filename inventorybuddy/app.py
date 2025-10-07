from fastapi import FastAPI
from inventorybuddy.core import db

app = FastAPI()

# on app start
@app.on_event("startup")
async def startup():
    await db.init_db()

# status
@app.get("/healthz")
async def healthz():
    return {"status": "ok"}


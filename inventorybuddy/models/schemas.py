from pydantic import BaseModel, Field
from typing import Optional, List

# items

class ItemCreate(BaseModel):
    sku: str = Field(min_length = 1, max_length = 64)
    name: str = Field(min_length = 1, max_length = 128)
    price_cents: int = Field(ge = 0)
    quantity: int = Field(ge = 0)
    reorder_threshold: int = Field(ge = 0, default = 5)

# patch request (what is updatable)
class ItemUpdate(BaseModel):
    name: Optional[str] = Field(default = None, max_length = 128)
    price_cents: Optional[int] = Field(default = None, ge = 0)
    reorder_threshold: Optional[int] = Field(default = None, ge = 0)

class ItemOut(BaseModel):
    sku: str
    name: str
    price_cents: int
    quantity: int
    reorder_threshold: int
    created_at: str
    updated_at: str

class OrderCreate(BaseModel):
    sku: str
    qty: int = Field(gt = 0)

class OrderOut(BaseModel):
    id: int
    sku: str
    qty: int
    total_cents: int
    created_at: str

class OrderListOut(BaseModel):
    count: int
    order: List[OrderOut]

class RestockCreate(BaseModel):
    sku: str
    qty: int = Field(gt=0)

class RestockOut(BaseModel):
    sku: str
    new_quantity: int
    updated_at: str

class LowStockOut(BaseModel):
    count: int
    items: List[ItemOut]
    
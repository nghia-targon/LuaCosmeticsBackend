from typing import List, Optional

from pydantic import BaseModel


class OrderItemCreate(BaseModel):
    product_id: int
    product_name: str
    product_image: str
    product_price: int
    quantity: int
    subtotal: int


class OrderCreate(BaseModel):
    customer_name: str
    phone: str
    email: Optional[str] = None

    province: str
    district: str
    ward: str
    street_address: str

    payment_method: Optional[str] = "cod"

    subtotal: int
    shipping_fee: Optional[int] = 30000
    total_amount: int

    items: List[OrderItemCreate]


class OrderStatusUpdate(BaseModel):
    status: str


class OrderUpdate(BaseModel):
    customer_name: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None

    province: Optional[str] = None
    district: Optional[str] = None
    ward: Optional[str] = None
    street_address: Optional[str] = None

    payment_method: Optional[str] = None
    subtotal: Optional[int] = None
    shipping_fee: Optional[int] = None
    total_amount: Optional[int] = None


class AdminStats(BaseModel):
    users: int
    orders: int
    categories: int
    brands: int


class OrderRead(OrderCreate):
    id: int
    status: str
    created_at: str
    updated_at: str

    class Config:
        orm_mode = True

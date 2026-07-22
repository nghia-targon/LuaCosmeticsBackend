from fastapi import APIRouter, HTTPException

from app.schemas.order_schema import OrderCreate, OrderRead
from app.repositories.order_repository import OrderRepository

router = APIRouter(prefix="/orders", tags=["orders"])
repo = OrderRepository()


@router.post("/", response_model=OrderRead)
def create_order(order_in: OrderCreate):
    try:
        order = repo.create_order(order_in.dict())
        if not order:
            raise HTTPException(status_code=500, detail="Failed to create order")
        return order
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc

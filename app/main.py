from fastapi import FastAPI
from app.controllers.admin_controller import router as admin_router
from app.controllers.auth_controller import router as auth_router
from app.controllers.brand_controller import router as brand_router
from app.controllers.category_controller import router as category_router
from app.controllers.product_controller import router as product_router
from app.controllers.user_controller import router as user_router
from app.controllers.order_controller import router as order_router
from app.db import init_db

app = FastAPI(title="FastAPI MVC Example", version="0.1.0")

@app.on_event("startup")
def on_startup():
    init_db()

app.include_router(auth_router)
app.include_router(user_router)
app.include_router(category_router)
app.include_router(brand_router)
app.include_router(product_router)
app.include_router(admin_router)
app.include_router(order_router)

@app.get("/")
def health_check():
    return {"status": "ok", "message": "FastAPI MVC application is running"}

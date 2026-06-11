from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.database import engine, Base
from app.routers import auth, users, warehouse, sku, inbound, outbound, inventory, picking, dashboard

Base.metadata.create_all(bind=engine)

app = FastAPI(title="智能仓储 WMS", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/api/auth", tags=["认证"])
app.include_router(users.router, prefix="/api/users", tags=["用户"])
app.include_router(warehouse.router, prefix="/api/warehouse", tags=["仓库"])
app.include_router(sku.router, prefix="/api/skus", tags=["SKU"])
app.include_router(inbound.router, prefix="/api/inbound", tags=["入库"])
app.include_router(outbound.router, prefix="/api/outbound", tags=["出库"])
app.include_router(inventory.router, prefix="/api/inventory", tags=["库存"])
app.include_router(picking.router, prefix="/api/picking", tags=["拣货"])
app.include_router(dashboard.router, prefix="/api/dashboard", tags=["看板"])

@app.get("/")
def root():
    return {"message": "智能仓储 WMS API"}

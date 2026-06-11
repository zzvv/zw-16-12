from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from app.core.database import get_db
from app.models.models import SKU
from app.schemas.schemas import SKUOut, SKUCreate, SKUUpdate
from app.routers.auth import get_current_user, require_role

router = APIRouter()

@router.get("", response_model=List[SKUOut])
def list_skus(
    skip: int = 0, limit: int = 100,
    category: Optional[str] = None,
    keyword: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    q = db.query(SKU).filter(SKU.is_active == True)
    if category:
        q = q.filter(SKU.category == category)
    if keyword:
        q = q.filter(SKU.name.contains(keyword) | SKU.code.contains(keyword))
    return q.offset(skip).limit(limit).all()

@router.post("", response_model=SKUOut)
def create_sku(data: SKUCreate, db: Session = Depends(get_db), _: SKU = require_role("admin", "warehouse_keeper")):
    if db.query(SKU).filter(SKU.code == data.code).first():
        raise HTTPException(status_code=400, detail="SKU编码已存在")
    if data.barcode and db.query(SKU).filter(SKU.barcode == data.barcode).first():
        raise HTTPException(status_code=400, detail="条码已存在")
    sku = SKU(**data.dict())
    db.add(sku)
    db.commit()
    db.refresh(sku)
    return sku

@router.get("/{sku_id}", response_model=SKUOut)
def get_sku(sku_id: int, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    sku = db.query(SKU).filter(SKU.id == sku_id, SKU.is_active == True).first()
    if not sku:
        raise HTTPException(status_code=404, detail="SKU不存在")
    return sku

@router.put("/{sku_id}", response_model=SKUOut)
def update_sku(sku_id: int, data: SKUUpdate, db: Session = Depends(get_db), _: SKU = require_role("admin", "warehouse_keeper")):
    sku = db.query(SKU).filter(SKU.id == sku_id).first()
    if not sku:
        raise HTTPException(status_code=404, detail="SKU不存在")
    for field, value in data.dict(exclude_unset=True).items():
        setattr(sku, field, value)
    db.commit()
    db.refresh(sku)
    return sku

@router.delete("/{sku_id}")
def delete_sku(sku_id: int, db: Session = Depends(get_db), _: SKU = require_role("admin")):
    sku = db.query(SKU).filter(SKU.id == sku_id).first()
    if not sku:
        raise HTTPException(status_code=404, detail="SKU不存在")
    sku.is_active = False
    db.commit()
    return {"message": "SKU已禁用"}

@router.get("/categories/list")
def get_categories(db: Session = Depends(get_db)):
    cats = db.query(SKU.category).filter(SKU.is_active == True).distinct().all()
    return [c[0] for c in cats if c[0]]

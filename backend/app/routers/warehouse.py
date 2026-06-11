from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from app.core.database import get_db
from app.models.models import WarehouseArea
from app.schemas.schemas import WarehouseAreaOut, WarehouseAreaCreate
from app.routers.auth import get_current_user, require_role

router = APIRouter()

@router.get("/areas", response_model=List[WarehouseAreaOut])
def list_areas(zone: Optional[str] = None, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    q = db.query(WarehouseArea).filter(WarehouseArea.is_active == True)
    if zone:
        q = q.filter(WarehouseArea.zone == zone)
    return q.all()

@router.post("/areas", response_model=WarehouseAreaOut)
def create_area(data: WarehouseAreaCreate, db: Session = Depends(get_db), _: WarehouseArea = require_role("admin", "warehouse_keeper")):
    if db.query(WarehouseArea).filter(WarehouseArea.code == data.code).first():
        raise HTTPException(status_code=400, detail="库区编码已存在")
    area = WarehouseArea(**data.dict())
    db.add(area)
    db.commit()
    db.refresh(area)
    return area

@router.get("/areas/{area_id}", response_model=WarehouseAreaOut)
def get_area(area_id: int, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    area = db.query(WarehouseArea).filter(WarehouseArea.id == area_id, WarehouseArea.is_active == True).first()
    if not area:
        raise HTTPException(status_code=404, detail="库区不存在")
    return area

@router.put("/areas/{area_id}", response_model=WarehouseAreaOut)
def update_area(area_id: int, data: WarehouseAreaCreate, db: Session = Depends(get_db), _: WarehouseArea = require_role("admin", "warehouse_keeper")):
    area = db.query(WarehouseArea).filter(WarehouseArea.id == area_id).first()
    if not area:
        raise HTTPException(status_code=404, detail="库区不存在")
    for field, value in data.dict().items():
        setattr(area, field, value)
    db.commit()
    db.refresh(area)
    return area

@router.delete("/areas/{area_id}")
def delete_area(area_id: int, db: Session = Depends(get_db), _: WarehouseArea = require_role("admin")):
    area = db.query(WarehouseArea).filter(WarehouseArea.id == area_id).first()
    if not area:
        raise HTTPException(status_code=404, detail="库区不存在")
    area.is_active = False
    db.commit()
    return {"message": "库区已禁用"}

@router.get("/zones")
def get_zones():
    return [
        {"value": "receiving", "label": "收货区"},
        {"value": "storage", "label": "存储区"},
        {"value": "picking", "label": "拣货区"},
        {"value": "packing", "label": "包装区"},
        {"value": "shipping", "label": "发货区"},
        {"value": "cold", "label": "冷链区"},
        {"value": "dangerous", "label": "危险品区"},
    ]

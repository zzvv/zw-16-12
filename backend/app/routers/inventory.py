from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime, timedelta
from app.core.database import get_db
from app.models.models import Inventory, SKU, WarehouseArea, StockLog
from app.schemas.schemas import InventoryOut, InventoryMove
from app.routers.auth import get_current_user, require_role

router = APIRouter()

@router.get("", response_model=List[InventoryOut])
def list_inventory(
    skip: int = 0, limit: int = 100,
    sku_id: Optional[int] = None,
    location_id: Optional[int] = None,
    batch_no: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    q = db.query(Inventory)
    if sku_id:
        q = q.filter(Inventory.sku_id == sku_id)
    if location_id:
        q = q.filter(Inventory.location_id == location_id)
    if batch_no:
        q = q.filter(Inventory.batch_no.contains(batch_no))
    return q.offset(skip).limit(limit).all()

@router.post("/move")
def move_inventory(data: InventoryMove, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    inv = db.query(Inventory).filter(
        Inventory.sku_id == data.sku_id,
        Inventory.location_id == data.from_location_id,
        Inventory.batch_no == data.batch_no,
        Inventory.available_qty >= data.qty,
    ).first()
    if not inv:
        raise HTTPException(status_code=400, detail="库存不足或批次不存在")

    # Deduct from source
    before_src = inv.quantity
    inv.quantity -= data.qty
    inv.available_qty -= data.qty

    # Add to destination
    dest = db.query(Inventory).filter(
        Inventory.sku_id == data.sku_id,
        Inventory.location_id == data.to_location_id,
        Inventory.batch_no == data.batch_no,
    ).first()
    if dest:
        before_dest = dest.quantity
        dest.quantity += data.qty
        dest.available_qty += data.qty
    else:
        before_dest = 0
        dest = Inventory(
            sku_id=data.sku_id,
            location_id=data.to_location_id,
            batch_no=data.batch_no,
            quantity=data.qty,
            available_qty=data.qty,
            production_date=inv.production_date,
            expiry_date=inv.expiry_date,
        )
        db.add(dest)

    # Logs
    db.add(StockLog(
        sku_id=data.sku_id, location_id=data.from_location_id, batch_no=data.batch_no,
        change_qty=-data.qty, before_qty=before_src, after_qty=before_src - data.qty,
        biz_type="move_out", biz_no="", operator_id=current_user.id,
    ))
    db.add(StockLog(
        sku_id=data.sku_id, location_id=data.to_location_id, batch_no=data.batch_no,
        change_qty=data.qty, before_qty=before_dest, after_qty=before_dest + data.qty,
        biz_type="move_in", biz_no="", operator_id=current_user.id,
    ))
    db.commit()
    return {"message": "移库完成"}

@router.get("/logs")
def get_logs(
    skip: int = 0, limit: int = 100,
    sku_id: Optional[int] = None,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    q = db.query(StockLog).order_by(StockLog.created_at.desc())
    if sku_id:
        q = q.filter(StockLog.sku_id == sku_id)
    return q.offset(skip).limit(limit).all()

@router.get("/expiry-warning")
def expiry_warning(db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    warn_date = datetime.now() + timedelta(days=7)
    return db.query(Inventory).filter(
        Inventory.expiry_date <= warn_date,
        Inventory.expiry_date >= datetime.now(),
        Inventory.quantity > 0,
    ).order_by(Inventory.expiry_date.asc()).all()

@router.get("/low-stock")
def low_stock(threshold: Optional[int] = None, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    from sqlalchemy import func, and_, coalesce
    inv_subq = db.query(
        Inventory.sku_id,
        func.sum(Inventory.available_qty).label("total_avail")
    ).group_by(Inventory.sku_id).subquery()

    q = db.query(
        SKU.id.label("sku_id"),
        coalesce(inv_subq.c.total_avail, 0).label("total_avail"),
        SKU.low_stock_threshold
    ).outerjoin(
        inv_subq, inv_subq.c.sku_id == SKU.id
    ).filter(
        and_(
            SKU.is_active == True,
            SKU.low_stock_threshold > 0
        )
    )

    if threshold is not None:
        q = q.filter(coalesce(inv_subq.c.total_avail, 0) < threshold)
    else:
        q = q.filter(coalesce(inv_subq.c.total_avail, 0) < SKU.low_stock_threshold)

    rows = q.order_by(
        (SKU.low_stock_threshold - coalesce(inv_subq.c.total_avail, 0)).desc()
    ).all()

    return [
        {
            "sku_id": r.sku_id,
            "sku": db.query(SKU).filter(SKU.id == r.sku_id).first(),
            "total_available": int(r.total_avail),
            "threshold": r.low_stock_threshold,
            "suggested_qty": max(r.low_stock_threshold - int(r.total_avail), 1),
        }
        for r in rows
    ]

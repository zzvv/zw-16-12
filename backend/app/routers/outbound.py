from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
from app.core.database import get_db
from app.models.models import OutboundOrder, OutboundItem, Inventory, StockLog
from app.schemas.schemas import OutboundOrderOut, OutboundOrderCreate
from app.routers.auth import get_current_user, require_role

router = APIRouter()

def gen_order_no(prefix: str, db: Session) -> str:
    now = datetime.now()
    from app.models.models import OutboundOrder as OB
    count = db.query(OB).filter(
        OB.created_at >= now.replace(hour=0, minute=0, second=0)
    ).count()
    return f"{prefix}{now.strftime('%Y%m%d')}{str(count + 1).zfill(4)}"

@router.get("", response_model=List[OutboundOrderOut])
def list_outbounds(
    skip: int = 0, limit: int = 50,
    status: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    q = db.query(OutboundOrder).order_by(OutboundOrder.created_at.desc())
    if status:
        q = q.filter(OutboundOrder.status == status)
    return q.offset(skip).limit(limit).all()

@router.post("", response_model=OutboundOrderOut)
def create_outbound(data: OutboundOrderCreate, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    order = OutboundOrder(
        order_no=gen_order_no("CK", db),
        order_type=data.order_type,
        customer=data.customer,
        reference_no=data.reference_no,
        remark=data.remark,
        operator_id=current_user.id,
        total_qty=sum(item.expected_qty for item in data.items),
    )
    db.add(order)
    db.commit()
    db.refresh(order)

    for item_data in data.items:
        # Allocate inventory (FIFO by expiry)
        invs = db.query(Inventory).filter(
            Inventory.sku_id == item_data.sku_id,
            Inventory.available_qty > 0,
        ).order_by(Inventory.expiry_date.asc().nullslast()).all()

        remaining = item_data.expected_qty
        for inv in invs:
            if remaining <= 0:
                break
            alloc = min(remaining, inv.available_qty)
            inv.available_qty -= alloc
            inv.locked_qty += alloc
            remaining -= alloc

        item = OutboundItem(
            outbound_id=order.id,
            sku_id=item_data.sku_id,
            expected_qty=item_data.expected_qty,
        )
        db.add(item)
    db.commit()
    db.refresh(order)
    return order

@router.get("/{order_id}", response_model=OutboundOrderOut)
def get_outbound(order_id: int, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    order = db.query(OutboundOrder).filter(OutboundOrder.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="出库单不存在")
    return order

@router.post("/{order_id}/ship")
def ship_outbound(order_id: int, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    order = db.query(OutboundOrder).filter(OutboundOrder.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="出库单不存在")
    if order.status == "completed":
        raise HTTPException(status_code=400, detail="出库单已完成")

    for item in order.items:
        # Find locked inventory and deduct
        invs = db.query(Inventory).filter(
            Inventory.sku_id == item.sku_id,
            Inventory.locked_qty > 0,
        ).order_by(Inventory.expiry_date.asc().nullslast()).all()

        remaining = item.expected_qty
        for inv in invs:
            if remaining <= 0:
                break
            deduct = min(remaining, inv.locked_qty)
            before = inv.quantity
            inv.locked_qty -= deduct
            inv.quantity -= deduct
            remaining -= deduct

            log = StockLog(
                sku_id=item.sku_id,
                location_id=inv.location_id,
                batch_no=inv.batch_no,
                change_qty=-deduct,
                before_qty=before,
                after_qty=before - deduct,
                biz_type="outbound",
                biz_no=order.order_no,
                operator_id=current_user.id,
            )
            db.add(log)

        item.actual_qty = item.expected_qty
        item.status = "shipped"

    order.status = "completed"
    order.completed_at = datetime.now()
    db.commit()
    return {"message": "出库完成"}

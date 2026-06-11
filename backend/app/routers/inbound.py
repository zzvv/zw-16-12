from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
from app.core.database import get_db
from app.models.models import InboundOrder, InboundItem, SKU, WarehouseArea, Inventory, StockLog
from app.schemas.schemas import InboundOrderOut, InboundOrderCreate, InboundReceive
from app.routers.auth import get_current_user, require_role

router = APIRouter()

def gen_order_no(prefix: str, db: Session) -> str:
    now = datetime.now()
    count = db.query(InboundOrder).filter(
        InboundOrder.created_at >= now.replace(hour=0, minute=0, second=0)
    ).count()
    return f"{prefix}{now.strftime('%Y%m%d')}{str(count + 1).zfill(4)}"

@router.get("", response_model=List[InboundOrderOut])
def list_inbounds(
    skip: int = 0, limit: int = 50,
    status: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    q = db.query(InboundOrder).order_by(InboundOrder.created_at.desc())
    if status:
        q = q.filter(InboundOrder.status == status)
    return q.offset(skip).limit(limit).all()

@router.post("", response_model=InboundOrderOut)
def create_inbound(data: InboundOrderCreate, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    order = InboundOrder(
        order_no=gen_order_no("RK", db),
        order_type=data.order_type,
        supplier=data.supplier,
        reference_no=data.reference_no,
        remark=data.remark,
        operator_id=current_user.id,
        total_qty=sum(item.expected_qty for item in data.items),
    )
    db.add(order)
    db.commit()
    db.refresh(order)

    for item_data in data.items:
        item = InboundItem(
            inbound_id=order.id,
            sku_id=item_data.sku_id,
            expected_qty=item_data.expected_qty,
            production_date=item_data.production_date,
            expiry_date=item_data.expiry_date,
        )
        db.add(item)
    db.commit()
    db.refresh(order)
    return order

@router.get("/{order_id}", response_model=InboundOrderOut)
def get_inbound(order_id: int, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    order = db.query(InboundOrder).filter(InboundOrder.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="入库单不存在")
    return order

@router.post("/{order_id}/receive")
def receive_inbound(order_id: int, items: List[InboundReceive], db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    order = db.query(InboundOrder).filter(InboundOrder.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="入库单不存在")
    if order.status == "completed":
        raise HTTPException(status_code=400, detail="入库单已完成")

    for recv in items:
        item = db.query(InboundItem).filter(InboundItem.id == recv.item_id, InboundItem.inbound_id == order_id).first()
        if not item:
            continue
        item.actual_qty = recv.actual_qty
        item.location_id = recv.location_id
        item.batch_no = recv.batch_no
        item.status = "received"

        # Update inventory
        inv = db.query(Inventory).filter(
            Inventory.sku_id == item.sku_id,
            Inventory.location_id == recv.location_id,
            Inventory.batch_no == recv.batch_no,
        ).first()
        if inv:
            before = inv.quantity
            inv.quantity += recv.actual_qty
            inv.available_qty += recv.actual_qty
            inv.production_date = item.production_date
            inv.expiry_date = item.expiry_date
        else:
            before = 0
            inv = Inventory(
                sku_id=item.sku_id,
                location_id=recv.location_id,
                batch_no=recv.batch_no,
                quantity=recv.actual_qty,
                available_qty=recv.actual_qty,
                production_date=item.production_date,
                expiry_date=item.expiry_date,
            )
            db.add(inv)

        # Stock log
        log = StockLog(
            sku_id=item.sku_id,
            location_id=recv.location_id,
            batch_no=recv.batch_no,
            change_qty=recv.actual_qty,
            before_qty=before,
            after_qty=before + recv.actual_qty,
            biz_type="inbound",
            biz_no=order.order_no,
            operator_id=current_user.id,
        )
        db.add(log)

    order.status = "completed"
    order.completed_at = datetime.now()
    db.commit()
    return {"message": "入库完成"}

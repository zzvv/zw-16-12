from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
from app.core.database import get_db
from app.models.models import (
    PickWave, PickWaveItem, OutboundOrder, OutboundItem,
    Inventory, SKU, WarehouseArea
)
from app.schemas.schemas import (
    PickWaveOut, PickWaveCreate, PickConfirm
)
from app.routers.auth import get_current_user, require_role

router = APIRouter()

def gen_wave_no(db: Session) -> str:
    now = datetime.now()
    count = db.query(PickWave).filter(
        PickWave.created_at >= now.replace(hour=0, minute=0, second=0)
    ).count()
    return f"BC{now.strftime('%Y%m%d')}{str(count + 1).zfill(4)}"

@router.get("", response_model=List[PickWaveOut])
def list_waves(
    status: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    q = db.query(PickWave).order_by(PickWave.created_at.desc())
    if status:
        q = q.filter(PickWave.status == status)
    return q.all()

@router.post("", response_model=PickWaveOut)
def create_wave(data: PickWaveCreate, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    orders = db.query(OutboundOrder).filter(
        OutboundOrder.id.in_(data.outbound_order_ids),
        OutboundOrder.status == "pending"
    ).all()
    if not orders:
        raise HTTPException(status_code=400, detail="没有可合并的出库单")

    wave = PickWave(
        wave_no=gen_wave_no(db),
        picker_id=data.picker_id,
        total_orders=len(orders),
        status="pending",
    )
    db.add(wave)
    db.commit()

    sku_items = {}
    for order in orders:
        for item in order.items:
            if item.status != "pending":
                continue
            key = (item.sku_id, item.location_id or 0)
            if key not in sku_items:
                sku_items[key] = {
                    "sku_id": item.sku_id,
                    "location_id": item.location_id,
                    "batch_no": item.batch_no,
                    "qty": 0,
                    "outbound_item_ids": [],
                }
            sku_items[key]["qty"] += item.expected_qty
            sku_items[key]["outbound_item_ids"].append(item.id)

    total_qty = 0
    seq = 0
    # Sort by location zone then coordinate for path optimization
    sorted_keys = sorted(sku_items.keys(), key=lambda k: (k[1], k[0]))
    for key in sorted_keys:
        info = sku_items[key]
        seq += 1
        pwi = PickWaveItem(
            wave_id=wave.id,
            outbound_item_id=info["outbound_item_ids"][0],
            sku_id=info["sku_id"],
            location_id=info["location_id"] if info["location_id"] else None,
            batch_no=info["batch_no"],
            pick_qty=info["qty"],
            pick_seq=seq,
        )
        db.add(pwi)
        total_qty += info["qty"]

    wave.total_skus = len(sku_items)
    wave.total_qty = total_qty
    db.commit()
    db.refresh(wave)
    return wave

@router.get("/{wave_id}", response_model=PickWaveOut)
def get_wave(wave_id: int, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    wave = db.query(PickWave).filter(PickWave.id == wave_id).first()
    if not wave:
        raise HTTPException(status_code=404, detail="波次不存在")
    return wave

@router.post("/{wave_id}/start")
def start_wave(wave_id: int, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    wave = db.query(PickWave).filter(PickWave.id == wave_id).first()
    if not wave:
        raise HTTPException(status_code=404, detail="波次不存在")
    if wave.status != "pending":
        raise HTTPException(status_code=400, detail="波次已开始或已完成")
    wave.status = "picking"
    wave.started_at = datetime.now()
    db.commit()
    return {"message": "波次已开始拣货"}

@router.post("/{wave_id}/pick")
def confirm_pick(wave_id: int, items: List[PickConfirm], db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    wave = db.query(PickWave).filter(PickWave.id == wave_id).first()
    if not wave:
        raise HTTPException(status_code=404, detail="波次不存在")
    if wave.status != "picking":
        raise HTTPException(status_code=400, detail="波次未开始拣货")

    for confirm in items:
        pwi = db.query(PickWaveItem).filter(
            PickWaveItem.id == confirm.item_id,
            PickWaveItem.wave_id == wave_id,
        ).first()
        if not pwi:
            continue
        pwi.picked_qty = confirm.picked_qty
        pwi.status = "picked"

        # Deduct inventory
        if pwi.location_id and pwi.sku_id:
            invs = db.query(Inventory).filter(
                Inventory.sku_id == pwi.sku_id,
                Inventory.location_id == pwi.location_id,
                Inventory.available_qty > 0,
            ).order_by(Inventory.expiry_date.asc().nullslast()).all()
            remaining = confirm.picked_qty
            for inv in invs:
                if remaining <= 0:
                    break
                deduct = min(remaining, inv.available_qty)
                inv.available_qty -= deduct
                inv.quantity -= deduct
                remaining -= deduct

        # Update outbound item
        obi = db.query(OutboundItem).filter(OutboundItem.id == pwi.outbound_item_id).first()
        if obi:
            obi.actual_qty = confirm.picked_qty
            obi.status = "picked"

    # Check completion
    all_picked = db.query(PickWaveItem).filter(
        PickWaveItem.wave_id == wave_id,
        PickWaveItem.status != "picked"
    ).count() == 0
    if all_picked:
        wave.status = "completed"
        wave.completed_at = datetime.now()
        # Update outbound orders
        for item in wave.items:
            ob = item.outbound_item.order if item.outbound_item else None
            if ob and ob.status == "pending":
                ob.status = "picked"

    db.commit()
    return {"message": "拣货确认完成", "completed": all_picked}

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from sqlalchemy import func, and_
from app.core.database import get_db
from app.models.models import (
    SKU, WarehouseArea, Inventory, InboundOrder, OutboundOrder,
    PickWave
)
from app.routers.auth import get_current_user

router = APIRouter()

@router.get("")
def dashboard(db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    total_sku = db.query(SKU).filter(SKU.is_active == True).count()
    total_inventory = db.query(func.coalesce(func.sum(Inventory.quantity), 0)).scalar()
    total_locations = db.query(WarehouseArea).filter(WarehouseArea.is_active == True).count()
    pending_inbound = db.query(InboundOrder).filter(InboundOrder.status == "pending").count()
    pending_outbound = db.query(OutboundOrder).filter(OutboundOrder.status == "pending").count()
    pending_pick = db.query(PickWave).filter(PickWave.status == "pending").count()

    # Low stock - start from SKU table, LEFT JOIN inventory aggregate
    # SKUs without inventory records are treated as available_qty = 0
    inv_subq = db.query(
        Inventory.sku_id,
        func.sum(Inventory.available_qty).label("total_avail")
    ).group_by(Inventory.sku_id).subquery()

    low_stock_query = db.query(
        SKU,
        func.coalesce(inv_subq.c.total_avail, 0).label("total_avail"),
    ).outerjoin(
        inv_subq, inv_subq.c.sku_id == SKU.id
    ).filter(
        and_(
            SKU.is_active == True,
            SKU.low_stock_threshold > 0,
            func.coalesce(inv_subq.c.total_avail, 0) < SKU.low_stock_threshold
        )
    ).order_by(
        (SKU.low_stock_threshold - func.coalesce(inv_subq.c.total_avail, 0)).desc()
    )

    low_stock_rows = low_stock_query.all()
    low_stock_count = len(low_stock_rows)

    # Expiring
    warn_date = datetime.now() + timedelta(days=7)
    expiring_count = db.query(Inventory).filter(
        Inventory.expiry_date <= warn_date,
        Inventory.expiry_date >= datetime.now(),
        Inventory.quantity > 0,
    ).count()

    # Trend (last 7 days)
    trends = []
    for i in range(6, -1, -1):
        day = datetime.now() - timedelta(days=i)
        day_start = day.replace(hour=0, minute=0, second=0, microsecond=0)
        day_end = day_start + timedelta(days=1)
        inbound_qty = db.query(func.coalesce(func.sum(InboundOrder.total_qty), 0)).filter(
            InboundOrder.completed_at >= day_start,
            InboundOrder.completed_at < day_end,
        ).scalar()
        outbound_qty = db.query(func.coalesce(func.sum(OutboundOrder.total_qty), 0)).filter(
            OutboundOrder.completed_at >= day_start,
            OutboundOrder.completed_at < day_end,
        ).scalar()
        trends.append({
            "date": day_start.strftime("%m-%d"),
            "inbound_qty": int(inbound_qty) if inbound_qty else 0,
            "outbound_qty": int(outbound_qty) if outbound_qty else 0,
        })

    # Zone occupancy
    zones = db.query(WarehouseArea).filter(WarehouseArea.is_active == True).all()
    zone_data = {}
    for z in zones:
        key = z.zone
        if key not in zone_data:
            zone_data[key] = {"total_capacity": 0, "used_capacity": 0}
        zone_data[key]["total_capacity"] += z.capacity
    inv_by_loc = db.query(
        Inventory.location_id,
        func.sum(Inventory.quantity).label("qty")
    ).group_by(Inventory.location_id).all()
    for loc_id, qty in inv_by_loc:
        loc = db.query(WarehouseArea).filter(WarehouseArea.id == loc_id).first()
        if loc and loc.zone in zone_data:
            zone_data[loc.zone]["used_capacity"] += int(qty)

    zone_occupancy = []
    for zone, data in zone_data.items():
        rate = round(data["used_capacity"] / data["total_capacity"] * 100, 1) if data["total_capacity"] > 0 else 0
        zone_occupancy.append({
            "zone": zone,
            "total_capacity": data["total_capacity"],
            "used_capacity": data["used_capacity"],
            "occupancy_rate": rate,
        })

    # Expiry warning details (top 5)
    expiry_items = db.query(Inventory).filter(
        Inventory.expiry_date <= warn_date,
        Inventory.expiry_date >= datetime.now(),
        Inventory.quantity > 0,
    ).order_by(Inventory.expiry_date.asc()).limit(5).all()

    low_stock_data = []
    for sku_obj, total_avail in low_stock_rows:
        total_avail_int = int(total_avail) if total_avail is not None else 0
        suggested_qty = sku_obj.low_stock_threshold - total_avail_int
        low_stock_data.append({
            "sku_id": sku_obj.id,
            "sku": sku_obj,
            "total_available": total_avail_int,
            "threshold": sku_obj.low_stock_threshold,
            "suggested_qty": suggested_qty if suggested_qty > 0 else 1,
        })

    return {
        "stats": {
            "total_sku": total_sku,
            "total_inventory": int(total_inventory) if total_inventory else 0,
            "total_locations": total_locations,
            "pending_inbound": pending_inbound,
            "pending_outbound": pending_outbound,
            "pending_pick": pending_pick,
            "low_stock_count": low_stock_count,
            "expiring_count": expiring_count,
        },
        "trends": trends,
        "zone_occupancy": zone_occupancy,
        "expiry_warning": expiry_items,
        "low_stock": low_stock_data,
    }

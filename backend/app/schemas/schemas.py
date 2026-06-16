from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
from decimal import Decimal

# Auth
class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"

class LoginForm(BaseModel):
    username: str
    password: str

class UserOut(BaseModel):
    id: int
    username: str
    real_name: Optional[str] = None
    phone: Optional[str] = None
    role: str
    is_active: bool

    class Config:
        from_attributes = True

class UserCreate(BaseModel):
    username: str
    password: str
    real_name: Optional[str] = None
    phone: Optional[str] = None
    role: str = "warehouse_keeper"

class UserUpdate(BaseModel):
    real_name: Optional[str] = None
    phone: Optional[str] = None
    role: Optional[str] = None
    is_active: Optional[bool] = None

# Warehouse Area
class WarehouseAreaOut(BaseModel):
    id: int
    code: str
    name: str
    zone: str
    parent_id: Optional[int] = None
    x_coord: int
    y_coord: int
    width: int
    height: int
    capacity: int
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True

class WarehouseAreaCreate(BaseModel):
    code: str
    name: str
    zone: str
    parent_id: Optional[int] = None
    x_coord: int = 0
    y_coord: int = 0
    width: int = 1
    height: int = 1
    capacity: int = 100

# SKU
class SKUOut(BaseModel):
    id: int
    code: str
    name: str
    barcode: Optional[str] = None
    category: Optional[str] = None
    spec: Optional[str] = None
    unit: str
    weight_kg: Decimal
    shelf_life_days: int
    warning_days: int
    low_stock_threshold: int
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True

class SKUCreate(BaseModel):
    code: str
    name: str
    barcode: Optional[str] = None
    category: Optional[str] = None
    spec: Optional[str] = None
    unit: str = "件"
    weight_kg: Decimal = Decimal("0")
    shelf_life_days: int = 0
    warning_days: int = 7
    low_stock_threshold: int = 10

class SKUUpdate(BaseModel):
    name: Optional[str] = None
    barcode: Optional[str] = None
    category: Optional[str] = None
    spec: Optional[str] = None
    unit: Optional[str] = None
    weight_kg: Optional[Decimal] = None
    shelf_life_days: Optional[int] = None
    warning_days: Optional[int] = None
    low_stock_threshold: Optional[int] = None
    is_active: Optional[bool] = None

# Inventory
class InventoryOut(BaseModel):
    id: int
    sku_id: int
    location_id: int
    batch_no: str
    quantity: int
    available_qty: int
    locked_qty: int
    production_date: Optional[datetime] = None
    expiry_date: Optional[datetime] = None
    updated_at: datetime
    sku: Optional[SKUOut] = None
    location: Optional[WarehouseAreaOut] = None

    class Config:
        from_attributes = True

class InventoryMove(BaseModel):
    sku_id: int
    from_location_id: int
    to_location_id: int
    batch_no: str
    qty: int
    remark: Optional[str] = None

# Inbound
class InboundItemCreate(BaseModel):
    sku_id: int
    expected_qty: int
    production_date: Optional[datetime] = None
    expiry_date: Optional[datetime] = None

class InboundItemOut(BaseModel):
    id: int
    inbound_id: int
    sku_id: int
    location_id: Optional[int] = None
    batch_no: Optional[str] = None
    expected_qty: int
    actual_qty: int
    production_date: Optional[datetime] = None
    expiry_date: Optional[datetime] = None
    status: str
    sku: Optional[SKUOut] = None
    location: Optional[WarehouseAreaOut] = None

    class Config:
        from_attributes = True

class InboundOrderOut(BaseModel):
    id: int
    order_no: str
    order_type: str
    supplier: Optional[str] = None
    reference_no: Optional[str] = None
    total_qty: int
    status: str
    operator_id: Optional[int] = None
    remark: Optional[str] = None
    created_at: datetime
    completed_at: Optional[datetime] = None
    items: List[InboundItemOut] = []
    operator: Optional[UserOut] = None

    class Config:
        from_attributes = True

class InboundOrderCreate(BaseModel):
    order_type: str
    supplier: Optional[str] = None
    reference_no: Optional[str] = None
    remark: Optional[str] = None
    items: List[InboundItemCreate]

class InboundReceive(BaseModel):
    item_id: int
    actual_qty: int
    location_id: int
    batch_no: str

# Outbound
class OutboundItemCreate(BaseModel):
    sku_id: int
    expected_qty: int

class OutboundItemOut(BaseModel):
    id: int
    outbound_id: int
    sku_id: int
    location_id: Optional[int] = None
    batch_no: Optional[str] = None
    expected_qty: int
    actual_qty: int
    status: str
    sku: Optional[SKUOut] = None
    location: Optional[WarehouseAreaOut] = None

    class Config:
        from_attributes = True

class OutboundOrderOut(BaseModel):
    id: int
    order_no: str
    order_type: str
    customer: Optional[str] = None
    reference_no: Optional[str] = None
    total_qty: int
    status: str
    operator_id: Optional[int] = None
    remark: Optional[str] = None
    created_at: datetime
    completed_at: Optional[datetime] = None
    items: List[OutboundItemOut] = []
    operator: Optional[UserOut] = None

    class Config:
        from_attributes = True

class OutboundOrderCreate(BaseModel):
    order_type: str
    customer: Optional[str] = None
    reference_no: Optional[str] = None
    remark: Optional[str] = None
    items: List[OutboundItemCreate]

# Pick Wave
class PickWaveItemOut(BaseModel):
    id: int
    wave_id: int
    outbound_item_id: int
    sku_id: int
    location_id: int
    batch_no: Optional[str] = None
    pick_qty: int
    picked_qty: int
    pick_seq: int
    status: str
    sku: Optional[SKUOut] = None
    location: Optional[WarehouseAreaOut] = None

    class Config:
        from_attributes = True

class PickWaveOut(BaseModel):
    id: int
    wave_no: str
    picker_id: Optional[int] = None
    total_orders: int
    total_skus: int
    total_qty: int
    status: str
    created_at: datetime
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    picker: Optional[UserOut] = None
    items: List[PickWaveItemOut] = []

    class Config:
        from_attributes = True

class PickWaveCreate(BaseModel):
    outbound_order_ids: List[int]
    picker_id: Optional[int] = None

class PickConfirm(BaseModel):
    item_id: int
    picked_qty: int

# Inventory Check
class InventoryCheckOut(BaseModel):
    id: int
    check_no: str
    check_type: str
    location_id: Optional[int] = None
    sku_id: Optional[int] = None
    system_qty: int
    actual_qty: int
    diff_qty: int
    operator_id: Optional[int] = None
    status: str
    remark: Optional[str] = None
    created_at: datetime
    completed_at: Optional[datetime] = None
    operator: Optional[UserOut] = None
    location: Optional[WarehouseAreaOut] = None
    sku: Optional[SKUOut] = None

    class Config:
        from_attributes = True

class InventoryCheckCreate(BaseModel):
    check_type: str = "cycle"
    location_id: Optional[int] = None
    sku_id: Optional[int] = None

class CheckSubmit(BaseModel):
    actual_qty: int
    remark: Optional[str] = None

# Dashboard
class DashboardStats(BaseModel):
    total_sku: int
    total_inventory: int
    total_locations: int
    pending_inbound: int
    pending_outbound: int
    pending_pick: int
    low_stock_count: int
    expiring_count: int

class TrendData(BaseModel):
    date: str
    inbound_qty: int
    outbound_qty: int

class ZoneOccupancy(BaseModel):
    zone: str
    total_capacity: int
    used_capacity: int
    occupancy_rate: float

class DashboardOut(BaseModel):
    stats: DashboardStats
    trends: List[TrendData]
    zone_occupancy: List[ZoneOccupancy]
    expiry_warning: List[InventoryOut]
    low_stock: List[InventoryOut]

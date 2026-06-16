from sqlalchemy import Column, Integer, String, DateTime, DECIMAL, Text, Boolean, ForeignKey, Enum, func
from sqlalchemy.orm import relationship
from app.core.database import Base
import enum

class UserRole(str, enum.Enum):
    ADMIN = "admin"
    WAREHOUSE_KEEPER = "warehouse_keeper"
    PICKER = "picker"
    FINANCE = "finance"

class WarehouseZone(str, enum.Enum):
    RECEIVING = "receiving"
    STORAGE = "storage"
    PICKING = "picking"
    PACKING = "packing"
    SHIPPING = "shipping"
    COLD = "cold"
    DANGEROUS = "dangerous"

class InboundType(str, enum.Enum):
    PURCHASE = "purchase"
    RETURN = "return"
    TRANSFER_IN = "transfer_in"
    ADJUSTMENT = "adjustment"

class OutboundType(str, enum.Enum):
    SALES = "sales"
    RETURN_OUT = "return_out"
    TRANSFER_OUT = "transfer_out"
    SCRAP = "scrap"

class PickStatus(str, enum.Enum):
    PENDING = "pending"
    PICKING = "picking"
    COMPLETED = "completed"
    CANCELLED = "cancelled"

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    real_name = Column(String(50))
    phone = Column(String(20))
    role = Column(Enum(UserRole), default=UserRole.WAREHOUSE_KEEPER)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, server_default=func.now())

class WarehouseArea(Base):
    __tablename__ = "warehouse_areas"
    id = Column(Integer, primary_key=True, index=True)
    code = Column(String(20), unique=True, nullable=False)
    name = Column(String(50), nullable=False)
    zone = Column(Enum(WarehouseZone), nullable=False)
    parent_id = Column(Integer, ForeignKey("warehouse_areas.id"), nullable=True)
    x_coord = Column(Integer, default=0)
    y_coord = Column(Integer, default=0)
    width = Column(Integer, default=1)
    height = Column(Integer, default=1)
    capacity = Column(Integer, default=100)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, server_default=func.now())
    parent = relationship("WarehouseArea", remote_side=[id])

class SKU(Base):
    __tablename__ = "skus"
    id = Column(Integer, primary_key=True, index=True)
    code = Column(String(50), unique=True, nullable=False)
    name = Column(String(100), nullable=False)
    barcode = Column(String(50), unique=True)
    category = Column(String(50))
    spec = Column(String(100))
    unit = Column(String(20), default="件")
    weight_kg = Column(DECIMAL(10, 3), default=0)
    shelf_life_days = Column(Integer, default=0)
    warning_days = Column(Integer, default=7)
    low_stock_threshold = Column(Integer, default=10)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, server_default=func.now())

class Inventory(Base):
    __tablename__ = "inventory"
    id = Column(Integer, primary_key=True, index=True)
    sku_id = Column(Integer, ForeignKey("skus.id"), nullable=False)
    location_id = Column(Integer, ForeignKey("warehouse_areas.id"), nullable=False)
    batch_no = Column(String(50), nullable=False)
    quantity = Column(Integer, default=0)
    available_qty = Column(Integer, default=0)
    locked_qty = Column(Integer, default=0)
    production_date = Column(DateTime)
    expiry_date = Column(DateTime)
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())
    sku = relationship("SKU")
    location = relationship("WarehouseArea")

class InboundOrder(Base):
    __tablename__ = "inbound_orders"
    id = Column(Integer, primary_key=True, index=True)
    order_no = Column(String(50), unique=True, nullable=False)
    order_type = Column(Enum(InboundType), nullable=False)
    supplier = Column(String(100))
    reference_no = Column(String(50))
    total_qty = Column(Integer, default=0)
    status = Column(String(20), default="pending")
    operator_id = Column(Integer, ForeignKey("users.id"))
    remark = Column(Text)
    created_at = Column(DateTime, server_default=func.now())
    completed_at = Column(DateTime)
    operator = relationship("User")

class InboundItem(Base):
    __tablename__ = "inbound_items"
    id = Column(Integer, primary_key=True, index=True)
    inbound_id = Column(Integer, ForeignKey("inbound_orders.id"), nullable=False)
    sku_id = Column(Integer, ForeignKey("skus.id"), nullable=False)
    location_id = Column(Integer, ForeignKey("warehouse_areas.id"))
    batch_no = Column(String(50))
    expected_qty = Column(Integer, default=0)
    actual_qty = Column(Integer, default=0)
    production_date = Column(DateTime)
    expiry_date = Column(DateTime)
    status = Column(String(20), default="pending")
    order = relationship("InboundOrder")
    sku = relationship("SKU")
    location = relationship("WarehouseArea")

class OutboundOrder(Base):
    __tablename__ = "outbound_orders"
    id = Column(Integer, primary_key=True, index=True)
    order_no = Column(String(50), unique=True, nullable=False)
    order_type = Column(Enum(OutboundType), nullable=False)
    customer = Column(String(100))
    reference_no = Column(String(50))
    total_qty = Column(Integer, default=0)
    status = Column(String(20), default="pending")
    operator_id = Column(Integer, ForeignKey("users.id"))
    remark = Column(Text)
    created_at = Column(DateTime, server_default=func.now())
    completed_at = Column(DateTime)
    operator = relationship("User")

class OutboundItem(Base):
    __tablename__ = "outbound_items"
    id = Column(Integer, primary_key=True, index=True)
    outbound_id = Column(Integer, ForeignKey("outbound_orders.id"), nullable=False)
    sku_id = Column(Integer, ForeignKey("skus.id"), nullable=False)
    location_id = Column(Integer, ForeignKey("warehouse_areas.id"))
    batch_no = Column(String(50))
    expected_qty = Column(Integer, default=0)
    actual_qty = Column(Integer, default=0)
    status = Column(String(20), default="pending")
    order = relationship("OutboundOrder")
    sku = relationship("SKU")
    location = relationship("WarehouseArea")

class PickWave(Base):
    __tablename__ = "pick_waves"
    id = Column(Integer, primary_key=True, index=True)
    wave_no = Column(String(50), unique=True, nullable=False)
    picker_id = Column(Integer, ForeignKey("users.id"))
    total_orders = Column(Integer, default=0)
    total_skus = Column(Integer, default=0)
    total_qty = Column(Integer, default=0)
    status = Column(Enum(PickStatus), default=PickStatus.PENDING)
    created_at = Column(DateTime, server_default=func.now())
    started_at = Column(DateTime)
    completed_at = Column(DateTime)
    picker = relationship("User")

class PickWaveItem(Base):
    __tablename__ = "pick_wave_items"
    id = Column(Integer, primary_key=True, index=True)
    wave_id = Column(Integer, ForeignKey("pick_waves.id"), nullable=False)
    outbound_item_id = Column(Integer, ForeignKey("outbound_items.id"), nullable=False)
    sku_id = Column(Integer, ForeignKey("skus.id"), nullable=False)
    location_id = Column(Integer, ForeignKey("warehouse_areas.id"), nullable=False)
    batch_no = Column(String(50))
    pick_qty = Column(Integer, default=0)
    picked_qty = Column(Integer, default=0)
    pick_seq = Column(Integer, default=0)
    status = Column(String(20), default="pending")
    wave = relationship("PickWave")
    outbound_item = relationship("OutboundItem")
    sku = relationship("SKU")
    location = relationship("WarehouseArea")

class InventoryCheck(Base):
    __tablename__ = "inventory_checks"
    id = Column(Integer, primary_key=True, index=True)
    check_no = Column(String(50), unique=True, nullable=False)
    check_type = Column(String(20), default="cycle")
    location_id = Column(Integer, ForeignKey("warehouse_areas.id"))
    sku_id = Column(Integer, ForeignKey("skus.id"))
    system_qty = Column(Integer, default=0)
    actual_qty = Column(Integer, default=0)
    diff_qty = Column(Integer, default=0)
    operator_id = Column(Integer, ForeignKey("users.id"))
    status = Column(String(20), default="pending")
    remark = Column(Text)
    created_at = Column(DateTime, server_default=func.now())
    completed_at = Column(DateTime)
    operator = relationship("User")
    location = relationship("WarehouseArea")
    sku = relationship("SKU")

class StockLog(Base):
    __tablename__ = "stock_logs"
    id = Column(Integer, primary_key=True, index=True)
    sku_id = Column(Integer, ForeignKey("skus.id"), nullable=False)
    location_id = Column(Integer, ForeignKey("warehouse_areas.id"), nullable=False)
    batch_no = Column(String(50))
    change_qty = Column(Integer, default=0)
    before_qty = Column(Integer, default=0)
    after_qty = Column(Integer, default=0)
    biz_type = Column(String(50))
    biz_no = Column(String(50))
    operator_id = Column(Integer, ForeignKey("users.id"))
    created_at = Column(DateTime, server_default=func.now())
    sku = relationship("SKU")
    location = relationship("WarehouseArea")
    operator = relationship("User")

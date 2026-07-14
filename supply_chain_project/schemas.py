# schemas.py
from typing import List, Optional
from pydantic import BaseModel, ConfigDict

# ----------------- Warehouse Schemas -----------------
class WarehouseBase(BaseModel):
    warehouse_name: str
    location: str

class WarehouseCreate(WarehouseBase):
    pass

class WarehouseResponse(WarehouseBase):
    id: int
    model_config = ConfigDict(from_attributes=True)

# ----------------- Waybill Schemas -----------------
class WaybillBase(BaseModel):
    tracking_number: str
    shipping_status: str

class WaybillCreate(WaybillBase):
    package_id: int

class WaybillResponse(WaybillBase):
    id: int
    package_id: int
    model_config = ConfigDict(from_attributes=True)

# ----------------- Truck Schemas -----------------
class TruckBase(BaseModel):
    license_plate: str

class TruckCreate(TruckBase):
    pass

class TruckResponse(TruckBase):
    id: int
    model_config = ConfigDict(from_attributes=True)

# ----------------- Package Schemas -----------------
class PackageBase(BaseModel):
    package_code: str
    weight: float

class PackageCreate(PackageBase):
    warehouse_id: int

class PackageResponse(PackageBase):
    id: int
    warehouse_id: int
    model_config = ConfigDict(from_attributes=True)

# ----------------- Nested Response Schemas (Test liên kết) -----------------
class PackageDetailResponse(BaseModel):
    id: int
    package_code: str
    weight: float
    warehouse: WarehouseResponse
    waybill: Optional[WaybillResponse] = None
    trucks: List[TruckResponse] = []
    
    model_config = ConfigDict(from_attributes=True)
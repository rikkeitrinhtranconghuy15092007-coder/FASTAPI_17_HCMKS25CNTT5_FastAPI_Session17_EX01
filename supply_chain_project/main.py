# main.py
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session, joinedload
from database import engine, Base, get_db
import supply_chain_models as models
import schemas

app = FastAPI(title="Supply Chain Logistics Management System API")

# Cấu hình CORS tránh lỗi chặn kết nối chéo
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Tự động đồng bộ và tạo bảng trong MySQL khi server khởi động
@app.on_event("startup")
def startup_event():
    try:
        models.Base.metadata.create_all(bind=engine)
        print("--- ĐÃ KHỞI TẠO CÁC BẢNG TRONG MYSQL THÀNH CÔNG! ---")
    except Exception as e:
        print(f"Lỗi tạo bảng: {e}")

@app.get("/")
def root():
    return {"status": "Success", "message": "Hệ thống quản lý Chuỗi cung ứng đang hoạt động!"}

# ==========================================
# 1. API QUẢN LÝ NHÀ KHO (WAREHOUSE - 1-N)
# ==========================================
@app.post("/warehouses", response_model=schemas.WarehouseResponse, status_code=status.HTTP_201_CREATED, tags=["Warehouse"])
def create_warehouse(warehouse_data: schemas.WarehouseCreate, db: Session = Depends(get_db)):
    # Đã sửa lỗi báo đỏ bằng cách dùng model_dump() chuẩn Pydantic v2
    db_warehouse = models.Warehouse(**warehouse_data.model_dump())
    db.add(db_warehouse)
    db.commit()
    db.refresh(db_warehouse)
    return db_warehouse

# ==========================================
# 2. API QUẢN LÝ KIỆN HÀNG (PACKAGE)
# ==========================================
@app.post("/packages", response_model=schemas.PackageResponse, status_code=status.HTTP_201_CREATED, tags=["Package"])
def create_package(package_data: schemas.PackageCreate, db: Session = Depends(get_db)):
    # Kiểm tra kho bãi tồn tại
    warehouse = db.query(models.Warehouse).filter(models.Warehouse.id == package_data.warehouse_id).first()
    if not warehouse:
        raise HTTPException(status_code=404, detail="Không tìm thấy nhà kho chỉ định!")
    
    # Kiểm tra trùng lặp mã kiện hàng
    existing = db.query(models.Package).filter(models.Package.package_code == package_data.package_code).first()
    if existing:
        raise HTTPException(status_code=400, detail="Mã kiện hàng đã tồn tại trên hệ thống!")

    # Đã sửa lỗi báo đỏ bằng cách dùng model_dump() chuẩn Pydantic v2
    db_package = models.Package(**package_data.model_dump())
    db.add(db_package)
    db.commit()
    db.refresh(db_package)
    return db_package

# ==========================================
# 3. API QUẢN LÝ VẬN ĐƠN (WAYBILL - 1-1)
# ==========================================
@app.post("/waybills", response_model=schemas.WaybillResponse, status_code=status.HTTP_201_CREATED, tags=["Waybill"])
def create_waybill(waybill_data: schemas.WaybillCreate, db: Session = Depends(get_db)):
    # Kiểm tra kiện hàng tồn tại
    package = db.query(models.Package).filter(models.Package.id == waybill_data.package_id).first()
    if not package:
        raise HTTPException(status_code=404, detail="Không tìm thấy kiện hàng tương ứng!")

    # Kiểm tra ràng buộc 1-1: Mỗi kiện hàng chỉ có tối đa 1 vận đơn
    existing = db.query(models.Waybill).filter(models.Waybill.package_id == waybill_data.package_id).first()
    if existing:
        raise HTTPException(status_code=400, detail="Kiện hàng này đã được gán vận đơn trước đó!")

    # Đã sửa lỗi báo đỏ bằng cách dùng model_dump() chuẩn Pydantic v2
    db_waybill = models.Waybill(**waybill_data.model_dump())
    db.add(db_waybill)
    db.commit()
    db.refresh(db_waybill)
    return db_waybill

# ==========================================
# 4. API QUẢN LÝ XE TẢI (TRUCK)
# ==========================================
@app.post("/trucks", response_model=schemas.TruckResponse, status_code=status.HTTP_201_CREATED, tags=["Truck"])
def create_truck(truck_data: schemas.TruckCreate, db: Session = Depends(get_db)):
    existing = db.query(models.Truck).filter(models.Truck.license_plate == truck_data.license_plate).first()
    if existing:
        raise HTTPException(status_code=400, detail="Biển số xe đã được đăng ký trên hệ thống!")
        
    # Đã sửa lỗi báo đỏ bằng cách dùng model_dump() chuẩn Pydantic v2
    db_truck = models.Truck(**truck_data.model_dump())
    db.add(db_truck)
    db.commit()
    db.refresh(db_truck)
    return db_truck

# ==========================================
# 5. API ĐIỀU PHỐI XE CHỞ KIỆN HÀNG (LIÊN KẾT N-N)
# ==========================================
@app.post("/packages/{package_id}/assign-truck/{truck_id}", tags=["Logistics Operations"])
def assign_package_to_truck(package_id: int, truck_id: int, db: Session = Depends(get_db)):
    package = db.query(models.Package).filter(models.Package.id == package_id).first()
    truck = db.query(models.Truck).filter(models.Truck.id == truck_id).first()

    if not package:
        raise HTTPException(status_code=404, detail="Không tìm thấy kiện hàng!")
    if not truck:
        raise HTTPException(status_code=404, detail="Không tìm thấy xe tải!")

    # Nếu đã liên kết rồi thì bỏ qua
    if truck in package.trucks:
        return {"message": "Kiện hàng này đã được xếp lên xe tải này từ trước!"}

    # Thêm mối quan hệ Nhiều - Nhiều trực tiếp thông qua thuộc tính ảo .trucks
    package.trucks.append(truck)
    db.commit()
    return {"message": f"Đã xếp thành công kiện hàng {package.package_code} lên xe {truck.license_plate}."}

# ==========================================
# 6. API TRUY XUẤT THÔNG TIN CHI TIẾT KIỆN HÀNG (KIỂM TRA LIÊN KẾT ĐA CHIỀU)
# ==========================================
@app.get("/packages/{package_id}/details", response_model=schemas.PackageDetailResponse, tags=["Logistics Operations"])
def get_package_details(package_id: int, db: Session = Depends(get_db)):
    # Sử dụng joinedload để tối ưu hóa truy vấn một lần lấy hết toàn bộ thông tin 1-1, 1-N, N-N
    package = db.query(models.Package).options(
        joinedload(models.Package.warehouse),
        joinedload(models.Package.waybill),
        joinedload(models.Package.trucks)
    ).filter(models.Package.id == package_id).first()

    if not package:
        raise HTTPException(status_code=404, detail="Không tìm thấy kiện hàng yêu cầu!")
    return package
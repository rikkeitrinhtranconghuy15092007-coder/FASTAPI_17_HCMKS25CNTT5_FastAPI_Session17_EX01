# supply_chain_models.py
from sqlalchemy import Column, Integer, String, Float, ForeignKey, Table
from sqlalchemy.orm import relationship
from database import Base

# ==========================================
# THỰC THỂ TRUNG GIAN: Bảng phân phối N-N
# ==========================================
package_truck = Table(
    "package_truck",
    Base.metadata,
    Column(
        "package_id", 
        Integer, 
        ForeignKey("packages.id", ondelete="CASCADE"), 
        primary_key=True
    ),
    Column(
        "truck_id", 
        Integer, 
        ForeignKey("trucks.id", ondelete="CASCADE"), 
        primary_key=True
    )
)

# ==========================================
# THỰC THỂ 1: Warehouse (Nhà kho) - Phía 1 trong 1-N
# ==========================================
class Warehouse(Base):
    __tablename__ = "warehouses"

    id = Column(Integer, primary_key=True, index=True)
    warehouse_name = Column(String(100), nullable=False)
    location = Column(String(250), nullable=False)

    # Mối quan hệ 1-N: Một Warehouse chứa nhiều Packages
    # Sử dụng cascade="all, delete-orphan" để xóa các kiện hàng khi nhà kho bị xóa (nếu cần)
    packages = relationship(
        "Package", 
        back_populates="warehouse", 
        cascade="all, delete-orphan"
    )


# ==========================================
# THỰC THỂ 2: Package (Kiện hàng) - Trung tâm liên kết
# ==========================================
class Package(Base):
    __tablename__ = "packages"

    id = Column(Integer, primary_key=True, index=True)
    package_code = Column(String(50), unique=True, nullable=False, index=True)
    weight = Column(Float, nullable=False)
    
    # Khóa ngoại trỏ đến Warehouse (Mối quan hệ 1-N)
    warehouse_id = Column(Integer, ForeignKey("warehouses.id", ondelete="CASCADE"), nullable=False)

    # Khớp nối quan hệ 1-N về phía Warehouse
    warehouse = relationship("Warehouse", back_populates="packages")

    # Mối quan hệ 1-1: Một Package sở hữu duy nhất một Waybill
    # Cấu hình uselist=False bắt buộc SQLAlchemy trả về một đối tượng đơn thay vì một danh sách
    waybill = relationship(
        "Waybill", 
        back_populates="package", 
        uselist=False, 
        cascade="all, delete-orphan"
    )

    # Mối quan hệ N-N: Một Package được vận chuyển qua nhiều Trucks
    # Sử dụng tham số secondary trỏ đến bảng trung gian package_truck
    trucks = relationship(
        "Truck", 
        secondary=package_truck, 
        back_populates="packages"
    )


# ==========================================
# THỰC THỂ 3: Waybill (Vận đơn chi tiết) - Phía phụ trong 1-1
# ==========================================
class Waybill(Base):
    __tablename__ = "waybills"

    id = Column(Integer, primary_key=True, index=True)
    tracking_number = Column(String(100), unique=True, nullable=False)
    shipping_status = Column(String(50), nullable=False, default="In Transit")
    
    # Khóa ngoại liên kết tới Package
    # Đặt unique=True để cưỡng chế tính toàn vẹn 1-1 ở mức Database
    package_id = Column(Integer, ForeignKey("packages.id", ondelete="CASCADE"), unique=True, nullable=False)

    # Khớp nối quan hệ 1-1 về phía Package
    package = relationship("Package", back_populates="waybill")


# ==========================================
# THỰC THỂ 4: Truck (Xe tải vận chuyển) - Phía N trong N-N
# ==========================================
class Truck(Base):
    __tablename__ = "trucks"

    id = Column(Integer, primary_key=True, index=True)
    license_plate = Column(String(20), unique=True, nullable=False)

    # Mối quan hệ N-N: Một Truck chở nhiều Packages
    packages = relationship(
        "Package", 
        secondary=package_truck, 
        back_populates="trucks"
    )
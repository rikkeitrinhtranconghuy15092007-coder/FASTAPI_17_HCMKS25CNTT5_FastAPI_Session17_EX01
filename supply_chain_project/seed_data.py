# seed_data.py
from database import SessionLocal
import supply_chain_models as models

def seed():
    db = SessionLocal()
    try:
        # 1. Tạo Nhà kho mẫu
        w1 = db.query(models.Warehouse).filter(models.Warehouse.id == 1).first()
        if not w1:
            w1 = models.Warehouse(id=1, warehouse_name="Kho Logistics Dong Nai Center", location="KCN Bien Hoa 2, Dong Nai")
            db.add(w1)

        # 2. Tạo Xe Tải mẫu
        t1 = db.query(models.Truck).filter(models.Truck.id == 1).first()
        if not t1:
            t1 = models.Truck(id=1, license_plate="60C-123.45")
            db.add(t1)

        t2 = db.query(models.Truck).filter(models.Truck.id == 2).first()
        if not t2:
            t2 = models.Truck(id=2, license_plate="51D-999.99")
            db.add(t2)

        # Commit bước 1 để sinh ID cho liên kết
        db.commit()

        # 3. Tạo Kiện Hàng mẫu
        p1 = db.query(models.Package).filter(models.Package.id == 1).first()
        if not p1:
            p1 = models.Package(id=1, package_code="PKG-99210", weight=120.5, warehouse_id=1)
            db.add(p1)

        p2 = db.query(models.Package).filter(models.Package.id == 2).first()
        if not p2:
            p2 = models.Package(id=2, package_code="PKG-11440", weight=45.0, warehouse_id=1)
            db.add(p2)

        # Commit bước 2 để sinh ID kiện hàng
        db.commit()

        # 4. Tạo Vận Đơn mẫu (1-1 với Kiện hàng)
        wb1 = db.query(models.Waybill).filter(models.Waybill.id == 1).first()
        if not wb1:
            wb1 = models.Waybill(id=1, tracking_number="WAYBILL-VND001", shipping_status="In Transit", package_id=1)
            db.add(wb1)

        wb2 = db.query(models.Waybill).filter(models.Waybill.id == 2).first()
        if not wb2:
            wb2 = models.Waybill(id=2, tracking_number="WAYBILL-VND002", shipping_status="Pending", package_id=2)
            db.add(wb2)

        # 5. Gán Chuyến Xe cho Kiện Hàng (N-N)
        p1_ref = db.query(models.Package).filter(models.Package.id == 1).first()
        t1_ref = db.query(models.Truck).filter(models.Truck.id == 1).first()
        t2_ref = db.query(models.Truck).filter(models.Truck.id == 2).first()

        if p1_ref and t1_ref and t2_ref:
            if t1_ref not in p1_ref.trucks:
                p1_ref.trucks.append(t1_ref)
            if t2_ref not in p1_ref.trucks:
                p1_ref.trucks.append(t2_ref)

        db.commit()
        print("--- ĐÃ CHÈN DỮ LIỆU MẪU CHUỖI CUNG ỨNG THÀNH CÔNG! ---")
    except Exception as e:
        db.rollback()
        print(f"Lỗi khi chạy Seed Data: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    seed()
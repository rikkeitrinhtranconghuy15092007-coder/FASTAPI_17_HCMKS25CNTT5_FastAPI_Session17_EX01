# database.py
import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# Thay đổi thông tin kết nối MySQL của bạn tại đây (Nhớ tạo database supply_chain_db trước)
SQLALCHEMY_DATABASE_URL = os.getenv(
    "DATABASE_URL", 
    "mysql+pymysql://root:@localhost:3306/supply_chain_db"
)

# Khởi tạo engine kết nối với MySQL
engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    pool_pre_ping=True,
    pool_recycle=3600
)

# Khởi tạo Session làm việc
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Lớp cơ sở dùng chung cho toàn bộ Model
Base = declarative_base()

# Dependency cung cấp DB Session cho các API endpoint
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
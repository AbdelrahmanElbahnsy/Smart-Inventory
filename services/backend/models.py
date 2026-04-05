from sqlalchemy import Column, Integer, String, Float, DateTime
from database import Base
from datetime import datetime

# جدول المنتجات الخاص بينا
class Product(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True, nullable=False)
    category = Column(String, nullable=False)
    price = Column(Float, nullable=False)
    stock = Column(Integer, nullable=False)

# جدول تتبع النشاطات (مين ضاف إيه ومسح إيه - ميزة قوية من المثال بتاعك)
class Activity(Base):
    __tablename__ = "activities"

    id = Column(Integer, primary_key=True, index=True)
    action = Column(String, nullable=False) # ضاف، عدل، مسح
    details = Column(String, nullable=False) # تفاصيل اللي حصل
    timestamp = Column(DateTime, default=datetime.utcnow)
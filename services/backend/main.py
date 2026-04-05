from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from database import SessionLocal, engine
from models import Base, Product, Activity 
from pydantic import BaseModel, Field
from datetime import datetime
from passlib.context import CryptContext
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import Column, Integer, String
from fastapi.responses import RedirectResponse 

# 1. إعدادات تشفير كلمة المرور
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# 2. نموذج المستخدم (للدخول)
class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True)
    password = Column(String)

# 3. إعدادات الواجهة لـ Swagger
tags_metadata = [
    {"name": "🔐 Auth", "description": "نظام تسجيل الدخول والتحقق."},
    {"name": "📦 Inventory", "description": "إدارة المنتجات (إضافة، تعديل، مسح، جلب)."},
    {"name": "📊 Activities", "description": "سجل تتبع حركات المخزون."},
    {"name": "⚙️ System", "description": "فحص حالة السيرفر."}
]

app = FastAPI(
    title="Smart Inventory API",
    description="🚀 The official Backend API for the Smart Inventory System.",
    version="2.0.0",
    openapi_tags=tags_metadata
)

# --- تفعيل الـ CORS بشكل كامل لمنع مشكلة الأصفار ---
# هذا الجزء يسمح للمتصفح (بورت 5500) بالتواصل مع السيرفر (بورت 9000)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# تحويل التلقائي لصفحة Swagger لسهولة الاختبار
@app.get("/", include_in_schema=False)
async def redirect_to_docs():
    return RedirectResponse(url='/docs')

# 4. دالة الإقلاع (بناء الجداول وتحديث الباسورد)
@app.on_event("startup")
def on_startup():
    Base.metadata.create_all(bind=engine) 
    print("✅ Database tables created/verified.") 
    
    db = SessionLocal()
    try:
        admin = db.query(User).filter(User.username == "admin").first()
        if not admin:
            new_admin = User(
                username="admin",
                password=pwd_context.hash("admin") 
            )
            db.add(new_admin)
        else:
            admin.password = pwd_context.hash("admin") 
        db.commit()
    finally:
        db.close()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# 5. Pydantic Schemas
class ProductCreate(BaseModel):
    name: str = Field(..., example="MacBook Pro 16")
    category: str = Field(..., example="Hardware")
    price: float = Field(..., example=2499.99)
    stock: int = Field(..., example=10)

class ProductResponse(BaseModel):
    id: int
    name: str
    category: str
    price: float
    stock: int

    class Config:
        from_attributes = True

class LoginRequest(BaseModel):
    username: str = Field(..., example="admin")
    password: str = Field(..., example="admin")

class ActivityResponse(BaseModel):
    id: int
    action: str
    details: str
    timestamp: datetime

    class Config:
        from_attributes = True

# 6. الـ API Routes

@app.get("/api/health", tags=["⚙️ System"])
def health():
    return {"status": "ok", "database": "connected"}

@app.post("/api/login", tags=["🔐 Auth"])
def login(data: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.username == data.username).first()
    if not user or not pwd_context.verify(data.password, user.password):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    return {"message": "Login successful"}

# إضافة منتج جديد وتسجيل النشاط
@app.post("/api/products", response_model=ProductResponse, tags=["📦 Inventory"])
def create_product(product: ProductCreate, db: Session = Depends(get_db)):
    new_product = Product(
        name=product.name,
        category=product.category,
        price=product.price,
        stock=product.stock
    )
    db.add(new_product)
    db.commit()
    db.refresh(new_product)

    activity = Activity(
        action="Added",
        details=f"Added product '{new_product.name}' with qty {new_product.stock}",
        timestamp=datetime.utcnow()
    )
    db.add(activity)
    db.commit()
    return new_product

# جلب كل المنتجات لعرضها في الداش بورد
@app.get("/api/products", response_model=list[ProductResponse], tags=["📦 Inventory"])
def get_products(db: Session = Depends(get_db)):
    return db.query(Product).all()

@app.put("/api/products/{product_id}", response_model=ProductResponse, tags=["📦 Inventory"])
def update_product(product_id: int, product: ProductCreate, db: Session = Depends(get_db)):
    db_product = db.query(Product).filter(Product.id == product_id).first()
    if not db_product:
        raise HTTPException(status_code=404, detail="Product not found")

    db_product.name = product.name
    db_product.category = product.category
    db_product.price = product.price
    db_product.stock = product.stock

    db.commit()
    db.refresh(db_product)

    activity = Activity(
        action="Updated",
        details=f"Updated product '{db_product.name}'",
        timestamp=datetime.utcnow()
    )
    db.add(activity)
    db.commit()
    return db_product

@app.delete("/api/products/{product_id}", tags=["📦 Inventory"])
def delete_product(product_id: int, db: Session = Depends(get_db)):
    db_product = db.query(Product).filter(Product.id == product_id).first()
    if not db_product:
        raise HTTPException(status_code=404, detail="Product not found")

    activity = Activity(
        action="Deleted",
        details=f"Deleted product '{db_product.name}'",
        timestamp=datetime.utcnow()
    )
    db.add(activity)
    db.commit()
    db.delete(db_product)
    db.commit()
    return {"message": "Product deleted successfully"}

# جلب سجل النشاطات
@app.get("/api/activities", response_model=list[ActivityResponse], tags=["📊 Activities"])
def get_activities(db: Session = Depends(get_db)):
    return db.query(Activity).order_by(Activity.timestamp.desc()).all()
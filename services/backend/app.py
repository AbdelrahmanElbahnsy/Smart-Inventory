from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS
import os

# 1. إعداد السيرفر
app = Flask(__name__)

# تفعيل الـ CORS بشكل كامل للسماح للفرونت (بورت 5500) بالوصول
CORS(app) 

# 2. إعدادات الداتا بيز (الربط مع PostgreSQL داخل الدوكر)
# PostgreSQL via Docker service smart-inventory-db
DB_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://inventory:inventory123@smart-inventory-db:5432/inventory_db",
)
app.config['SQLALCHEMY_DATABASE_URI'] = DB_URL
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# 3. تصميم جدول الداتا بيز
class Product(db.Model):
    __tablename__ = 'products' # التأكد من مطابقة اسم الجدول في الجلسات السابقة
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    category = db.Column(db.String(50), nullable=False)
    price = db.Column(db.Float, nullable=False)
    stock = db.Column(db.Integer, nullable=False)

# 4. إنشاء الجداول داخل PostgreSQL عند التشغيل
with app.app_context():
    db.create_all()

# --- المسارات (Routes) كما هي في كودك ---
@app.route('/', methods=['GET'])
def home():
    return "<h1>🚀 Backend Server & PostgreSQL are running successfully!</h1>"

@app.route('/api/products', methods=['GET'])
def get_products():
    products = Product.query.all()
    output = []
    for p in products:
        output.append({
            'id': p.id,
            'name': p.name,
            'category': p.category,
            'price': p.price,
            'stock': p.stock
        })
    return jsonify(output)

@app.route('/api/products', methods=['POST'])
def add_product():
    data = request.get_json() 
    new_product = Product(
        name=data['name'],
        category=data['category'],
        price=data['price'],
        stock=data['stock']
    )
    db.session.add(new_product)
    db.session.commit()
    return jsonify({'message': 'Product added successfully!'}), 201

@app.route('/api/products/<int:id>', methods=['DELETE'])
def delete_product(id):
    product = Product.query.get(id) 
    if product:
        db.session.delete(product)
        db.session.commit()
        return jsonify({'message': 'Product deleted!'}), 200
    return jsonify({'message': 'Product not found!'}), 404

# 6. تشغيل السيرفر على بورت 8000 ليتوافق مع Docker Mapping
if __name__ == '__main__':
    # host='0.0.0.0' ضرورية جداً ليعمل الكود داخل الحاوية
    app.run(host='0.0.0.0', port=8000, debug=True)
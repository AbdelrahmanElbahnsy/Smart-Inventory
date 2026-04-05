import requests
import time
import random

# عنوان الباك إند
API_URL = "http://localhost:9000/api/products"

# فئات جديدة وشاملة لتنويع البيانات
CATEGORIES = [
    "Laptops", "Phones", "Audio", "Gaming", 
    "Smart Home", "Displays", "Storage", "Printers", 
    "Accessories", "Networking", "Cameras", "Wearables",
    "Servers", "Drones", "GPU Units", "Cyber Security", "VR/AR"
]

# براندات عالمية لتوليد أسماء منتجات احترافية
BRANDS = [
    "Apple", "Samsung", "Sony", "Dell", "HP", "Logitech", "Asus", "LG", 
    "Lenovo", "MSI", "Razer", "Google", "Cisco", "Nvidia", "DJI", "Intel"
]
MODELS = ["Pro", "Ultra", "Enterprise", "Quantum", "Super", "Nano", "Wireless", "Stealth", "Prime"]

def generate_mega_inventory():
    list_of_products = []
    for i in range(1, 101):
        brand = random.choice(BRANDS)
        category = random.choice(CATEGORIES)
        model = random.choice(MODELS)
        
        # توليد اسم منتج احترافي
        name = f"{brand} {model} {category[:-1]} X{i}"
        
        product = {
            "name": name,
            "category": category,
            "price": round(random.uniform(20.0, 5000.0), 2), # أسعار متنوعة من إكسسوارات لسيرفرات
            "stock": random.randint(1, 120) # كميات عشوائية لخلق تنبيهات Low Stock
        }
        list_of_products.append(product)
    return list_of_products

def seed_database():
    all_products = generate_mega_inventory()
    print(f"🚀 جاري ضخ {len(all_products)} منتج بـ {len(CATEGORIES)} فئة مختلفة...")
    
    success_count = 0
    try:
        for product in all_products:
            response = requests.post(API_URL, json=product)
            if response.status_code in [200, 201]:
                success_count += 1
                if success_count % 20 == 0:
                    print(f"✅ تم إضافة {success_count} منتج بنجاح...")
            else:
                print(f"❌ فشل إضافة {product['name']}: {response.text}")
            
        print(f"\n🎉 مبروك! عندك الآن {success_count} منتج في الداتا بيز.")
        print("افتح الداش بورد واعمل Ctrl + F5 وشوف 'كرنفال' الألوان في الـ Stock Distribution.")
        
    except requests.exceptions.ConnectionError:
        print("⚠️ خطأ: مش قادر أوصل للباك إند. تأكد إن الحاويات شغالة (docker-compose up).")

if __name__ == "__main__":
    seed_database()
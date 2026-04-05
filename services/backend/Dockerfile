# smart-inventory-backend
FROM python:3.11-slim

LABEL org.opencontainers.image.title="smart-inventory-backend" \
      org.opencontainers.image.description="Smart Inventory FastAPI service"

# 2. تحديد مكان الشغل جوه الحاوية (الكونتينر)
WORKDIR /app

# 3. تسطيب أدوات النظام اللي بيحتاجها البايثون عشان يكلم PostgreSQL وتشفير الباسوردات
RUN apt-get update && apt-get install -y \
    build-essential \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# 4. نسخ ملف المكتبات أولاً (عشان سرعة البناء في المرات الجاية)
COPY requirements.txt .

# 5. تسطيب كل المكتبات المطلوبة (FastAPI, SQLAlchemy, psycopg2, etc.)
RUN pip install --no-cache-dir -r requirements.txt

# 6. نسخ كل ملفات الباك إند الباقية
COPY . .

# 7. افتح البورت اللي السيرفر بيخرج منه البيانات
EXPOSE 8000

# 8. الأمر اللي هيقوم السيرفر أول ما الكونتينر يشتغل
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
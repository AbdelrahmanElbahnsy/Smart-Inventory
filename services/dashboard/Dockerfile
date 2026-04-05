# smart-inventory-frontend
FROM nginx:1.25-alpine

LABEL org.opencontainers.image.title="smart-inventory-frontend" \
      org.opencontainers.image.description="Smart Inventory dashboard (static UI)"

# تحديد مكان العمل داخل الحاوية
WORKDIR /usr/share/nginx/html

# مسح الملفات الافتراضية
RUN rm -rf ./*

# نسخ ملفات الداش بورد
COPY . .

# تأمين الحاوية (صلاحيات القراءة فقط)
RUN chmod -R 755 /usr/share/nginx/html

# فتح بورت الويب
EXPOSE 80

# تشغيل السيرفر
ENTRYPOINT ["nginx", "-g", "daemon off;"]
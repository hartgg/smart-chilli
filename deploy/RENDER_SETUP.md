# ขึ้นออนไลน์: Vercel + Render Free + Supabase

โค้ดเตรียมสำหรับ cloud แล้ว แต่ต้องกรอก secret และทดสอบบริการจริงก่อนถือว่า deploy สำเร็จ
ห้ามเพิ่มรหัสผ่าน, service role key หรือ connection string ที่มีรหัสจริงลง GitHub

## 1. โมเดลใน private Storage

ใช้ Supabase project `lsfdbaiyoxhqforbzuxh` bucket `leaf-images` ที่เป็น Private
สร้างโฟลเดอร์ `models` แล้วอัปโหลด `ml_weights/mobilenetv2.onnx` เข้าไป
ต้องได้ object path `models/mobilenetv2.onnx` (ไม่ใช่ best.pt)
ไม่ต้องสร้าง public URL; backend ดาวน์โหลดผ่าน secret และตรวจ SHA256 ก่อนเปิดบริการ
ไฟล์ ONNX ถูกแปลงจาก best.pt เดิม ไม่มีการเทรนใหม่

## 2. สร้าง Render Web Service

- New → Web Service → เชื่อม `hartgg/smart-chilli`
- Branch: main
- Name: smart-chilli-api (เปลี่ยนได้ถ้าซ้ำ)
- Runtime: Docker
- Root Directory: เว้นว่าง
- Dockerfile Path: ./Dockerfile
- Instance: Free
- Health check: /health
- ไม่ต้องกรอก build/start command เพราะอยู่ใน Dockerfile

ตั้งค่า Environment ต่อไปนี้ **ในหน้า Render โดยตรง**:

| Key | Value |
|---|---|
| SUPABASE_URL | https://lsfdbaiyoxhqforbzuxh.supabase.co |
| SUPABASE_BUCKET | leaf-images |
| SUPABASE_SERVICE_ROLE_KEY | legacy service_role จาก Supabase Project Settings → API Keys (เป็น secret ห้ามนำไป frontend) |
| DATABASE_URL | PostgreSQL URI แบบ Session pooler จากปุ่ม Connect ใน Supabase ใส่รหัสฐานข้อมูลแทน placeholder แล้วเติม ?sslmode=require |

ใช้ hostname/user จาก Connect ของโปรเจกต์จริง ไม่เดาชื่อ pooler
Session pooler ใช้พอร์ต 5432 และรองรับ IPv4
ถ้ารหัสมีอักขระพิเศษ ต้อง percent-encode รหัสเมื่อใส่ใน URI
อย่าแนบภาพหน้าจอที่เห็นรหัสหรือ key; ส่งได้เฉพาะชื่อ key กับข้อความ error ที่ปิดค่าแล้ว

Docker ตั้ง INFERENCE_BACKEND=onnx, STORAGE_BACKEND=supabase, DATABASE_SCHEMA=smart_chilli ให้แล้ว
เมื่อเริ่มจะสร้าง schema เฉพาะของแอปที่ไม่ให้ anon/authenticated เข้าถึงโดยตรง
ไม่ย้ายข้อมูล SQLite เดิมอัตโนมัติ ฐานข้อมูล cloud เริ่มเป็นชุดใหม่

หลัง Deploy ตรวจ `https://ชื่อบริการ.onrender.com/health` ต้องได้ status ok
หาก startup แจ้ง model missing ให้ตรวจ object path และสิทธิ์ key; checksum mismatch ให้ใช้อาร์ติแฟกต์ที่ตรงกับ model-metadata.json
ยังไม่ถือว่าได้ตรวจการเชื่อม Supabase จริงจนกว่าจะผ่านการรับภาพ/อ่านผลบนบริการนี้

## 3. Vercel

- Import repository `hartgg/smart-chilli`
- Framework: Next.js
- Root Directory: frontend
- Environment variable: BACKEND_URL = URL HTTPS ของ Render (ไม่มี slash ท้าย)
- Deploy หลัง Render health พร้อม แล้วลองส่งภาพจริงหนึ่งภาพ

ไม่มี secret ของ Supabase ใน Vercel frontend และไม่มี NEXT_PUBLIC_SERVICE_ROLE_KEY
Next.js ส่ง /api ไป backend ฝั่งเซิร์ฟเวอร์
ภาพที่บันทึกใน bucket private จะส่งกลับด้วย URL ลงลายเซ็นอายุ 10 นาที ผ่าน endpoint ของผลตรวจ
การกดเปิด/รีเฟรชผลจะขอ URL ใหม่ ไม่เก็บ URL ที่หมดอายุในฐานข้อมูล

## ขอบเขตของเดโม

บริการยังไม่มีล็อกอิน ทุกคนที่มีลิงก์แอปสามารถเรียกดูผลเดโมได้ แม้ bucket ไม่ public
ใช้ภาพใบพริกสำหรับสาธิตเท่านั้น ก่อนเก็บข้อมูลผู้ใช้จริงต้องเพิ่มบัญชีและตรวจสิทธิ์
Render Free พักเมื่อไม่มี traffic; ตัวจำลองไม่ทำงานขณะพักและไม่เติมข้อมูลย้อนหลัง
PostgreSQL และไฟล์ที่ Supabase ยังอยู่ แต่ Supabase Free เองมีเงื่อนไขการพัก/โควตา
ทดสอบหน่วยความจำในเครื่องเป็นเพียงข้อมูลประกอบ ต้องตรวจจริงบน Render Free อีกครั้ง
ไม่รับรองความพร้อมใช้งานตลอดเวลาและไม่เปิด keep-alive เพื่อหลบเงื่อนไขบริการ

เอกสาร: https://render.com/docs/free และ https://supabase.com/docs/guides/database/connecting-to-postgres

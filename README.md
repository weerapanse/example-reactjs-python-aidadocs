# AIDA Docs — React + Python Example

ตัวอย่างการเชื่อมต่อ [AIDA Docs](https://aidadocs.ekasarn.com) เข้ากับแอปของคุณ

**Frontend:** React + TypeScript + Vite
**Backend:** Python + FastAPI

## How It Works

```
                      ┌──────────────┐
                      │  AIDA Docs   │
                      │   Server     │
                      └──┬───────┬───┘
            GET document.url   POST callbackUrl
                      │           │
              ┌───────▼───────────▼────────┐
              │     Your Backend (FastAPI)  │
              │     localhost:8000          │
              │     (tunneled via ngrok)    │
              └───────▲────────────────────┘
                      │
              ┌───────┴────────────────────┐
              │     Your Frontend (React)  │
              │     localhost:3000          │
              └────────────────────────────┘
```

1. ผู้ใช้อัปโหลดไฟล์ผ่าน Frontend → Backend เก็บไฟล์ + สร้าง editor config
2. Frontend โหลด AIDA Docs script แล้วเปิด editor ด้วย config
3. AIDA Docs server ดาวน์โหลดไฟล์จาก `document.url` (backend ของคุณ)
4. ผู้ใช้แก้ไข → AIDA Docs POST ไฟล์ที่แก้ไขกลับมาที่ `callbackUrl`

## Quick Start

### 1. Clone & Install

```bash
git clone git@github.com:weerapanse/example-reactjs-python-aidadocs.git
cd example-reactjs-python-aidadocs

# Backend
cd backend
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt

# Frontend
cd ../frontend
npm install
```

### 2. Configure .env

```bash
cp .env.example .env
```

แก้ไขไฟล์ `.env`:

```
AIDADOCS_HOST=https://aidadocs.ekasarn.com
AIDADOCS_LICENSE_KEY=your-license-key-here
API_PUBLIC_URL=https://xxxx.ngrok-free.app   # ← จาก step 3
```

### 3. Start ngrok (Development)

เนื่องจาก AIDA Docs server ต้อง HTTP request มาที่ backend ของคุณ แต่ backend รันบน localhost — ใช้ ngrok สร้าง tunnel:

```bash
ngrok http 8000
```

คัดลอก URL ที่ได้ (เช่น `https://xxxx-xx-xx.ngrok-free.app`) ไปใส่ `API_PUBLIC_URL` ใน `.env`

### 4. Run

เปิด 2 terminal:

```bash
# Terminal 1 — Backend
cd backend
source venv/bin/activate
python main.py
```

```bash
# Terminal 2 — Frontend
cd frontend
npm run dev
```

### 5. Use

เปิด http://localhost:3000 → อัปโหลดไฟล์ → Editor จะเปิดขึ้นมา

## Project Structure

```
├── .env.example          # Environment variables template
├── backend/
│   ├── main.py           # FastAPI — upload, download, callback
│   ├── requirements.txt
│   └── uploads/          # Uploaded files (gitignored)
├── frontend/
│   ├── src/
│   │   ├── main.tsx       # Router setup
│   │   ├── UploadPage.tsx # File upload UI
│   │   └── EditorPage.tsx # AIDA Docs editor wrapper
│   ├── package.json
│   └── vite.config.ts    # Dev proxy /api → localhost:8000
└── README.md
```

## Key Concepts

### Document URL (`document.url`)
URL ที่ AIDA Docs server จะ GET ไฟล์เอกสารของคุณ — ต้องเข้าถึงได้จากภายนอก (ไม่ใช่ localhost)

### Callback URL (`callbackUrl`)
URL ที่ AIDA Docs server จะ POST แจ้งสถานะ + ส่งไฟล์ที่แก้ไขกลับมา — ต้องเข้าถึงได้จากภายนอกเช่นกัน

### Document Key (`document.key`)
ระบุ editing session — **ต้องเปลี่ยนทุกครั้งที่บันทึก** ไม่งั้น editor จะแสดงเวอร์ชันที่ cache ไว้

### License Domain
เมื่อซื้อ license ลงทะเบียนโดเมนเป็น `localhost` สำหรับ dev — AIDA Docs ตรวจสอบจาก browser Origin header ซึ่งมาจาก frontend (localhost:3000)

## API Documentation

อ่านเอกสาร API ฉบับเต็มได้ที่: https://aidadocs.ekasarn.com/docs.html

## License

MIT

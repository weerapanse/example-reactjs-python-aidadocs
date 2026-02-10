# AIDA Docs — React + Python Example

A ready-to-run example for integrating [AIDA Docs](https://aidadocs.ekasarn.com) into your web application.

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

1. User uploads a file via Frontend → Backend stores it and creates an editor config
2. Frontend loads the AIDA Docs script and opens the editor with the config
3. AIDA Docs server downloads the file from `document.url` (your backend)
4. User edits → AIDA Docs POSTs the edited file back to your `callbackUrl`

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

Edit the `.env` file:

```
AIDADOCS_HOST=https://aidadocs.ekasarn.com
AIDADOCS_LICENSE_KEY=your-license-key-here
API_PUBLIC_URL=https://xxxx.ngrok-free.app   # ← from step 3
```

### 3. Start ngrok (Development)

AIDA Docs server needs to make HTTP requests to your backend, but your backend runs on localhost. Use ngrok to create a public tunnel:

```bash
ngrok http 8000
```

Copy the URL you get (e.g. `https://xxxx-xx-xx.ngrok-free.app`) and set it as `API_PUBLIC_URL` in your `.env`

### 4. Run

Open 2 terminals:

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

Open http://localhost:3000 → Upload a file → The editor will open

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
The URL where AIDA Docs server will GET your document file — must be publicly accessible (not localhost).

### Callback URL (`callbackUrl`)
The URL where AIDA Docs server will POST status updates and the edited file — must also be publicly accessible.

### Document Key (`document.key`)
Identifies an editing session — **must change after each save**. Otherwise the editor will show the cached version instead of the newly saved file.

### License Domain
When purchasing a license, register the domain as `localhost` for development. AIDA Docs validates the browser's Origin header, which comes from the frontend (localhost:3000).

## API Documentation

Full API documentation: https://aidadocs.ekasarn.com/docs.html

## License

MIT

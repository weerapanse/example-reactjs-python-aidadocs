"""
AIDA Docs Example — Python Backend (FastAPI)

This backend provides 3 endpoints:
  POST /api/documents/upload     — Upload a document file
  GET  /api/documents/{id}/download  — Serve the document file (called by AIDA Docs server)
  POST /api/documents/{id}/callback  — Receive save notifications from AIDA Docs
"""

import os
import uuid
import json
import httpx
from pathlib import Path
from datetime import datetime

from fastapi import FastAPI, UploadFile, File, Request
from fastapi.responses import FileResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

load_dotenv(dotenv_path=Path(__file__).resolve().parent.parent / ".env")

app = FastAPI(title="AIDA Docs Example")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Config from .env ---
AIDADOCS_HOST = os.getenv("AIDADOCS_HOST", "https://aidadocs.ekasarn.com")
LICENSE_KEY = os.getenv("AIDADOCS_LICENSE_KEY", "")
API_PUBLIC_URL = os.getenv("API_PUBLIC_URL", "http://localhost:8000")
UPLOAD_DIR = Path(__file__).parent / "uploads"
UPLOAD_DIR.mkdir(exist_ok=True)

# In-memory document store (use a database in production)
documents: dict[str, dict] = {}


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/api/documents/upload")
async def upload_document(file: UploadFile = File(...)):
    """Upload a document and return editor config."""

    # Generate unique document ID
    doc_id = str(uuid.uuid4())[:8]

    # Generate unique key (IMPORTANT: must change after each save)
    doc_key = f"{doc_id}-{datetime.now().strftime('%Y%m%d%H%M%S')}"

    # Determine file extension
    ext = file.filename.rsplit(".", 1)[-1].lower() if "." in file.filename else "docx"

    # Save file to disk
    file_path = UPLOAD_DIR / f"{doc_id}.{ext}"
    content = await file.read()
    file_path.write_bytes(content)

    # Store document metadata
    documents[doc_id] = {
        "id": doc_id,
        "key": doc_key,
        "filename": file.filename,
        "ext": ext,
        "path": str(file_path),
        "uploaded_at": datetime.now().isoformat(),
    }

    # Build editor config for the frontend
    editor_config = {
        "document": {
            "fileType": ext,
            "key": doc_key,
            "title": file.filename,
            "url": f"{API_PUBLIC_URL}/api/documents/{doc_id}/download",
        },
        "editorConfig": {
            "callbackUrl": f"{API_PUBLIC_URL}/api/documents/{doc_id}/callback",
            "mode": "edit",
            "lang": "th",
            "customization": {
                "forcesave": True,
            },
        },
    }

    return {
        "documentId": doc_id,
        "editorConfig": editor_config,
        "aidadocsHost": AIDADOCS_HOST,
        "licenseKey": LICENSE_KEY,
    }


@app.get("/api/documents/{doc_id}/download")
def download_document(doc_id: str):
    """
    Serve the document file.
    AIDA Docs server calls this URL to fetch the document for editing.
    """
    doc = documents.get(doc_id)
    if not doc:
        return JSONResponse({"error": "Document not found"}, status_code=404)

    file_path = Path(doc["path"])
    if not file_path.exists():
        return JSONResponse({"error": "File not found"}, status_code=404)

    return FileResponse(
        file_path,
        filename=doc["filename"],
        media_type="application/octet-stream",
    )


@app.post("/api/documents/{doc_id}/callback")
async def document_callback(doc_id: str, request: Request):
    """
    Receive save notifications from AIDA Docs.

    AIDA Docs sends a POST with JSON body containing:
      - status: 1 = editing, 2 = ready to save, 6 = force-save
      - url: download link for the edited document (when status = 2 or 6)
      - key: the document key

    You MUST always return {"error": 0} — otherwise the document
    becomes "forgotten" and temporary files won't be cleaned up.
    """
    body = await request.json()
    status = body.get("status")
    url = body.get("url")

    print(f"[Callback] doc={doc_id} status={status} url={url}")

    # Status 2 = document closed, ready to save
    # Status 6 = force-save while still editing
    if status in (2, 6) and url:
        doc = documents.get(doc_id)
        if doc:
            # Download the edited file from AIDA Docs
            async with httpx.AsyncClient() as client:
                resp = await client.get(url)
                if resp.status_code == 200:
                    Path(doc["path"]).write_bytes(resp.content)
                    print(f"[Callback] Saved {doc['filename']} ({len(resp.content)} bytes)")

                    # Generate new key for next edit session
                    doc["key"] = f"{doc_id}-{datetime.now().strftime('%Y%m%d%H%M%S')}"

    # IMPORTANT: Always return {"error": 0}
    return {"error": 0}


@app.get("/api/documents")
def list_documents():
    """List all uploaded documents."""
    return [
        {
            "id": doc["id"],
            "filename": doc["filename"],
            "uploaded_at": doc["uploaded_at"],
        }
        for doc in documents.values()
    ]


if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("API_PORT", "8000"))
    uvicorn.run("main:app", host="0.0.0.0", port=port, reload=True)

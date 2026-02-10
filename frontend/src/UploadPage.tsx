import { useState, useRef } from "react";
import { useNavigate } from "react-router-dom";

export function UploadPage() {
  const [uploading, setUploading] = useState(false);
  const [dragOver, setDragOver] = useState(false);
  const fileRef = useRef<HTMLInputElement>(null);
  const navigate = useNavigate();

  async function handleUpload(file: File) {
    setUploading(true);
    try {
      const form = new FormData();
      form.append("file", file);

      const res = await fetch("/api/documents/upload", { method: "POST", body: form });
      const data = await res.json();

      // Navigate to editor with config in state
      navigate(`/editor/${data.documentId}`, { state: data });
    } catch (err) {
      alert("Upload failed: " + err);
    } finally {
      setUploading(false);
    }
  }

  function onDrop(e: React.DragEvent) {
    e.preventDefault();
    setDragOver(false);
    const file = e.dataTransfer.files[0];
    if (file) handleUpload(file);
  }

  function onChange(e: React.ChangeEvent<HTMLInputElement>) {
    const file = e.target.files?.[0];
    if (file) handleUpload(file);
  }

  return (
    <div style={{ display: "flex", justifyContent: "center", alignItems: "center", minHeight: "100vh", background: "#f3f4f6", fontFamily: "system-ui, sans-serif" }}>
      <div style={{ textAlign: "center", maxWidth: 500, padding: 40 }}>
        <h1 style={{ fontSize: 28, color: "#1f2937", marginBottom: 8 }}>AIDA Docs Example</h1>
        <p style={{ color: "#6b7280", marginBottom: 32 }}>Upload a document to open it in the editor</p>

        <div
          onClick={() => fileRef.current?.click()}
          onDragOver={(e) => { e.preventDefault(); setDragOver(true); }}
          onDragLeave={() => setDragOver(false)}
          onDrop={onDrop}
          style={{
            border: `2px dashed ${dragOver ? "#5f4ddd" : "#d1d5db"}`,
            borderRadius: 12,
            padding: "48px 32px",
            cursor: "pointer",
            background: dragOver ? "#f5f3ff" : "#fff",
            transition: "all 0.2s",
          }}
        >
          {uploading ? (
            <p style={{ color: "#5f4ddd", fontWeight: 600 }}>Uploading...</p>
          ) : (
            <>
              <p style={{ fontSize: 40, marginBottom: 8 }}>+</p>
              <p style={{ color: "#374151", fontWeight: 600 }}>Click or drag a file here</p>
              <p style={{ color: "#9ca3af", fontSize: 13, marginTop: 8 }}>
                Supports: docx, xlsx, pptx, pdf, odt, txt, csv
              </p>
            </>
          )}
        </div>

        <input ref={fileRef} type="file" hidden onChange={onChange} accept=".docx,.xlsx,.pptx,.doc,.xls,.ppt,.odt,.ods,.odp,.pdf,.txt,.csv,.rtf" />
      </div>
    </div>
  );
}

import { useEffect, useRef } from "react";
import { useLocation, useNavigate } from "react-router-dom";

declare global {
  interface Window {
    DocsAPI: {
      DocEditor: new (id: string, config: Record<string, unknown>) => { destroyEditor: () => void };
    };
  }
}

export function EditorPage() {
  const location = useLocation();
  const navigate = useNavigate();
  const editorRef = useRef<{ destroyEditor: () => void } | null>(null);
  const data = location.state as {
    documentId: string;
    editorConfig: Record<string, unknown>;
    aidadocsHost: string;
    licenseKey: string;
  } | null;

  useEffect(() => {
    if (!data) {
      navigate("/");
      return;
    }

    // Load AIDA Docs API script
    const script = document.createElement("script");
    script.src = `${data.aidadocsHost}/web/apps/api/documents/api.js?license=${data.licenseKey}`;
    script.onload = () => {
      // Initialize the editor
      editorRef.current = new window.DocsAPI.DocEditor("editor-container", data.editorConfig);
    };
    document.head.appendChild(script);

    return () => {
      editorRef.current?.destroyEditor();
      document.head.removeChild(script);
    };
  }, [data, navigate]);

  if (!data) return null;

  return (
    <div style={{ width: "100%", height: "100vh" }}>
      <div id="editor-container" style={{ width: "100%", height: "100%" }} />
    </div>
  );
}

import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import { BrowserRouter, Routes, Route } from "react-router-dom";
import { UploadPage } from "./UploadPage.tsx";
import { EditorPage } from "./EditorPage.tsx";

createRoot(document.getElementById("root")!).render(
  <StrictMode>
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<UploadPage />} />
        <Route path="/editor/:documentId" element={<EditorPage />} />
      </Routes>
    </BrowserRouter>
  </StrictMode>
);

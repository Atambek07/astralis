// Точка входа фронтенда. Полноценная UI-композиция появится в SPEC 3.
import { StrictMode } from "react";
import { createRoot } from "react-dom/client";

const rootElement = document.getElementById("root");

if (!rootElement) {
  throw new Error("Root element #root not found.");
}

createRoot(rootElement).render(
  <StrictMode>
    <main style={{ fontFamily: "system-ui, sans-serif", padding: "2rem" }}>
      <h1>ASTRALIS + IMPACT</h1>
      <p>Autonomous Space Triage &amp; Resilience Analytics + Integrated Medical Predictive Analytics.</p>
      <p>Frontend scaffold complete. Dashboard implementation is owned by Frontend-agent (SPEC 3).</p>
    </main>
  </StrictMode>,
);

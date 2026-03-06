import React from "react";
import { createRoot } from "react-dom/client";
import App from "./App.jsx";
import { MetricsProvider } from "./contexts/MetricsContext.jsx";
import "./styles.css";

const root = createRoot(document.getElementById("root"));
root.render(
  <MetricsProvider>
    <App />
  </MetricsProvider>
);

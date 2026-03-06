import { createContext, useContext, useState, useEffect } from "react"
import axios from "axios"

const MetricsContext = createContext(null);

export function MetricsProvider({ children }) {
  const [metrics, setMetrics] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    const url = import.meta.env.VITE_METRICS_URL;
    if (!url) {
      setError("VITE_METRICS_URL is not configured");
      setLoading(false);
      return;
    }

    async function fetchMetrics() {
      try {
        // Axios automatically throws for non-2xx responses
        const res = await axios.get(url);
        
        // Axios automatically parses JSON into res.data
        const data = res.data;
        
        setMetrics(Array.isArray(data) ? data : data.metrics ?? []);
      } catch (err) {
        // Axios wraps the error. You might want to access err.response.data for server errors,
        // but to keep logic identical to your snippet, we use err.message.
        setError(err.message);
        setMetrics([]);
      } finally {
        setLoading(false);
      }
    }

    fetchMetrics();
  }, []);

  return (
    <MetricsContext.Provider value={{ metrics, loading, error }}>
      {children}
    </MetricsContext.Provider>
  );
}

export function useMetrics() {
  const ctx = useContext(MetricsContext);
  if (!ctx) {
    throw new Error("useMetrics must be used within a MetricsProvider");
  }
  return ctx;
}
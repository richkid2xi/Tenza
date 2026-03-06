import { useMetrics } from "../contexts/MetricsContext.jsx";
import CountUp from "react-countup";

const DEFAULT_METRICS = [
  { icon: "calendar", value: "15+", label: "Years Skating" },
  { icon: "event", value: "200+", label: "Events Performed" },
  { icon: "boot", value: "1K+", label: "Boots Sold" },
  { icon: "skater", value: "500+", label: "Happy Skaters" },
];

function MetricIcon({ type }) {
  const icons = {
    calendar: (
      <svg viewBox="0 0 24 24" role="img" focusable="false">
        <rect x="4" y="6" width="16" height="14" rx="2" fill="none" stroke="currentColor" strokeWidth="1.5" />
        <path d="M8 3v6M16 3v6" stroke="currentColor" strokeWidth="1.5" />
        <line x1="4" y1="10" x2="20" y2="10" stroke="currentColor" strokeWidth="1.5" />
      </svg>
    ),
    event: (
      <svg viewBox="0 0 24 24" role="img" focusable="false">
        <circle cx="12" cy="12" r="9" fill="none" stroke="currentColor" strokeWidth="1.5" />
        <path d="M12 7v5l4 2" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" />
      </svg>
    ),
    boot: (
      <svg viewBox="0 0 24 24" role="img" focusable="false">
        <path d="M7 8c0-1 1-2 2-2h6c1 0 2 1 2 2v2c0 1-.5 2-1 2.5v6c0 1-1 2-2 2h-4c-1 0-2-1-2-2v-6c-.5-.5-1-1.5-1-2.5V8z" fill="none" stroke="currentColor" strokeWidth="1.5" />
        <line x1="9" y1="10" x2="15" y2="10" stroke="currentColor" strokeWidth="1.5" />
      </svg>
    ),
    skater: (
      <svg viewBox="0 0 24 24" role="img" focusable="false">
        <circle cx="12" cy="5" r="2" fill="currentColor" />
        <path d="M12 8v6M8 10l4-2 4 2M8 14l4 4 4-4" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round" />
      </svg>
    ),
  };
  return icons[type] || null;
}

export default function Metrics() {
  const { metrics: fetchedMetrics, loading, error } = useMetrics();

  // Use fetched metrics if available and no error, otherwise use defaults
  const metrics = (!error && fetchedMetrics.length > 0) ? fetchedMetrics : DEFAULT_METRICS;

  return (
    <section className="metrics" id="metrics" data-loading={loading} data-error={!!error}>
      <div className="metrics-grid">
        {metrics.map((metric, index) => {
          // Parse number and suffix (e.g., "1K+" -> 1 and "K+")
          const numericValue = parseInt(metric.value.toString().replace(/[^0-9]/g, ""), 10) || 0;
          const suffix = metric.value.toString().replace(/[0-9]/g, "");

          return (
            <div
              key={metric.label}
              className="metric-card"
              style={{
                animationDelay: `${index * 0.1}s`,
                animation: 'fadeInUp 0.6s ease-out forwards',
                opacity: 0
              }}
            >
              <div className="metric-icon">
                <MetricIcon type={metric.icon} />
              </div>
              <div className="metric-value">
                <CountUp
                  end={numericValue}
                  suffix={suffix}
                  duration={2}
                  enableScrollSpy
                  scrollSpyOnce
                />
              </div>
              <div className="metric-label">{metric.label}</div>
            </div>
          );
        })}
      </div>
    </section>
  );
}
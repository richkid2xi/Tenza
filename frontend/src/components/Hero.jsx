import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import CountUp from "react-countup"; // Import the lib
import BookingModal from "./BookingModal";
import { useMetrics } from "../contexts/MetricsContext.jsx";

const DEFAULT_STATS = [
  { value: "200+", label: "Events" },
  { value: "1000+", label: "Boots Sold" }, 
  { value: "500+", label: "Happy Skaters" },
];

export default function Hero() {
  const [isBookingModalOpen, setIsBookingModalOpen] = useState(false);
  const navigate = useNavigate();
  const { metrics, loading, error } = useMetrics();

  useEffect(() => {
    const handleScroll = () => {
      const scrolled = window.scrollY;
      const heroContent = document.querySelector(".hero-content");
      if (heroContent) {
        heroContent.style.transform = `translateY(${scrolled * 0.3}px)`;
        heroContent.style.opacity = `${1 - scrolled / 600}`;
      }
    };
    window.addEventListener("scroll", handleScroll);
    return () => window.removeEventListener("scroll", handleScroll);
  }, []);

  const renderStats = () => {
    if (loading) return <div className="stat-loader">Loading stats...</div>;

    const displayData = (!error && metrics && metrics.length > 0)
      ? metrics
      : DEFAULT_STATS;

    return displayData.map((stat, index) => {
      // Regex to separate the number (e.g., 200) from the suffix (e.g., +)
      const numericValue = parseInt(stat.value.toString().replace(/[^0-9]/g, ""), 10);
      const suffix = stat.value.toString().replace(/[0-9]/g, "");

      return (
        <div key={index}>
          <strong>
            <CountUp
              end={numericValue}
              suffix={suffix}
              duration={2.5}
              enableScrollSpy // Starts animation when the user scrolls to it
              scrollSpyOnce
            />
          </strong>
          <span>{stat.label || stat.name}</span>
        </div>
      );
    });
  };

  return (
    <>
      <section className="hero" id="home">
        <div className="hero-bg" role="presentation"></div>
        <div className="hero-content">
          <span className="hero-badge">EST. 2015 - TENDLE SKATE CULTURE</span>
          <h1 className="hero-title">LACE UP. <span>ROLL OUT.</span></h1>
          <p className="hero-copy">
            Wheels down. Volume up. This is where concrete meets creativity.
            I skate hard, fall harder, and roll back louder. Welcome to my world.
          </p>
          <div className="hero-actions">
            <button className="hero-btn primary" type="button" onClick={() => setIsBookingModalOpen(true)}>
              Book a Session
            </button>
            <button className="hero-btn ghost" type="button" onClick={() => navigate("/shop")}>
              Shop Boots
            </button>
          </div>
          <div className="hero-stats">
            {renderStats()}
          </div>
        </div>
      </section>

      <BookingModal isOpen={isBookingModalOpen} onClose={() => setIsBookingModalOpen(false)} />
    </>
  );
}
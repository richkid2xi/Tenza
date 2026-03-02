import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import BookingModal from "./BookingModal";

export default function Hero() {
  const [isBookingModalOpen, setIsBookingModalOpen] = useState(false);
  const navigate = useNavigate();

  useEffect(() => {
    // Parallax effect for hero background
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

  return (
    <>
      <section className="hero" id="home">
        <div className="hero-bg" role="presentation">
        </div>
        <div className="hero-content">
          <span className="hero-badge">EST. 2015 - TENZA SKATE CULTURE</span>
          <h1 className="hero-title">
            LACE UP.
            <span>ROLL OUT.</span>
          </h1>
          <p className="hero-copy">
            Premium handcrafted skating boots built for the streets, the rink, and
            everywhere in between. Tenza boots - lace up and own the floor.
          </p>
          <div className="hero-actions">
            <button
              className="hero-btn primary"
              type="button"
              onClick={() => setIsBookingModalOpen(true)}
            >
              Book a Session
            </button>
            <button
              className="hero-btn ghost"
              type="button"
              onClick={() => navigate("/shop")}
            >
              Shop Boots
            </button>
          </div>
          <div className="hero-stats">
            <div>
              <strong>200+</strong>
              <span>Events</span>
            </div>
            <div>
              <strong>1K+</strong>
              <span>Boots Sold</span>
            </div>
            <div>
              <strong>500+</strong>
              <span>Happy Skaters</span>
            </div>
          </div>
        </div>
      </section>

      <BookingModal
        isOpen={isBookingModalOpen}
        onClose={() => setIsBookingModalOpen(false)}
      />
    </>
  );
}

import { useState, useEffect } from "react";
import { useNavigate, useLocation } from "react-router-dom";
import BookingModal from "./BookingModal";

const navItems = [
  { label: "Home", action: "home" },
  { label: "About", action: "story" },
  { label: "Featured", action: "shop" },
  { label: "Gallery", action: "gallery" },
  { label: "Shop", action: "products" },
];

export default function Navbar() {
  const [isMenuOpen, setIsMenuOpen] = useState(false);
  const [isScrolled, setIsScrolled] = useState(false);
  const [isBookingModalOpen, setIsBookingModalOpen] = useState(false);
  const navigate = useNavigate();
  const location = useLocation();

  useEffect(() => {
    const handleScroll = () => {
      setIsScrolled(window.scrollY > 20);
    };

    window.addEventListener("scroll", handleScroll);
    return () => window.removeEventListener("scroll", handleScroll);
  }, []);

  const toggleMenu = () => {
    setIsMenuOpen(!isMenuOpen);
  };

  const closeMenu = () => {
    setIsMenuOpen(false);
  };

  const handleNavClick = (e, item) => {
    e.preventDefault();
    closeMenu();

    if (item.action === "home") {
      if (location.pathname !== "/") {
        navigate("/");
        setTimeout(() => window.scrollTo({ top: 0, behavior: "smooth" }), 100);
      } else {
        window.scrollTo({ top: 0, behavior: "smooth" });
      }
      return;
    }

    if (item.action === "products") {
      navigate("/shop");
      return;
    }

    if (location.pathname !== "/") {
      navigate("/");
      setTimeout(() => scrollToSection(item.action), 100);
    } else {
      scrollToSection(item.action);
    }
  };

  const scrollToSection = (targetId) => {
    const targetSection = document.getElementById(targetId);
    if (targetSection) {
      const offsetTop = targetSection.offsetTop - 60;
      window.scrollTo({
        top: offsetTop,
        behavior: "smooth",
      });
    }
  };

  return (
    <>
      <header className={`nav-wrap ${isScrolled ? "scrolled" : ""}`}>
        <div className="nav-inner">
        <div className="brand">
          <button 
            className="brand-btn"
            onClick={() => navigate("/")}
            aria-label="Home"
          >
            <span className="brand-text">TENDLE</span>
          </button>
        </div>

        <nav className={`nav-links ${isMenuOpen ? "active" : ""}`} aria-label="Primary">
          {navItems.map((item) => (
            <a 
              key={item.label} 
              href="#"
              onClick={(e) => handleNavClick(e, item)}
            >
              {item.label}
            </a>
          ))}
        </nav>

        <div className="nav-actions">
          <a className="social" href="https://instagram.com" aria-label="Instagram">
            <svg viewBox="0 0 24 24" role="img" focusable="false">
              <rect x="3" y="3" width="18" height="18" rx="5" />
              <circle cx="12" cy="12" r="4" />
              <circle cx="17" cy="7" r="1" />
            </svg>
          </a>

          <button 
            className="cta mobile-cta"
            type="button"
            onClick={() => {
              closeMenu();
              setIsBookingModalOpen(true);
            }}
          >
            Book Session
          </button>
          
          <button 
            className={`hamburger ${isMenuOpen ? "active" : ""}`} 
            onClick={toggleMenu}
            aria-label="Toggle menu"
            aria-expanded={isMenuOpen}
          >
            <span></span>
            <span></span>
            <span></span>
          </button>
        </div>
        </div>
      </header>

      <BookingModal 
        isOpen={isBookingModalOpen} 
        onClose={() => setIsBookingModalOpen(false)} 
      />
    </>
  );
}

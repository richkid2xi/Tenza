import { useState } from "react";

const navLinks = [
  { label: "Home", href: "#home" },
  { label: "Shop Boots", href: "#shop" },
  { label: "Gallery", href: "#gallery" },
  { label: "About", href: "#story" },
  { label: "Book Session", href: "#cta" },
];

const contactInfo = [
  { label: "Email", value: "hello@tendle.co" },
  { label: "Phone", value: "+233 243 122 2344" },
  { label: "Location", value: "Accra, Ghana" },
];

const socialLinks = [
  { icon: "instagram", label: "Instagram", href: "https://instagram.com" },
  { icon: "tiktok", label: "TikTok", href: "https://tiktok.com" },
  { icon: "youtube", label: "YouTube", href: "https://youtube.com" },
  { icon: "x", label: "X", href: "https://x.com" },
];

function SocialIcon({ type }) {
  const icons = {
    instagram: (
      <svg viewBox="0 0 24 24" role="img" focusable="false">
        <rect x="3" y="3" width="18" height="18" rx="5" fill="none" stroke="currentColor" strokeWidth="1.5" />
        <circle cx="12" cy="12" r="4" fill="none" stroke="currentColor" strokeWidth="1.5" />
        <circle cx="17.5" cy="6.5" r="1" fill="currentColor" />
      </svg>
    ),
    youtube: (
      <svg viewBox="0 0 24 24" role="img" focusable="false">
        <rect x="2" y="3" width="20" height="18" rx="2.18" fill="none" stroke="currentColor" strokeWidth="1.5" />
        <path d="M7 12.5l6-4v8l-6-4z" fill="currentColor" />
      </svg>
    ),
    tiktok: (
      <svg viewBox="0 0 24 24" role="img" focusable="false">
        <path d="M16 8.4c1.5 1 2.5 2.7 2.5 4.6 0 3.3-2.7 6-6 6s-6-2.7-6-6" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" />
        <path d="M12 3v10M18 5v8" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" />
      </svg>
    ),
    x: (
      <svg viewBox="0 0 24 24" role="img" focusable="false">
        <path d="M3 3l18 18M21 3L3 21" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round" />
      </svg>
    ),
  };

  return icons[type] || null;
}

export default function Footer() {
  const [email, setEmail] = useState("");

  const handleSubscribe = (e) => {
    e.preventDefault();
    setEmail("");
  };

  return (
    <footer className="footer">
      <div className="footer-content">
        <div className="footer-section footer-brand">
          <div className="footer-logo">
            <span className="logo-icon" aria-hidden="true">
              <svg viewBox="0 0 24 24" role="img" focusable="false">
                <rect x="2" y="2" width="20" height="20" rx="6" />
                <path d="M8 12.5l2.4 2.4 5.6-5.6" strokeWidth="2" fill="none" />
              </svg>
            </span>
            <span className="logo-text">TENDLE</span>
          </div>
          <p className="footer-desc">
            Premium skating boots and professional sessions for riders who live the culture. Handcrafted for the streets. Pay on delivery.
          </p>

          <form onSubmit={handleSubscribe} className="footer-signup">
            <input
              type="email"
              placeholder="Your email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              required
            />
            <button type="submit" className="signup-btn">JOIN</button>
          </form>

          <div className="footer-social">
            <span className="social-label">FOLLOW</span>
            <div className="social-links">
              {socialLinks.map((link) => (
                <a
                  key={link.icon}
                  href={link.href}
                  aria-label={link.label}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="social-btn"
                >
                  <SocialIcon type={link.icon} />
                </a>
              ))}
            </div>
          </div>
        </div>

        <div className="footer-section">
          <h4 className="footer-title">NAVIGATE</h4>
          <nav className="footer-nav">
            {navLinks.map((link) => (
              <a key={link.href} href={link.href} className="footer-link">
                {link.label}
              </a>
            ))}
          </nav>
        </div>

        <div className="footer-section">
          <h4 className="footer-title">CONTACT</h4>
          <div className="contact-list">
            {contactInfo.map((info) => (
              <div key={info.label} className="contact-item">
                <span className="contact-label">{info.label}</span>
                <span className="contact-value">{info.value}</span>
              </div>
            ))}
          </div>
        </div>
      </div>

      <div className="footer-bottom">
        <p className="footer-copyright">© 2026Tendle. All rights reserved.</p>
        <div className="footer-meta">
          <a href="#privacy" className="footer-meta-link">Privacy</a>
          <a href="#terms" className="footer-meta-link">Terms</a>
          <a href="https://elitron-portfolio.vercel.app/" target="_blank" rel="noopener noreferrer" className="footer-meta-link">Powered by Elitron</a>
        </div>
      </div>
    </footer>
  );
}

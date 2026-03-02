import { useEffect } from "react";
import { BrowserRouter, Routes, Route } from "react-router-dom";
import CTA from "./components/CTA.jsx";
import Footer from "./components/Footer.jsx";
import Gallery from "./components/Gallery.jsx";
import Hero from "./components/Hero.jsx";
import Metrics from "./components/Metrics.jsx";
import Navbar from "./components/Navbar.jsx";
import Shop from "./components/Shop.jsx";
import Story from "./components/Story.jsx";
import LoadingScreen from "./components/LoadingScreen.jsx";
import BackToTop from "./components/BackToTop.jsx";
import Products from "./components/Products.jsx";

function HomePage() {
  useEffect(() => {
    // Scroll animation observer
    const observerOptions = {
      threshold: 0.1,
      rootMargin: "0px 0px -100px 0px",
    };

    const observer = new IntersectionObserver((entries) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting) {
          entry.target.style.opacity = "1";
          entry.target.style.transform = "translateY(0)";
        }
      });
    }, observerOptions);

    // Observe all sections
    const sections = document.querySelectorAll("section");
    sections.forEach((section) => {
      section.style.opacity = "0";
      section.style.transform = "translateY(20px)";
      section.style.transition = "opacity 0.6s ease-out, transform 0.6s ease-out";
      observer.observe(section);
    });

    // Initial hero animation
    const heroSection = document.querySelector(".hero");
    if (heroSection) {
      setTimeout(() => {
        heroSection.style.opacity = "1";
        heroSection.style.transform = "translateY(0)";
      }, 100);
    }

    return () => observer.disconnect();
  }, []);

  return (
    <>
      <Hero />
      <Metrics />
      <Story />
      <Shop />
      <Gallery />
      <CTA />
      <Footer />
    </>
  );
}

export default function App() {
  return (
    <BrowserRouter>
      <div className="app-shell">
        <LoadingScreen />
        <Navbar />
        <Routes>
          <Route path="/" element={<HomePage />} />
          <Route path="/shop" element={<Products />} />
        </Routes>
        <BackToTop />
      </div>
    </BrowserRouter>
  );
}
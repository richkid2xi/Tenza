import { useState } from "react";

const galleryImages = [
  {
    id: 1,
    category: "STREET",
    image: "/images/gallery/street-1.jpg",
  },
  {
    id: 2,
    category: "PARK",
    image: "/images/gallery/park-1.jpg",
  },
  {
    id: 3,
    category: "EVENTS",
    image: "/images/gallery/events-1.jpg",
  },
  {
    id: 4,
    category: "STREET",
    image: "/images/gallery/street-2.jpg",
  },
  {
    id: 5,
    category: "PARK",
    image: "/images/gallery/park-2.jpg",
  },
  {
    id: 6,
    category: "EVENTS",
    image: "/images/gallery/events-2.jpg",
  },
];

const categories = ["ALL", "STREET", "PARK", "EVENTS"];

export default function Gallery() {
  const [activeFilter, setActiveFilter] = useState("ALL");

  const filteredImages = activeFilter === "ALL"
    ? galleryImages
    : galleryImages.filter((img) => img.category === activeFilter);

  return (
    <section className="gallery" id="gallery">
      <div className="gallery-header">
        <span className="gallery-label">PORTFOLIO</span>
        <h2 className="gallery-title">In Action</h2>
        <p className="gallery-desc">Moments captured from streets, parks, and events</p>
      </div>

      <div className="gallery-filters">
        {categories.map((cat) => (
          <button
            key={cat}
            className={`filter-btn ${activeFilter === cat ? "active" : ""}`}
            onClick={() => setActiveFilter(cat)}
          >
            {cat}
          </button>
        ))}
      </div>

      <div className="gallery-grid">
        {filteredImages.map((item, index) => (
          <div 
            key={item.id} 
            className="gallery-item"
            style={{ 
              animationDelay: `${index * 0.08}s`,
              animation: 'scaleIn 0.5s ease-out forwards',
              opacity: 0
            }}
          >
            <img src={item.image} alt={`Gallery ${item.id}`} />
            <div className="gallery-overlay" />
          </div>
        ))}
      </div>
    </section>
  );
}

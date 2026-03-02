const highlights = [
  { icon: "award", label: "Competition Winner" },
  { icon: "boot", label: "Handcrafted Boots" },
  { icon: "coaching", label: "Private Coaching" },
  { icon: "world", label: "Worldwide Events" },
];

function HighlightIcon({ type }) {
  const icons = {
    award: (
      <svg viewBox="0 0 24 24" role="img" focusable="false">
        <path d="M12 3l2.5 7h7l-5.5 4 2 7-6-4.5-6 4.5 2-7-5.5-4h7z" fill="none" stroke="currentColor" strokeWidth="1.5" />
      </svg>
    ),
    boot: (
      <svg viewBox="0 0 24 24" role="img" focusable="false">
        <path d="M7 8c0-1 1-2 2-2h6c1 0 2 1 2 2v2c0 1-.5 2-1 2.5v6c0 1-1 2-2 2h-4c-1 0-2-1-2-2v-6c-.5-.5-1-1.5-1-2.5V8z" fill="none" stroke="currentColor" strokeWidth="1.5" />
        <line x1="9" y1="10" x2="15" y2="10" stroke="currentColor" strokeWidth="1.5" />
      </svg>
    ),
    coaching: (
      <svg viewBox="0 0 24 24" role="img" focusable="false">
        <circle cx="8" cy="6" r="2" fill="currentColor" />
        <circle cx="16" cy="6" r="2" fill="currentColor" />
        <path d="M8 9c-2 0-3 1-3 2v5h10v-5c0-1-1-2-3-2z" fill="none" stroke="currentColor" strokeWidth="1.5" />
        <path d="M16 9c2 0 3 1 3 2v5H12v-5c0-1 1-2 3-2z" fill="none" stroke="currentColor" strokeWidth="1.5" />
      </svg>
    ),
    world: (
      <svg viewBox="0 0 24 24" role="img" focusable="false">
        <circle cx="12" cy="12" r="10" fill="none" stroke="currentColor" strokeWidth="1.5" />
        <path d="M12 2v20M2 12h20M3.5 6h17M3.5 18h17" stroke="currentColor" strokeWidth="1.5" />
      </svg>
    ),
  };

  return icons[type] || null;
}

export default function Story() {
  return (
    <section className="story" id="story">
      <div className="story-container">
        <div className="story-image">
          <img
            src="/images/story/story-hero.jpg"
            alt="Skateboarder in stance"
          />
          <div className="story-badge">15+ YEARS</div>
        </div>

        <div className="story-content">
          <span className="story-label">THE STORY</span>
          <h2 className="story-title">Born to Roll, Built for the Streets</h2>

          <div className="story-text">
            <p>
              What started as a kid lacing up borrowed skates in empty parking lots turned into a 15-year journey across rinks, street jams, competitions, and cities worldwide. Every scratch on the boot tells a story.
            </p>

            <p>
              Today, I channel that experience into two passions: crafting <strong>Tenza premium skating boots</strong> that actually perform on any surface, and coaching the next generation of skaters through <strong>private sessions and events</strong>. No shortcuts. Just real skate culture.
            </p>
          </div>

          <div className="story-highlights">
            {highlights.map((item) => (
              <div key={item.label} className="highlight-item">
                <div className="highlight-icon">
                  <HighlightIcon type={item.icon} />
                </div>
                <span>{item.label}</span>
              </div>
            ))}
          </div>
        </div>
      </div>
    </section>
  );
}

import { useState } from "react";
import BookingModal from "./BookingModal";

export default function CTA() {
  const [isBookingModalOpen, setIsBookingModalOpen] = useState(false);

  return (
    <>
      <section className="cta-section" id="cta">
        <div className="cta-bg" role="presentation" />
        <div className="cta-content">
          <span className="cta-label">LET'S WORK TOGETHER</span>
          <h2 className="cta-title">Ready to Lace Up and Roll?</h2>
          <p className="cta-description">
            Private lessons, event appearances, brand collaborations, or just a session with a pro. Book your spot with Tendle and let's make it happen.
          </p>
          <button
            className="cta-btn"
            type="button"
            onClick={() => setIsBookingModalOpen(true)}
          >
            Book a Session
          </button>
        </div>
      </section>

      <BookingModal
        isOpen={isBookingModalOpen}
        onClose={() => setIsBookingModalOpen(false)}
      />
    </>
  );
}

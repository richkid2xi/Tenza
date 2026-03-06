import { useState, useEffect } from "react";

export default function BookingModal({ isOpen, onClose }) {
  const [currentMonth, setCurrentMonth] = useState(new Date());
  const [selectedDate, setSelectedDate] = useState(null);
  const [selectedTime, setSelectedTime] = useState(null);
  const [showConfirmation, setShowConfirmation] = useState(false);
  
  const [formData, setFormData] = useState({
    fullName: "",
    email: "",
    phone: "",
    sessionType: "Private Coaching",
    notes: "",
  });

  const sessionTypes = [
    "Private Coaching",
    "Group Session",
    "Beginner Workshop",
    "Advanced Training",
    "Kids Class",
  ];

  const timeSlots = [
    "9:00 AM", "10:00 AM", "11:00 AM", "12:00 PM",
    "1:00 PM", "2:00 PM", "3:00 PM", "4:00 PM",
    "5:00 PM", "6:00 PM", "7:00 PM", "8:00 PM",
  ];

  useEffect(() => {
    if (isOpen) {
      document.body.style.overflow = "hidden";
    } else {
      document.body.style.overflow = "unset";
    }
    return () => {
      document.body.style.overflow = "unset";
    };
  }, [isOpen]);

  const getDaysInMonth = (date) => {
    const year = date.getFullYear();
    const month = date.getMonth();
    const firstDay = new Date(year, month, 1);
    const lastDay = new Date(year, month + 1, 0);
    const daysInMonth = lastDay.getDate();
    const startingDayOfWeek = firstDay.getDay();

    const days = [];
    for (let i = 0; i < startingDayOfWeek; i++) {
      days.push(null);
    }
    for (let i = 1; i <= daysInMonth; i++) {
      days.push(new Date(year, month, i));
    }
    return days;
  };

  const isDatePast = (date) => {
    const today = new Date();
    today.setHours(0, 0, 0, 0);
    return date < today;
  };

  const formatDate = (date) => {
    if (!date) return "";
    const options = { weekday: 'short', month: 'short', day: 'numeric' };
    return date.toLocaleDateString('en-US', options);
  };

  const handleDateClick = (date) => {
    if (!isDatePast(date)) {
      setSelectedDate(date);
      setSelectedTime(null);
    }
  };

  const handleTimeClick = (time) => {
    setSelectedTime(time);
  };

  const handleNextMonth = () => {
    setCurrentMonth(new Date(currentMonth.getFullYear(), currentMonth.getMonth() + 1));
  };

  const handlePrevMonth = () => {
    const today = new Date();
    const prevMonth = new Date(currentMonth.getFullYear(), currentMonth.getMonth() - 1);
    if (prevMonth >= new Date(today.getFullYear(), today.getMonth())) {
      setCurrentMonth(prevMonth);
    }
  };

  const handleInputChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: value,
    }));
  };

  const isFormValid = () => {
    return (
      selectedDate &&
      selectedTime &&
      formData.fullName.trim() !== "" &&
      formData.email.trim() !== "" &&
      formData.phone.trim() !== ""
    );
  };

  const getButtonText = () => {
    if (!selectedDate) return "Select a date first";
    if (!selectedTime) return "Select a time";
    if (!isFormValid()) return "Fill in all required fields";
    return "Confirm Booking";
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    if (isFormValid()) {
      setShowConfirmation(true);
      setTimeout(() => {
        setShowConfirmation(false);
        onClose();
        resetForm();
      }, 30000);
    }
  };

  const resetForm = () => {
    setSelectedDate(null);
    setSelectedTime(null);
    setFormData({
      fullName: "",
      email: "",
      phone: "",
      sessionType: "Private Coaching",
      notes: "",
    });
    setCurrentMonth(new Date());
  };

  const handleClose = () => {
    resetForm();
    onClose();
  };

  const closeConfirmation = () => {
    setShowConfirmation(false);
    onClose();
    resetForm();
  };

  if (!isOpen) return null;

  const days = getDaysInMonth(currentMonth);
  const monthYear = currentMonth.toLocaleDateString('en-US', { month: 'long', year: 'numeric' });
  const today = new Date();
  const isPrevMonthDisabled = currentMonth.getMonth() === today.getMonth() && currentMonth.getFullYear() === today.getFullYear();

  return (
    <>
      <div className="booking-modal-overlay" onClick={handleClose}>
        <div className="booking-modal" onClick={(e) => e.stopPropagation()}>
          <button className="booking-modal-close" onClick={handleClose} aria-label="Close">
            ×
          </button>

          <div className="booking-modal-header">
            <div className="booking-icon">
              <svg width="24" height="24" viewBox="0 0 24 24" fill="none">
                <rect x="3" y="6" width="18" height="15" rx="2" stroke="currentColor" strokeWidth="2"/>
                <path d="M3 10H21" stroke="currentColor" strokeWidth="2"/>
                <path d="M8 3V7" stroke="currentColor" strokeWidth="2" strokeLinecap="round"/>
                <path d="M16 3V7" stroke="currentColor" strokeWidth="2" strokeLinecap="round"/>
              </svg>
            </div>
            <div>
              <h2 className="booking-title">Book a Session</h2>
              <p className="booking-subtitle">Pick a date, time & fill your details</p>
            </div>
          </div>

          <div className="booking-modal-content">
            <div className="booking-calendar-section">
              <div className="calendar-header">
                <button 
                  className="calendar-nav" 
                  onClick={handlePrevMonth}
                  disabled={isPrevMonthDisabled}
                  aria-label="Previous month"
                >
                  ‹
                </button>
                <span className="calendar-month">{monthYear}</span>
                <button 
                  className="calendar-nav" 
                  onClick={handleNextMonth}
                  aria-label="Next month"
                >
                  ›
                </button>
              </div>

              <div className="calendar-grid">
                <div className="calendar-weekdays">
                  {['S', 'M', 'T', 'W', 'T', 'F', 'S'].map((day, idx) => (
                    <div key={idx} className="calendar-weekday">{day}</div>
                  ))}
                </div>
                <div className="calendar-days">
                  {days.map((day, idx) => (
                    <button
                      key={idx}
                      className={`calendar-day ${!day ? 'empty' : ''} ${
                        day && isDatePast(day) ? 'unavailable' : ''
                      } ${
                        day && selectedDate && day.toDateString() === selectedDate.toDateString() ? 'selected' : ''
                      } ${
                        day && day.toDateString() === new Date().toDateString() ? 'today' : ''
                      }`}
                      onClick={() => day && handleDateClick(day)}
                      disabled={!day || isDatePast(day)}
                    >
                      {day ? day.getDate() : ''}
                    </button>
                  ))}
                </div>
              </div>

              <div className="calendar-legend">
                <div className="legend-item">
                  <span className="legend-color selected-color"></span>
                  <span>Selected</span>
                </div>
                <div className="legend-item">
                  <span className="legend-color today-color"></span>
                  <span>Today</span>
                </div>
                <div className="legend-item">
                  <span className="legend-color unavailable-color"></span>
                  <span>Unavailable</span>
                </div>
              </div>

              {selectedDate && (
                <div className="time-slots-section">
                  <h3 className="time-slots-title">Select Time</h3>
                  <div className="time-slots-grid">
                    {timeSlots.map((time) => (
                      <button
                        key={time}
                        className={`time-slot ${selectedTime === time ? 'selected' : ''}`}
                        onClick={() => handleTimeClick(time)}
                      >
                        {time}
                      </button>
                    ))}
                  </div>
                </div>
              )}
            </div>

            <div className="booking-form-section">
              <form onSubmit={handleSubmit}>
                <div className="form-group">
                  <label htmlFor="fullName">
                    Full Name <span className="required">*</span>
                  </label>
                  <input
                    type="text"
                    id="fullName"
                    name="fullName"
                    value={formData.fullName}
                    onChange={handleInputChange}
                    placeholder="Your full name"
                    required
                  />
                </div>

                <div className="form-group">
                  <label htmlFor="email">
                    Email <span className="required">*</span>
                  </label>
                  <input
                    type="email"
                    id="email"
                    name="email"
                    value={formData.email}
                    onChange={handleInputChange}
                    placeholder="your@email.com"
                    required
                  />
                </div>

                <div className="form-group">
                  <label htmlFor="phone">
                    Phone <span className="required">*</span>
                  </label>
                  <input
                    type="tel"
                    id="phone"
                    name="phone"
                    value={formData.phone}
                    onChange={handleInputChange}
                    placeholder="+1 (555) 000-0000"
                    required
                  />
                </div>

                <div className="form-group">
                  <label htmlFor="sessionType">
                    Session Type <span className="required">*</span>
                  </label>
                  <select
                    id="sessionType"
                    name="sessionType"
                    value={formData.sessionType}
                    onChange={handleInputChange}
                    required
                  >
                    {sessionTypes.map((type) => (
                      <option key={type} value={type}>
                        {type}
                      </option>
                    ))}
                  </select>
                </div>

                <div className="form-group">
                  <label htmlFor="notes">Notes</label>
                  <textarea
                    id="notes"
                    name="notes"
                    value={formData.notes}
                    onChange={handleInputChange}
                    placeholder="Any goals or experience to share..."
                    rows="4"
                    maxLength="500"
                  />
                  <div className="character-count">{formData.notes.length}/500</div>
                </div>

                <button
                  type="submit"
                  className="booking-submit-btn"
                  disabled={!isFormValid()}
                >
                  {getButtonText()}
                </button>
              </form>
            </div>
          </div>
        </div>
      </div>

      {showConfirmation && (
        <div className="confirmation-modal-overlay">
          <div className="confirmation-modal">
            <button 
              className="confirmation-close" 
              onClick={closeConfirmation}
              aria-label="Close"
            >
              ×
            </button>
            <div className="confirmation-icon">
              <svg width="48" height="48" viewBox="0 0 24 24" fill="none">
                <circle cx="12" cy="12" r="10" stroke="#36e7ff" strokeWidth="2"/>
                <path d="M8 12L11 15L16 9" stroke="#36e7ff" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
              </svg>
            </div>
            <h3 className="confirmation-title">Booking Confirmed!</h3>
            <p className="confirmation-message">
              Your session has been booked for {selectedDate && formatDate(selectedDate)} at {selectedTime}.
              <br />
              Check your email for confirmation details.
            </p>
          </div>
        </div>
      )}
    </>
  );
}

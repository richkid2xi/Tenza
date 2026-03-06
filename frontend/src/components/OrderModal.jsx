import { useEffect, useMemo, useState } from "react";
import { createPortal } from "react-dom";

export default function OrderModal({
  isOpen,
  onClose,
  product,
  quantity = 1,
  actionType = "purchase",
  selectedColor,
}) {
  const [showConfirmation, setShowConfirmation] = useState(false);
  const [formData, setFormData] = useState({
    fullName: "",
    email: "",
    phone: "",
    streetAddress: "",
    city: "",
    state: "",
    zipCode: "",
    notes: "",
  });

  const totalPrice = useMemo(() => {
    if (!product) return 0;
    return product.price * quantity;
  }, [product, quantity]);

  useEffect(() => {
    if (isOpen) {
      document.body.style.overflow = "hidden";
    }

    return () => {
      document.body.style.overflow = "unset";
    };
  }, [isOpen]);

  const resetState = () => {
    setShowConfirmation(false);
    setFormData({
      fullName: "",
      email: "",
      phone: "",
      streetAddress: "",
      city: "",
      state: "",
      zipCode: "",
      notes: "",
    });
  };

  const handleClose = () => {
    resetState();
    onClose();
  };

  const handleInputChange = (event) => {
    const { name, value } = event.target;
    setFormData((prev) => ({
      ...prev,
      [name]: value,
    }));
  };

  const isFormValid = () => {
    return (
      formData.fullName.trim() !== "" &&
      formData.email.trim() !== "" &&
      formData.phone.trim() !== "" &&
      formData.streetAddress.trim() !== "" &&
      formData.city.trim() !== "" &&
      formData.state.trim() !== "" &&
      formData.zipCode.trim() !== ""
    );
  };

  const handleSubmit = (event) => {
    event.preventDefault();
    if (!isFormValid()) return;
    setShowConfirmation(true);
  };

  if (!isOpen || !product) return null;

  const actionButtonText =
    actionType === "reserve"
      ? `RESERVE NOW — ₵${totalPrice}`
      : `PLACE ORDER — ₵${totalPrice}`;

  const modalMarkup = (
    <>
      <div className="order-modal-overlay" onClick={handleClose}>
        <div className="order-modal" onClick={(event) => event.stopPropagation()}>
          <button className="order-modal-close" onClick={handleClose} aria-label="Close">
            ×
          </button>

          <div className="order-modal-header">
            <h3 className="order-modal-title">Purchase Order</h3>
            <p className="order-modal-subtitle">Payment on delivery</p>
          </div>

          <div className="order-product-summary">
            <img src={product.image} alt={product.name} className="order-product-image" />
            <div className="order-product-info">
              <h4>{product.name}</h4>
              <div className="order-product-meta">
                <span className="order-color-dot" style={{ backgroundColor: selectedColor || "#b08968" }} />
                <span>{selectedColor ? "Selected" : "Default"}</span>
                <span>Qty: {quantity}</span>
              </div>
            </div>
            <p className="order-product-price">₵{totalPrice}</p>
          </div>

          <form className="order-form" onSubmit={handleSubmit}>
            <p className="order-form-heading">DELIVERY INFORMATION</p>

            <div className="order-field-group order-field-full">
              <label htmlFor="fullName">Full Name <span>*</span></label>
              <input
                id="fullName"
                name="fullName"
                type="text"
                value={formData.fullName}
                onChange={handleInputChange}
                placeholder="Your full name"
                required
              />
            </div>

            <div className="order-field-row order-field-two">
              <div className="order-field-group">
                <label htmlFor="email">Email <span>*</span></label>
                <input
                  id="email"
                  name="email"
                  type="email"
                  value={formData.email}
                  onChange={handleInputChange}
                  placeholder="your@email.com"
                  required
                />
              </div>

              <div className="order-field-group">
                <label htmlFor="phone">Phone <span>*</span></label>
                <input
                  id="phone"
                  name="phone"
                  type="tel"
                  value={formData.phone}
                  onChange={handleInputChange}
                  placeholder="+1 (555) 000-0000"
                  required
                />
              </div>
            </div>

            <div className="order-field-group order-field-full">
              <label htmlFor="streetAddress">Street Address <span>*</span></label>
              <input
                id="streetAddress"
                name="streetAddress"
                type="text"
                value={formData.streetAddress}
                onChange={handleInputChange}
                placeholder="123 Main Street, Apt 4B"
                required
              />
            </div>

            <div className="order-field-row order-field-three">
              <div className="order-field-group">
                <label htmlFor="city">City <span>*</span></label>
                <input
                  id="city"
                  name="city"
                  type="text"
                  value={formData.city}
                  onChange={handleInputChange}
                  placeholder="City"
                  required
                />
              </div>

              <div className="order-field-group">
                <label htmlFor="state">State <span>*</span></label>
                <input
                  id="state"
                  name="state"
                  type="text"
                  value={formData.state}
                  onChange={handleInputChange}
                  placeholder="State"
                  required
                />
              </div>

              <div className="order-field-group">
                <label htmlFor="zipCode">Zip Code <span>*</span></label>
                <input
                  id="zipCode"
                  name="zipCode"
                  type="text"
                  value={formData.zipCode}
                  onChange={handleInputChange}
                  placeholder="10001"
                  required
                />
              </div>
            </div>

            <div className="order-field-group order-field-full">
              <label htmlFor="notes">Notes <small>(optional)</small></label>
              <textarea
                id="notes"
                name="notes"
                value={formData.notes}
                onChange={handleInputChange}
                placeholder="Size preference, special instructions..."
                maxLength="500"
                rows="3"
              />
              <div className="order-character-count">{formData.notes.length}/500</div>
            </div>

            <button className="order-submit-btn" type="submit" disabled={!isFormValid()}>
              {actionButtonText}
            </button>

            <p className="order-footer-note">
              Pay on delivery. We'll confirm your order via email and phone before delivery.
            </p>
          </form>
        </div>
      </div>

      {showConfirmation && (
        <div className="order-confirmation-overlay" onClick={handleClose}>
          <div className="order-confirmation-modal" onClick={(event) => event.stopPropagation()}>
            <button className="order-confirmation-close" onClick={handleClose} aria-label="Close confirmation">
              ×
            </button>
            <h4>Success</h4>
            <p>
              {actionType === "reserve"
                ? `Your reservation for ${product.name} has been recorded.`
                : `Your purchase request for ${product.name} has been received.`}
            </p>
          </div>
        </div>
      )}
    </>
  );

  return createPortal(modalMarkup, document.body);
}

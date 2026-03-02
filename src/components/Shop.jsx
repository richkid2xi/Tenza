import { useState } from "react";
import { useNavigate } from "react-router-dom";
import OrderModal from "./OrderModal";

const products = [
  {
    id: 1,
    name: "Tenza Urban Glide",
    price: 189,
    image: "/images/products/urban-glide.jpg",
    badge: "BEST SELLER",
    badgeColor: "cyan",
    stock: "IN STOCK",
    stockLeft: null,
    colors: ["#000000", "#00d4ff"],
  },
  {
    id: 2,
    name: "Tenza Street Master",
    price: 219,
    image: "/images/products/street-master.jpg",
    badge: "NEW",
    badgeColor: "green",
    stock: "IN STOCK",
    stockLeft: null,
    colors: ["#ffffff", "#000000"],
  },
  {
    id: 3,
    name: "Tenza Park Rider",
    price: 199,
    image: "/images/products/park-rider.jpg",
    badge: null,
    badgeColor: null,
    stock: "OUT OF STOCK",
    stockLeft: null,
    colors: ["#001a4d", "#9d8a8a"],
  },
  {
    id: 4,
    name: "Tenza Freestyle Pro",
    price: 249,
    image: "/images/products/freestyle-pro.jpg",
    badge: "LIMITED",
    badgeColor: "purple",
    stock: "IN STOCK",
    stockLeft: 3,
    colors: ["#1a3a52", "#00bfff"],
  },
  {
    id: 5,
    name: "Tenza Classic Roll",
    price: 169,
    image: "/images/products/classic-roll.jpg",
    badge: null,
    badgeColor: null,
    stock: "IN STOCK",
    stockLeft: null,
    colors: ["#8b6434", "#000000"],
  },
  {
    id: 6,
    name: "Tenza Velocity X",
    price: 279,
    image: "/images/products/velocity-x.jpg",
    badge: "PRO SERIES",
    badgeColor: "orange",
    stock: "IN STOCK",
    stockLeft: 5,
    colors: ["#000000", "#808080"],
  },
];

function ProductCard({ product }) {
  const [quantity, setQuantity] = useState(1);
  const [selectedColor, setSelectedColor] = useState(0);
  const [isOrderModalOpen, setIsOrderModalOpen] = useState(false);
  const [orderActionType, setOrderActionType] = useState("purchase");
  const isOutOfStock = product.stock === "OUT OF STOCK";

  const openOrderModal = (actionType) => {
    setOrderActionType(actionType);
    setIsOrderModalOpen(true);
  };

  return (
    <div className="product-card">
      <div className="product-image-wrap">
        {product.badge && (
          <span className={`product-badge badge-${product.badgeColor}`}>
            {product.badge}
          </span>
        )}
        <span className={`product-status status-${product.stock.toLowerCase().replace(/\s+/g, "-")}`}>
          {product.stock}
        </span>
        <img src={product.image} alt={product.name} />
      </div>

      <div className="product-body">
        <h3 className="product-name">{product.name}</h3>

        <div className="product-colors">
          {product.colors.map((color, idx) => (
            <button
              key={idx}
              className={`color-swatch ${selectedColor === idx ? "active" : ""}`}
              style={{ backgroundColor: color }}
              onClick={() => setSelectedColor(idx)}
              title={`Color ${idx + 1}`}
            />
          ))}
        </div>

        <div className="product-footer">
          <span className="product-price">₵{product.price * quantity}</span>
          <div className="product-qty">
            <span>QTY</span>
            <div className="qty-control">
              <button onClick={() => setQuantity(Math.max(1, quantity - 1))}>−</button>
              <span>{quantity}</span>
              <button onClick={() => setQuantity(quantity + 1)}>+</button>
            </div>
          </div>
        </div>

        {product.stockLeft && (
          <div className="stock-left">Only {product.stockLeft} left</div>
        )}

        <div className="product-actions">
          {isOutOfStock ? (
            <button className="btn-reserve" onClick={() => openOrderModal("reserve")}>
              Reserve When Available
            </button>
          ) : (
            <>
              <button className="btn-purchase" onClick={() => openOrderModal("purchase")}>Purchase</button>
              <button className="btn-reserve" onClick={() => openOrderModal("reserve")}>Reserve</button>
            </>
          )}
        </div>
      </div>

      <OrderModal
        isOpen={isOrderModalOpen}
        onClose={() => setIsOrderModalOpen(false)}
        product={product}
        quantity={quantity}
        actionType={orderActionType}
        selectedColor={product.colors[selectedColor]}
      />
    </div>
  );
}

export default function Shop() {
  const navigate = useNavigate();
  const featuredProducts = products.slice(0, 3);

  const handleViewAllBoots = () => {
    navigate('/shop');
  };

  return (
    <section className="shop" id="shop">
      <div className="shop-header">
        <span className="shop-label">FEATURED BOOTS</span>
        <h2 className="shop-title">Skate Boots Built to Roll</h2>
        <p className="shop-desc">
          Handcrafted skating boots for every style. Pick your color, choose your quantity, and we deliver to your door — pay on delivery.
        </p>
      </div>

      <div className="shop-grid">
        {featuredProducts.map((product, index) => (
          <div 
            key={product.id}
            style={{ 
              animationDelay: `${index * 0.1}s`,
              animation: 'fadeInUp 0.6s ease-out forwards',
              opacity: 0
            }}
          >
            <ProductCard product={product} />
          </div>
        ))}
      </div>

      <div className="shop-cta-wrapper">
        <button className="shop-cta-button" type="button" onClick={handleViewAllBoots}>
          View All Boots
        </button>
      </div>
    </section>
  );
}

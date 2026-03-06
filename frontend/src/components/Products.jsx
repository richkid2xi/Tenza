import { useState, useMemo } from "react";
import OrderModal from "./OrderModal";

const boots = [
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
    type: "Street",
    sizes: [5, 6, 7, 8, 9, 10, 11, 12],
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
    type: "Street",
    sizes: [5, 6, 7, 8, 9, 10, 11, 12, 13],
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
    type: "Park",
    sizes: [6, 7, 8, 9, 10, 11, 12],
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
    type: "Freestyle",
    sizes: [5, 6, 7, 8, 9, 10, 11, 12, 13],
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
    type: "Classic",
    sizes: [5, 6, 7, 8, 9, 10, 11, 12],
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
    type: "Pro Series",
    sizes: [6, 7, 8, 9, 10, 11, 12, 13],
  },
];

const allTypes = ["All", "Street", "Park", "Freestyle", "Classic", "Pro Series"];
const allSizes = [5, 6, 7, 8, 9, 10, 11, 12, 13];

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

export default function Products() {
  const [selectedCategory, setSelectedCategory] = useState("All");
  const [priceRange, setPriceRange] = useState([0, 350]);
  const [selectedTypes, setSelectedTypes] = useState([]);
  const [selectedSizes, setSelectedSizes] = useState([]);
  const [customSize, setCustomSize] = useState("");
  const [showCustomSizeInput, setShowCustomSizeInput] = useState(false);
  const [currentPage, setCurrentPage] = useState(1);
  const productsPerPage = 10;

  const handleTypeChange = (type) => {
    setSelectedTypes((prev) =>
      prev.includes(type) ? prev.filter((t) => t !== type) : [...prev, type]
    );
    setCurrentPage(1);
  };

  const handleSizeChange = (size) => {
    setSelectedSizes((prev) =>
      prev.includes(size) ? prev.filter((s) => s !== size) : [...prev, size]
    );
    setCurrentPage(1);
  };

  const handleCustomSizeChange = (e) => {
    setCustomSize(e.target.value);
  };

  const handleAddCustomSize = () => {
    const size = parseInt(customSize);
    if (!isNaN(size) && size > 0 && !selectedSizes.includes(size)) {
      setSelectedSizes((prev) => [...prev, size].sort((a, b) => a - b));
      setCustomSize("");
      setShowCustomSizeInput(false);
    }
  };

  const clearFilters = () => {
    setPriceRange([0, 350]);
    setSelectedTypes([]);
    setSelectedSizes([]);
    setCustomSize("");
    setShowCustomSizeInput(false);
    setCurrentPage(1);
  };

  const filteredProducts = useMemo(() => {
    return boots.filter((product) => {
      const categoryMatch =
        selectedCategory === "All" || product.type === selectedCategory;

      const priceMatch = product.price >= priceRange[0] && product.price <= priceRange[1];

      const typeMatch =
        selectedTypes.length === 0 || selectedTypes.includes(product.type);

      const sizeMatch =
        selectedSizes.length === 0 ||
        selectedSizes.some((size) => product.sizes.includes(size));

      return categoryMatch && priceMatch && typeMatch && sizeMatch;
    });
  }, [selectedCategory, priceRange, selectedTypes, selectedSizes]);

  const totalPages = Math.ceil(filteredProducts.length / productsPerPage);
  const startIndex = (currentPage - 1) * productsPerPage;
  const paginatedProducts = filteredProducts.slice(startIndex, startIndex + productsPerPage);

  return (
    <div className="products-page">
      <div className="products-header">
        <div className="products-header-content">
          <h1 className="products-title">Shop</h1>
          <p className="products-subtitle">Explore our complete range of premium skating boots</p>
        </div>

        <div className="category-filters">
          {allTypes.map((type) => (
            <button
              key={type}
              className={`category-btn ${selectedCategory === type ? "active" : ""}`}
              onClick={() => {
                setSelectedCategory(type);
                setCurrentPage(1);
              }}
            >
              {type}
            </button>
          ))}
        </div>
      </div>

      <div className="products-container">
        <aside className="products-sidebar">
          <div className="filter-header">
            <h3 className="filter-title">Filters</h3>
            <button className="filter-clear" onClick={clearFilters}>
              Clear All
            </button>
          </div>

          {/* Price Range Filter */}
          <div className="filter-group">
            <h4 className="filter-group-title">Price Range</h4>
            <input
              type="range"
              min="0"
              max="350"
              value={priceRange[1]}
              onChange={(e) => {
                setPriceRange([priceRange[0], parseInt(e.target.value)]);
                setCurrentPage(1);
              }}
              className="price-slider"
            />
            <div className="price-display">
              <span>₵{priceRange[0]}</span>
              <span>₵{priceRange[1]}</span>
            </div>
          </div>

          {/* Type Filter */}
          <div className="filter-group">
            <h4 className="filter-group-title">Type</h4>
            <div className="filter-options">
              {["Street", "Park", "Pro Series", "Classic", "Freestyle"].map((type) => (
                <label key={type} className="filter-checkbox">
                  <input
                    type="checkbox"
                    checked={selectedTypes.includes(type)}
                    onChange={() => handleTypeChange(type)}
                  />
                  <span>{type}</span>
                </label>
              ))}
            </div>
          </div>

          {/* Size Filter */}
          <div className="filter-group">
            <h4 className="filter-group-title">Size (US)</h4>
            <div className="size-buttons">
              {allSizes.map((size) => (
                <button
                  key={size}
                  className={`size-btn ${selectedSizes.includes(size) ? "active" : ""}`}
                  onClick={() => handleSizeChange(size)}
                >
                  {size}
                </button>
              ))}
            </div>

            {/* Custom Size Option */}
            <div className="custom-size-section">
              {!showCustomSizeInput ? (
                <button
                  className="custom-size-btn"
                  onClick={() => setShowCustomSizeInput(true)}
                >
                  Other
                </button>
              ) : (
                <div className="custom-size-input-group">
                  <input
                    type="number"
                    placeholder="Size"
                    value={customSize}
                    onChange={handleCustomSizeChange}
                    className="custom-size-input"
                  />
                  <button
                    className="custom-size-add-btn"
                    onClick={handleAddCustomSize}
                  >
                    Add
                  </button>
                </div>
              )}
              {selectedSizes.some((s) => !allSizes.includes(s)) && (
                <div className="custom-sizes-display">
                  {selectedSizes
                    .filter((s) => !allSizes.includes(s))
                    .map((size) => (
                      <span key={size} className="custom-size-tag">
                        {size}
                        <button onClick={() => handleSizeChange(size)}>×</button>
                      </span>
                    ))}
                </div>
              )}
            </div>
          </div>
        </aside>

        <main className="products-grid-section">
          <div className="products-results">
            <p className="results-count">
              Showing {paginatedProducts.length} of {filteredProducts.length} boots
            </p>
          </div>
          <div className="products-grid">
            {paginatedProducts.length > 0 ? (
              paginatedProducts.map((product) => (
                <ProductCard key={product.id} product={product} />
              ))
            ) : (
              <div className="no-results">
                <p>No boots found matching your filters. Try adjusting your search.</p>
              </div>
            )}
          </div>
          
          <div className="pagination">
            <button
              className="pagination-btn"
              onClick={() => setCurrentPage(Math.max(1, currentPage - 1))}
              disabled={currentPage === 1}
            >
              Previous
            </button>
            
            <div className="pagination-numbers">
              {Array.from({ length: totalPages }, (_, i) => i + 1).map((page) => (
                <button
                  key={page}
                  className={`pagination-number ${currentPage === page ? "active" : ""}`}
                  onClick={() => setCurrentPage(page)}
                >
                  {page}
                </button>
              ))}
            </div>
            
            <button
              className="pagination-btn"
              onClick={() => setCurrentPage(Math.min(totalPages, currentPage + 1))}
              disabled={currentPage === totalPages}
            >
              Next
            </button>
          </div>
        </main>
      </div>
    </div>
  );
}

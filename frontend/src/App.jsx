import { BrowserRouter, Routes, Route } from "react-router-dom";
import Navbar from "./components/Navbar.jsx";
import LoadingScreen from "./components/LoadingScreen.jsx";
import BackToTop from "./components/BackToTop.jsx";
import Products from "./components/Products.jsx";
import HomePage from "./pages/HomePage.jsx";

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
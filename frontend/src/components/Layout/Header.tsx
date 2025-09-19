import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { 
  ShoppingCartIcon, 
  HeartIcon, 
  UserIcon, 
  MagnifyingGlassIcon,
  Bars3Icon,
  XMarkIcon
} from '@heroicons/react/24/outline';
import { useAuth } from '../../contexts/AuthContext';
import { useCart } from '../../contexts/CartContext';
import { useWishlist } from '../../contexts/WishlistContext';
import SearchBar from '../Search/SearchBar';
import UserMenu from '../User/UserMenu';

const Header: React.FC = () => {
  const [isMobileMenuOpen, setIsMobileMenuOpen] = useState(false);
  const [isSearchOpen, setIsSearchOpen] = useState(false);
  const { isAuthenticated, user } = useAuth();
  const { totalItems: cartItems } = useCart();
  const { totalItems: wishlistItems } = useWishlist();
  const navigate = useNavigate();

  const toggleMobileMenu = () => {
    setIsMobileMenuOpen(!isMobileMenuOpen);
  };

  const toggleSearch = () => {
    setIsSearchOpen(!isSearchOpen);
  };

  const handleLogoClick = () => {
    navigate('/');
  };

  return (
    <header className="bg-white shadow-sm border-b border-gray-200 sticky top-0 z-40">
      {/* Top Bar */}
      <div className="bg-primary-600 text-white py-2">
        <div className="container-custom">
          <div className="flex items-center justify-between text-sm">
            <div className="flex items-center space-x-4">
              <span>📞 +1 (555) 123-4567</span>
              <span>✉️ support@gabomazone.com</span>
            </div>
            <div className="hidden md:flex items-center space-x-4">
              <span>Livraison gratuite dès 50€</span>
              <span>•</span>
              <span>Retours gratuits</span>
            </div>
          </div>
        </div>
      </div>

      {/* Main Header */}
      <div className="container-custom py-4">
        <div className="flex items-center justify-between">
          {/* Logo */}
          <div 
            className="flex items-center cursor-pointer"
            onClick={handleLogoClick}
          >
            <div className="text-2xl font-bold text-gradient">
              Gabomazone
            </div>
          </div>

          {/* Search Bar - Desktop */}
          <div className="hidden lg:flex flex-1 max-w-2xl mx-8">
            <SearchBar />
          </div>

          {/* Right Side Actions */}
          <div className="flex items-center space-x-4">
            {/* Search Button - Mobile */}
            <button
              onClick={toggleSearch}
              className="lg:hidden p-2 text-gray-600 hover:text-primary-600 transition-colors"
            >
              <MagnifyingGlassIcon className="h-6 w-6" />
            </button>

            {/* Wishlist */}
            <Link
              to="/wishlist"
              className="relative p-2 text-gray-600 hover:text-primary-600 transition-colors"
            >
              <HeartIcon className="h-6 w-6" />
              {wishlistItems > 0 && (
                <span className="absolute -top-1 -right-1 bg-red-500 text-white text-xs rounded-full h-5 w-5 flex items-center justify-center">
                  {wishlistItems}
                </span>
              )}
            </Link>

            {/* Cart */}
            <Link
              to="/cart"
              className="relative p-2 text-gray-600 hover:text-primary-600 transition-colors"
            >
              <ShoppingCartIcon className="h-6 w-6" />
              {cartItems > 0 && (
                <span className="absolute -top-1 -right-1 bg-primary-600 text-white text-xs rounded-full h-5 w-5 flex items-center justify-center">
                  {cartItems}
                </span>
              )}
            </Link>

            {/* User Menu */}
            {isAuthenticated ? (
              <UserMenu user={user!} />
            ) : (
              <div className="flex items-center space-x-2">
                <Link
                  to="/login"
                  className="btn btn-outline btn-sm"
                >
                  Connexion
                </Link>
                <Link
                  to="/register"
                  className="btn btn-primary btn-sm"
                >
                  Inscription
                </Link>
              </div>
            )}

            {/* Mobile Menu Button */}
            <button
              onClick={toggleMobileMenu}
              className="lg:hidden p-2 text-gray-600 hover:text-primary-600 transition-colors"
            >
              {isMobileMenuOpen ? (
                <XMarkIcon className="h-6 w-6" />
              ) : (
                <Bars3Icon className="h-6 w-6" />
              )}
            </button>
          </div>
        </div>

        {/* Search Bar - Mobile */}
        {isSearchOpen && (
          <div className="lg:hidden mt-4">
            <SearchBar onClose={() => setIsSearchOpen(false)} />
          </div>
        )}
      </div>

      {/* Navigation */}
      <nav className="bg-gray-50 border-t border-gray-200">
        <div className="container-custom">
          <div className="flex items-center space-x-8 py-3">
            <Link
              to="/products"
              className="text-gray-700 hover:text-primary-600 font-medium transition-colors"
            >
              Tous les produits
            </Link>
            <Link
              to="/products?category=electronics"
              className="text-gray-700 hover:text-primary-600 font-medium transition-colors"
            >
              Électronique
            </Link>
            <Link
              to="/products?category=fashion"
              className="text-gray-700 hover:text-primary-600 font-medium transition-colors"
            >
              Mode
            </Link>
            <Link
              to="/products?category=home"
              className="text-gray-700 hover:text-primary-600 font-medium transition-colors"
            >
              Maison
            </Link>
            <Link
              to="/products?category=sports"
              className="text-gray-700 hover:text-primary-600 font-medium transition-colors"
            >
              Sport
            </Link>
            <Link
              to="/products?featured=true"
              className="text-gray-700 hover:text-primary-600 font-medium transition-colors"
            >
              Produits vedettes
            </Link>
          </div>
        </div>
      </nav>

      {/* Mobile Menu Overlay */}
      {isMobileMenuOpen && (
        <div className="lg:hidden fixed inset-0 z-50 bg-black bg-opacity-50">
          <div className="bg-white h-full w-80 transform transition-transform">
            <div className="p-4 border-b border-gray-200">
              <div className="flex items-center justify-between">
                <div className="text-xl font-bold text-gradient">Menu</div>
                <button
                  onClick={toggleMobileMenu}
                  className="p-2 text-gray-600 hover:text-primary-600"
                >
                  <XMarkIcon className="h-6 w-6" />
                </button>
              </div>
            </div>
            <div className="p-4 space-y-4">
              <Link
                to="/products"
                className="block text-gray-700 hover:text-primary-600 font-medium"
                onClick={toggleMobileMenu}
              >
                Tous les produits
              </Link>
              <Link
                to="/products?category=electronics"
                className="block text-gray-700 hover:text-primary-600 font-medium"
                onClick={toggleMobileMenu}
              >
                Électronique
              </Link>
              <Link
                to="/products?category=fashion"
                className="block text-gray-700 hover:text-primary-600 font-medium"
                onClick={toggleMobileMenu}
              >
                Mode
              </Link>
              <Link
                to="/products?category=home"
                className="block text-gray-700 hover:text-primary-600 font-medium"
                onClick={toggleMobileMenu}
              >
                Maison
              </Link>
              <Link
                to="/products?category=sports"
                className="block text-gray-700 hover:text-primary-600 font-medium"
                onClick={toggleMobileMenu}
              >
                Sport
              </Link>
              <Link
                to="/products?featured=true"
                className="block text-gray-700 hover:text-primary-600 font-medium"
                onClick={toggleMobileMenu}
              >
                Produits vedettes
              </Link>
            </div>
          </div>
        </div>
      )}
    </header>
  );
};

export default Header;


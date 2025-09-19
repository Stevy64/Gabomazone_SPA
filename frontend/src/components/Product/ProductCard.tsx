import React from 'react';
import { Link } from 'react-router-dom';
import { HeartIcon, ShoppingCartIcon, StarIcon } from '@heroicons/react/24/outline';
import { HeartIcon as HeartSolidIcon } from '@heroicons/react/24/solid';
import { Product, ProductSummary } from '../../types';
import { useCart } from '../../contexts/CartContext';
import { useWishlist } from '../../contexts/WishlistContext';
import { clsx } from 'clsx';

interface ProductCardProps {
  product: Product | ProductSummary;
  className?: string;
  showQuickActions?: boolean;
}

const ProductCard: React.FC<ProductCardProps> = ({
  product,
  className,
  showQuickActions = true,
}) => {
  const { addToCart } = useCart();
  const { addToWishlist, removeFromWishlist, isInWishlist } = useWishlist();
  
  const isInWishlistProduct = isInWishlist(product.id);

  const handleAddToCart = async (e: React.MouseEvent) => {
    e.preventDefault();
    e.stopPropagation();
    try {
      await addToCart(product.id, undefined, 1);
    } catch (error) {
      console.error('Erreur lors de l\'ajout au panier:', error);
    }
  };

  const handleWishlistToggle = async (e: React.MouseEvent) => {
    e.preventDefault();
    e.stopPropagation();
    try {
      if (isInWishlistProduct) {
        await removeFromWishlist(product.id);
      } else {
        await addToWishlist(product.id);
      }
    } catch (error) {
      console.error('Erreur lors de la gestion de la liste de souhaits:', error);
    }
  };

  const renderStars = (rating: number) => {
    return Array.from({ length: 5 }, (_, index) => (
      <StarIcon
        key={index}
        className={clsx(
          'h-4 w-4',
          index < Math.floor(rating)
            ? 'text-yellow-400 fill-current'
            : 'text-gray-300'
        )}
      />
    ));
  };

  return (
    <div className={clsx('group relative', className)}>
      <Link to={`/products/${product.slug}`} className="block">
        <div className="card-hover overflow-hidden">
          {/* Image Container */}
          <div className="relative aspect-square bg-gray-100 overflow-hidden">
            {product.primary_image ? (
              <img
                src={product.primary_image}
                alt={product.name}
                className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-300"
              />
            ) : (
              <div className="w-full h-full flex items-center justify-center bg-gray-200">
                <span className="text-gray-400 text-sm">Pas d'image</span>
              </div>
            )}
            
            {/* Discount Badge */}
            {product.discount_percentage > 0 && (
              <div className="absolute top-2 left-2 bg-red-500 text-white text-xs font-bold px-2 py-1 rounded">
                -{product.discount_percentage}%
              </div>
            )}
            
            {/* Stock Status */}
            {!product.is_in_stock && (
              <div className="absolute inset-0 bg-black bg-opacity-50 flex items-center justify-center">
                <span className="text-white font-semibold">Rupture de stock</span>
              </div>
            )}
            
            {/* Quick Actions */}
            {showQuickActions && (
              <div className="absolute top-2 right-2 opacity-0 group-hover:opacity-100 transition-opacity duration-200">
                <button
                  onClick={handleWishlistToggle}
                  className="p-2 bg-white rounded-full shadow-md hover:bg-gray-50 transition-colors"
                  title={isInWishlistProduct ? 'Retirer de la liste de souhaits' : 'Ajouter à la liste de souhaits'}
                >
                  {isInWishlistProduct ? (
                    <HeartSolidIcon className="h-5 w-5 text-red-500" />
                  ) : (
                    <HeartIcon className="h-5 w-5 text-gray-600" />
                  )}
                </button>
              </div>
            )}
          </div>
          
          {/* Product Info */}
          <div className="p-4">
            {/* Seller */}
            <p className="text-xs text-gray-500 mb-1">{product.seller_name}</p>
            
            {/* Product Name */}
            <h3 className="font-semibold text-gray-900 mb-2 line-clamp-2 group-hover:text-primary-600 transition-colors">
              {product.name}
            </h3>
            
            {/* Rating */}
            <div className="flex items-center mb-2">
              <div className="flex items-center">
                {renderStars(product.average_rating)}
              </div>
              <span className="text-xs text-gray-500 ml-1">
                ({product.reviews_count})
              </span>
            </div>
            
            {/* Price */}
            <div className="flex items-center justify-between mb-3">
              <div className="flex items-center space-x-2">
                <span className="text-lg font-bold text-gray-900">
                  {product.price.toFixed(2)} €
                </span>
                {product.compare_price && product.compare_price > product.price && (
                  <span className="text-sm text-gray-500 line-through">
                    {product.compare_price.toFixed(2)} €
                  </span>
                )}
              </div>
            </div>
            
            {/* Add to Cart Button */}
            {product.is_in_stock && (
              <button
                onClick={handleAddToCart}
                className="w-full btn btn-primary btn-sm flex items-center justify-center"
              >
                <ShoppingCartIcon className="h-4 w-4 mr-2" />
                Ajouter au panier
              </button>
            )}
            
            {!product.is_in_stock && (
              <div className="w-full btn btn-outline btn-sm cursor-not-allowed opacity-50">
                Indisponible
              </div>
            )}
          </div>
        </div>
      </Link>
    </div>
  );
};

export default ProductCard;


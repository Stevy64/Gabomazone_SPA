import React from 'react';
import { Link } from 'react-router-dom';
import { ArrowRightIcon } from '@heroicons/react/24/outline';
import ProductCard from '../Product/ProductCard';
import LoadingSpinner from '../UI/LoadingSpinner';
import { ProductSummary } from '../../types';

// Mock data - à remplacer par des données réelles
const featuredProducts: ProductSummary[] = [
  {
    id: 1,
    name: 'Smartphone Galaxy S24',
    slug: 'smartphone-galaxy-s24',
    price: 899.99,
    compare_price: 999.99,
    primary_image: '/images/products/smartphone-1.jpg',
    discount_percentage: 10,
    is_in_stock: true,
    average_rating: 4.5,
    reviews_count: 128,
    seller_name: 'TechStore Pro',
  },
  {
    id: 2,
    name: 'Casque Audio Sans Fil',
    slug: 'casque-audio-sans-fil',
    price: 199.99,
    compare_price: 249.99,
    primary_image: '/images/products/headphones-1.jpg',
    discount_percentage: 20,
    is_in_stock: true,
    average_rating: 4.8,
    reviews_count: 89,
    seller_name: 'AudioWorld',
  },
  {
    id: 3,
    name: 'Montre Connectée Sport',
    slug: 'montre-connectee-sport',
    price: 299.99,
    compare_price: 349.99,
    primary_image: '/images/products/smartwatch-1.jpg',
    discount_percentage: 14,
    is_in_stock: true,
    average_rating: 4.6,
    reviews_count: 156,
    seller_name: 'FitnessGear',
  },
  {
    id: 4,
    name: 'Laptop Gaming Pro',
    slug: 'laptop-gaming-pro',
    price: 1299.99,
    compare_price: 1499.99,
    primary_image: '/images/products/laptop-1.jpg',
    discount_percentage: 13,
    is_in_stock: true,
    average_rating: 4.7,
    reviews_count: 67,
    seller_name: 'GamingTech',
  },
];

const FeaturedProducts: React.FC = () => {
  const isLoading = false; // À remplacer par l'état de chargement réel

  return (
    <section className="py-16 lg:py-24 bg-white">
      <div className="container-custom">
        <div className="text-center mb-12">
          <h2 className="text-3xl lg:text-4xl font-bold text-gray-900 mb-4">
            Produits vedettes
          </h2>
          <p className="text-xl text-gray-600 max-w-2xl mx-auto">
            Découvrez nos produits les plus populaires et les mieux notés par nos clients
          </p>
        </div>

        {isLoading ? (
          <div className="flex justify-center py-12">
            <LoadingSpinner size="lg" text="Chargement des produits..." />
          </div>
        ) : (
          <>
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
              {featuredProducts.map((product) => (
                <ProductCard
                  key={product.id}
                  product={product}
                  className="product-card"
                />
              ))}
            </div>

            <div className="text-center">
              <Link
                to="/products?featured=true"
                className="btn btn-primary btn-lg inline-flex items-center"
              >
                Voir tous les produits vedettes
                <ArrowRightIcon className="h-5 w-5 ml-2" />
              </Link>
            </div>
          </>
        )}
      </div>
    </section>
  );
};

export default FeaturedProducts;


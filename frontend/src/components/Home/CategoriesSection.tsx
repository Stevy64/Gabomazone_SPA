import React from 'react';
import { Link } from 'react-router-dom';

const categories = [
  {
    id: 1,
    name: 'Électronique',
    slug: 'electronics',
    image: '/images/categories/electronics.jpg',
    productCount: 1250,
  },
  {
    id: 2,
    name: 'Mode',
    slug: 'fashion',
    image: '/images/categories/fashion.jpg',
    productCount: 890,
  },
  {
    id: 3,
    name: 'Maison',
    slug: 'home',
    image: '/images/categories/home.jpg',
    productCount: 650,
  },
  {
    id: 4,
    name: 'Sport',
    slug: 'sports',
    image: '/images/categories/sports.jpg',
    productCount: 420,
  },
  {
    id: 5,
    name: 'Beauté',
    slug: 'beauty',
    image: '/images/categories/beauty.jpg',
    productCount: 380,
  },
  {
    id: 6,
    name: 'Livres',
    slug: 'books',
    image: '/images/categories/books.jpg',
    productCount: 210,
  },
];

const CategoriesSection: React.FC = () => {
  return (
    <section className="py-16 lg:py-24 bg-gray-50">
      <div className="container-custom">
        <div className="text-center mb-12">
          <h2 className="text-3xl lg:text-4xl font-bold text-gray-900 mb-4">
            Parcourez nos catégories
          </h2>
          <p className="text-xl text-gray-600 max-w-2xl mx-auto">
            Trouvez exactement ce que vous cherchez parmi nos nombreuses catégories de produits
          </p>
        </div>

        <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-6">
          {categories.map((category) => (
            <Link
              key={category.id}
              to={`/products?category=${category.slug}`}
              className="group"
            >
              <div className="card-hover text-center p-6">
                <div className="aspect-square bg-gray-200 rounded-full mb-4 overflow-hidden group-hover:scale-105 transition-transform duration-300">
                  <div className="w-full h-full flex items-center justify-center bg-gradient-to-br from-primary-100 to-secondary-100">
                    <span className="text-2xl">
                      {category.name === 'Électronique' && '📱'}
                      {category.name === 'Mode' && '👗'}
                      {category.name === 'Maison' && '🏠'}
                      {category.name === 'Sport' && '⚽'}
                      {category.name === 'Beauté' && '💄'}
                      {category.name === 'Livres' && '📚'}
                    </span>
                  </div>
                </div>
                <h3 className="font-semibold text-gray-900 mb-1 group-hover:text-primary-600 transition-colors">
                  {category.name}
                </h3>
                <p className="text-sm text-gray-500">
                  {category.productCount} produits
                </p>
              </div>
            </Link>
          ))}
        </div>
      </div>
    </section>
  );
};

export default CategoriesSection;


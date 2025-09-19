import React from 'react';
import { Helmet } from 'react-helmet-async';

const ProductsPage: React.FC = () => {
  return (
    <>
      <Helmet>
        <title>Produits - Gabomazone</title>
        <meta name="description" content="Découvrez tous nos produits de qualité sur Gabomazone." />
      </Helmet>
      
      <div className="min-h-screen bg-gray-50">
        <div className="container-custom py-8">
          <h1 className="text-3xl font-bold text-gray-900 mb-8">
            Tous les produits
          </h1>
          
          <div className="text-center py-12">
            <p className="text-gray-600">
              Page des produits en cours de développement...
            </p>
          </div>
        </div>
      </div>
    </>
  );
};

export default ProductsPage;


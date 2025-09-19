import React from 'react';
import { Link } from 'react-router-dom';
import { Helmet } from 'react-helmet-async';
import { HomeIcon } from '@heroicons/react/24/outline';

const NotFoundPage: React.FC = () => {
  return (
    <>
      <Helmet>
        <title>Page non trouvée - Gabomazone</title>
        <meta name="description" content="La page que vous recherchez n'existe pas." />
      </Helmet>
      
      <div className="min-h-screen flex items-center justify-center bg-gray-50">
        <div className="max-w-md w-full text-center">
          <div className="mb-8">
            <h1 className="text-9xl font-bold text-primary-600">404</h1>
            <h2 className="text-2xl font-semibold text-gray-900 mt-4">
              Page non trouvée
            </h2>
            <p className="text-gray-600 mt-2">
              Désolé, la page que vous recherchez n'existe pas ou a été déplacée.
            </p>
          </div>
          
          <div className="space-y-4">
            <Link
              to="/"
              className="btn btn-primary inline-flex items-center"
            >
              <HomeIcon className="h-5 w-5 mr-2" />
              Retour à l'accueil
            </Link>
            
            <div className="text-sm text-gray-500">
              <p>Ou essayez de :</p>
              <div className="mt-2 space-x-4">
                <Link to="/products" className="text-primary-600 hover:text-primary-700">
                  Parcourir les produits
                </Link>
                <span>•</span>
                <Link to="/contact" className="text-primary-600 hover:text-primary-700">
                  Nous contacter
                </Link>
              </div>
            </div>
          </div>
        </div>
      </div>
    </>
  );
};

export default NotFoundPage;


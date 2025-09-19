import React from 'react';
import { Helmet } from 'react-helmet-async';

const WishlistPage: React.FC = () => {
  return (
    <>
      <Helmet>
        <title>Liste de souhaits - Gabomazone</title>
        <meta name="description" content="Consultez votre liste de souhaits sur Gabomazone." />
      </Helmet>
      
      <div className="min-h-screen bg-gray-50">
        <div className="container-custom py-8">
          <h1 className="text-3xl font-bold text-gray-900 mb-8">
            Ma liste de souhaits
          </h1>
          
          <div className="text-center py-12">
            <p className="text-gray-600">
              Page de la liste de souhaits en cours de développement...
            </p>
          </div>
        </div>
      </div>
    </>
  );
};

export default WishlistPage;


import React from 'react';
import { Helmet } from 'react-helmet-async';

const CheckoutPage: React.FC = () => {
  return (
    <>
      <Helmet>
        <title>Commande - Gabomazone</title>
        <meta name="description" content="Finalisez votre commande sur Gabomazone." />
      </Helmet>
      
      <div className="min-h-screen bg-gray-50">
        <div className="container-custom py-8">
          <h1 className="text-3xl font-bold text-gray-900 mb-8">
            Finaliser la commande
          </h1>
          
          <div className="text-center py-12">
            <p className="text-gray-600">
              Page de commande en cours de développement...
            </p>
          </div>
        </div>
      </div>
    </>
  );
};

export default CheckoutPage;


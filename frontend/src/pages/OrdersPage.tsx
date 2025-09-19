import React from 'react';
import { Helmet } from 'react-helmet-async';

const OrdersPage: React.FC = () => {
  return (
    <>
      <Helmet>
        <title>Mes commandes - Gabomazone</title>
        <meta name="description" content="Consultez vos commandes sur Gabomazone." />
      </Helmet>
      
      <div className="min-h-screen bg-gray-50">
        <div className="container-custom py-8">
          <h1 className="text-3xl font-bold text-gray-900 mb-8">
            Mes commandes
          </h1>
          
          <div className="text-center py-12">
            <p className="text-gray-600">
              Page des commandes en cours de développement...
            </p>
          </div>
        </div>
      </div>
    </>
  );
};

export default OrdersPage;


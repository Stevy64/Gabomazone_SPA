import React from 'react';
import { Helmet } from 'react-helmet-async';

const OrderDetailPage: React.FC = () => {
  return (
    <>
      <Helmet>
        <title>Détail de la commande - Gabomazone</title>
        <meta name="description" content="Consultez le détail de votre commande sur Gabomazone." />
      </Helmet>
      
      <div className="min-h-screen bg-gray-50">
        <div className="container-custom py-8">
          <h1 className="text-3xl font-bold text-gray-900 mb-8">
            Détail de la commande
          </h1>
          
          <div className="text-center py-12">
            <p className="text-gray-600">
              Page de détail de la commande en cours de développement...
            </p>
          </div>
        </div>
      </div>
    </>
  );
};

export default OrderDetailPage;


import React from 'react';
import { Helmet } from 'react-helmet-async';

const DashboardPage: React.FC = () => {
  return (
    <>
      <Helmet>
        <title>Tableau de bord - Gabomazone</title>
        <meta name="description" content="Gérez votre tableau de bord sur Gabomazone." />
      </Helmet>
      
      <div className="min-h-screen bg-gray-50">
        <div className="container-custom py-8">
          <h1 className="text-3xl font-bold text-gray-900 mb-8">
            Tableau de bord
          </h1>
          
          <div className="text-center py-12">
            <p className="text-gray-600">
              Page du tableau de bord en cours de développement...
            </p>
          </div>
        </div>
      </div>
    </>
  );
};

export default DashboardPage;


import React from 'react';
import { Link } from 'react-router-dom';
import { ArrowRightIcon, PlayIcon } from '@heroicons/react/24/outline';

const HeroSection: React.FC = () => {
  return (
    <section className="relative bg-gradient-to-r from-primary-600 to-secondary-600 text-white">
      <div className="container-custom py-20 lg:py-32">
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-12 items-center">
          {/* Content */}
          <div className="space-y-8">
            <div className="space-y-4">
              <h1 className="text-4xl lg:text-6xl font-bold leading-tight">
                Découvrez des milliers de 
                <span className="block text-accent-400">produits exceptionnels</span>
              </h1>
              <p className="text-xl text-gray-200 max-w-2xl">
                Gabomazone est votre marketplace de confiance. Trouvez tout ce dont vous avez besoin 
                auprès de vendeurs vérifiés, avec une livraison rapide et des prix compétitifs.
              </p>
            </div>
            
            <div className="flex flex-col sm:flex-row gap-4">
              <Link
                to="/products"
                className="btn btn-lg bg-white text-primary-600 hover:bg-gray-100 inline-flex items-center justify-center"
              >
                Commencer mes achats
                <ArrowRightIcon className="h-5 w-5 ml-2" />
              </Link>
              <button className="btn btn-lg border-2 border-white text-white hover:bg-white hover:text-primary-600 inline-flex items-center justify-center">
                <PlayIcon className="h-5 w-5 mr-2" />
                Voir la démo
              </button>
            </div>
            
            {/* Stats */}
            <div className="grid grid-cols-3 gap-8 pt-8">
              <div className="text-center">
                <div className="text-3xl font-bold text-accent-400">10K+</div>
                <div className="text-gray-300">Produits</div>
              </div>
              <div className="text-center">
                <div className="text-3xl font-bold text-accent-400">500+</div>
                <div className="text-gray-300">Vendeurs</div>
              </div>
              <div className="text-center">
                <div className="text-3xl font-bold text-accent-400">50K+</div>
                <div className="text-gray-300">Clients</div>
              </div>
            </div>
          </div>
          
          {/* Image/Video Placeholder */}
          <div className="relative">
            <div className="aspect-square bg-white bg-opacity-10 rounded-2xl flex items-center justify-center backdrop-blur-sm">
              <div className="text-center">
                <div className="w-32 h-32 bg-white bg-opacity-20 rounded-full flex items-center justify-center mx-auto mb-4">
                  <PlayIcon className="h-16 w-16 text-white" />
                </div>
                <p className="text-lg font-medium">Découvrez notre marketplace</p>
              </div>
            </div>
            
            {/* Floating Elements */}
            <div className="absolute -top-4 -right-4 w-24 h-24 bg-accent-400 rounded-full opacity-20 animate-bounce-slow"></div>
            <div className="absolute -bottom-4 -left-4 w-16 h-16 bg-white rounded-full opacity-20 animate-pulse-slow"></div>
          </div>
        </div>
      </div>
      
      {/* Background Pattern */}
      <div className="absolute inset-0 bg-black bg-opacity-10">
        <div className="absolute inset-0" style={{
          backgroundImage: `url("data:image/svg+xml,%3Csvg width='60' height='60' viewBox='0 0 60 60' xmlns='http://www.w3.org/2000/svg'%3E%3Cg fill='none' fill-rule='evenodd'%3E%3Cg fill='%23ffffff' fill-opacity='0.1'%3E%3Ccircle cx='30' cy='30' r='2'/%3E%3C/g%3E%3C/g%3E%3C/svg%3E")`,
        }}></div>
      </div>
    </section>
  );
};

export default HeroSection;


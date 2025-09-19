import React from 'react';
import {
  TruckIcon,
  ShieldCheckIcon,
  ArrowPathIcon,
  CreditCardIcon,
  PhoneIcon,
  ChatBubbleLeftRightIcon,
} from '@heroicons/react/24/outline';

const features = [
  {
    icon: TruckIcon,
    title: 'Livraison rapide',
    description: 'Livraison gratuite dès 50€ en 24-48h',
  },
  {
    icon: ShieldCheckIcon,
    title: 'Achat sécurisé',
    description: 'Paiement 100% sécurisé et protégé',
  },
  {
    icon: ArrowPathIcon,
    title: 'Retours gratuits',
    description: '30 jours pour changer d\'avis',
  },
  {
    icon: CreditCardIcon,
    title: 'Paiement flexible',
    description: 'Paiement en 3x sans frais',
  },
  {
    icon: PhoneIcon,
    title: 'Support 24/7',
    description: 'Assistance client disponible 24h/24',
  },
  {
    icon: ChatBubbleLeftRightIcon,
    title: 'Chat en direct',
    description: 'Réponse immédiate à vos questions',
  },
];

const FeaturesSection: React.FC = () => {
  return (
    <section className="py-16 lg:py-24 bg-white">
      <div className="container-custom">
        <div className="text-center mb-12">
          <h2 className="text-3xl lg:text-4xl font-bold text-gray-900 mb-4">
            Pourquoi choisir Gabomazone ?
          </h2>
          <p className="text-xl text-gray-600 max-w-2xl mx-auto">
            Nous nous engageons à vous offrir la meilleure expérience d'achat possible
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-8">
          {features.map((feature, index) => (
            <div key={index} className="text-center group">
              <div className="inline-flex items-center justify-center w-16 h-16 bg-primary-100 rounded-full mb-6 group-hover:bg-primary-200 transition-colors duration-300">
                <feature.icon className="h-8 w-8 text-primary-600" />
              </div>
              <h3 className="text-xl font-semibold text-gray-900 mb-3">
                {feature.title}
              </h3>
              <p className="text-gray-600">
                {feature.description}
              </p>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
};

export default FeaturesSection;


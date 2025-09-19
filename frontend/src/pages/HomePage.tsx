import React from 'react';
import { Helmet } from 'react-helmet-async';
import HeroSection from '../components/Home/HeroSection';
import FeaturedProducts from '../components/Home/FeaturedProducts';
import CategoriesSection from '../components/Home/CategoriesSection';
import NewsletterSection from '../components/Home/NewsletterSection';
import FeaturesSection from '../components/Home/FeaturesSection';

const HomePage: React.FC = () => {
  return (
    <>
      <Helmet>
        <title>Gabomazone - Marketplace Multivendeur</title>
        <meta 
          name="description" 
          content="Découvrez des milliers de produits de qualité auprès de vendeurs vérifiés sur Gabomazone. Livraison rapide, prix compétitifs, satisfaction garantie." 
        />
      </Helmet>
      
      <div className="min-h-screen">
        <HeroSection />
        <CategoriesSection />
        <FeaturedProducts />
        <FeaturesSection />
        <NewsletterSection />
      </div>
    </>
  );
};

export default HomePage;


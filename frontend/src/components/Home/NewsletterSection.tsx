import React, { useState } from 'react';
import { EnvelopeIcon } from '@heroicons/react/24/outline';
import { toast } from 'react-hot-toast';

const NewsletterSection: React.FC = () => {
  const [email, setEmail] = useState('');
  const [isLoading, setIsLoading] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    
    if (!email) {
      toast.error('Veuillez saisir votre adresse email');
      return;
    }

    setIsLoading(true);
    
    try {
      // Simuler l'envoi de l'email
      await new Promise(resolve => setTimeout(resolve, 1000));
      toast.success('Merci ! Vous êtes maintenant abonné à notre newsletter');
      setEmail('');
    } catch (error) {
      toast.error('Erreur lors de l\'abonnement. Veuillez réessayer.');
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <section className="py-16 lg:py-24 bg-primary-600">
      <div className="container-custom">
        <div className="max-w-4xl mx-auto text-center">
          <div className="mb-8">
            <EnvelopeIcon className="h-16 w-16 text-white mx-auto mb-4" />
            <h2 className="text-3xl lg:text-4xl font-bold text-white mb-4">
              Restez informé de nos offres
            </h2>
            <p className="text-xl text-primary-100">
              Recevez en exclusivité nos meilleures offres, nouveautés et conseils d'experts
            </p>
          </div>

          <form onSubmit={handleSubmit} className="max-w-md mx-auto">
            <div className="flex flex-col sm:flex-row gap-4">
              <div className="flex-1">
                <input
                  type="email"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  placeholder="Votre adresse email"
                  className="w-full px-4 py-3 rounded-lg border-0 text-gray-900 placeholder-gray-500 focus:ring-2 focus:ring-white focus:ring-offset-2 focus:ring-offset-primary-600"
                  required
                />
              </div>
              <button
                type="submit"
                disabled={isLoading}
                className="btn bg-white text-primary-600 hover:bg-gray-100 px-8 py-3 font-semibold disabled:opacity-50 disabled:cursor-not-allowed"
              >
                {isLoading ? 'Envoi...' : 'S\'abonner'}
              </button>
            </div>
          </form>

          <p className="text-sm text-primary-200 mt-4">
            En vous abonnant, vous acceptez de recevoir nos emails marketing. 
            Vous pouvez vous désabonner à tout moment.
          </p>
        </div>
      </div>
    </section>
  );
};

export default NewsletterSection;


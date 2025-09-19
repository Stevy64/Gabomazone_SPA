import React, { useState } from 'react';
import { useStripe, useElements, CardElement } from '@stripe/react-stripe-js';
import { toast } from 'react-hot-toast';
import LoadingSpinner from '@/components/UI/LoadingSpinner';

interface StripePaymentProps {
  amount: number;
  orderId: string;
  onSuccess: (paymentIntent: any) => void;
  onError: (error: string) => void;
  className?: string;
}

const StripePayment: React.FC<StripePaymentProps> = ({
  amount,
  orderId,
  onSuccess,
  onError,
  className,
}) => {
  const stripe = useStripe();
  const elements = useElements();
  const [isProcessing, setIsProcessing] = useState(false);

  const handleSubmit = async (event: React.FormEvent) => {
    event.preventDefault();

    if (!stripe || !elements) {
      return;
    }

    setIsProcessing(true);

    try {
      // Créer le payment intent côté serveur
      const response = await fetch('/api/payments/create-payment-intent/', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${localStorage.getItem('access_token')}`,
        },
        body: JSON.stringify({
          amount: Math.round(amount * 100), // Convertir en centimes
          order_id: orderId,
          currency: 'eur',
        }),
      });

      const { client_secret, error } = await response.json();

      if (error) {
        throw new Error(error);
      }

      // Confirmer le paiement avec Stripe
      const { error: stripeError, paymentIntent } = await stripe.confirmCardPayment(
        client_secret,
        {
          payment_method: {
            card: elements.getElement(CardElement)!,
            billing_details: {
              name: 'Client Gabomazone',
            },
          },
        }
      );

      if (stripeError) {
        throw new Error(stripeError.message);
      }

      if (paymentIntent.status === 'succeeded') {
        toast.success('Paiement effectué avec succès !');
        onSuccess(paymentIntent);
      }
    } catch (error: any) {
      console.error('Erreur de paiement Stripe:', error);
      toast.error(error.message || 'Erreur lors du paiement');
      onError(error.message || 'Erreur lors du paiement');
    } finally {
      setIsProcessing(false);
    }
  };

  const cardElementOptions = {
    style: {
      base: {
        fontSize: '16px',
        color: '#424770',
        '::placeholder': {
          color: '#aab7c4',
        },
      },
      invalid: {
        color: '#9e2146',
      },
    },
  };

  return (
    <form onSubmit={handleSubmit} className={className}>
      <div className="space-y-4">
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Informations de carte bancaire
          </label>
          <div className="p-4 border border-gray-300 rounded-lg bg-white">
            <CardElement options={cardElementOptions} />
          </div>
        </div>

        <div className="bg-gray-50 p-4 rounded-lg">
          <div className="flex justify-between text-sm">
            <span>Montant à payer:</span>
            <span className="font-medium">{amount.toFixed(2)} €</span>
          </div>
        </div>

        <button
          type="submit"
          disabled={!stripe || isProcessing}
          className="w-full btn btn-primary btn-lg disabled:opacity-50 disabled:cursor-not-allowed"
        >
          {isProcessing ? (
            <div className="flex items-center justify-center">
              <LoadingSpinner size="sm" className="mr-2" />
              Traitement en cours...
            </div>
          ) : (
            `Payer ${amount.toFixed(2)} €`
          )}
        </button>

        <div className="text-xs text-gray-500 text-center">
          <p>🔒 Paiement sécurisé par Stripe</p>
          <p>Vos informations de carte sont chiffrées et sécurisées</p>
        </div>
      </div>
    </form>
  );
};

export default StripePayment;

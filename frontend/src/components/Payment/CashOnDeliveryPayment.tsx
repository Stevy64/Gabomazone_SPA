import React, { useState } from 'react';
import { toast } from 'react-hot-toast';
import { BanknotesIcon, TruckIcon, ClockIcon } from '@heroicons/react/24/outline';

interface CashOnDeliveryPaymentProps {
  amount: number;
  orderId: string;
  onSuccess: (paymentData: any) => void;
  onError: (error: string) => void;
  className?: string;
}

const CashOnDeliveryPayment: React.FC<CashOnDeliveryPaymentProps> = ({
  amount,
  orderId,
  onSuccess,
  onError,
  className,
}) => {
  const [isConfirming, setIsConfirming] = useState(false);
  const [isConfirmed, setIsConfirmed] = useState(false);

  const handleConfirm = async () => {
    setIsConfirming(true);

    try {
      // Confirmer le paiement à la livraison
      const response = await fetch('/api/payments/confirm-cash-delivery/', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${localStorage.getItem('access_token')}`,
        },
        body: JSON.stringify({
          order_id: orderId,
          amount: amount,
        }),
      });

      const result = await response.json();

      if (result.success) {
        setIsConfirmed(true);
        toast.success('Commande confirmée pour paiement à la livraison !');
        onSuccess(result);
      } else {
        throw new Error(result.error || 'Erreur lors de la confirmation');
      }
    } catch (error: any) {
      console.error('Erreur paiement à la livraison:', error);
      toast.error(error.message || 'Erreur lors de la confirmation');
      onError(error.message || 'Erreur lors de la confirmation');
    } finally {
      setIsConfirming(false);
    }
  };

  const processingFee = 2.00; // Frais fixes pour le paiement à la livraison
  const totalAmount = amount + processingFee;

  return (
    <div className={className}>
      <div className="space-y-6">
        <div className="text-center">
          <div className="inline-flex items-center justify-center w-16 h-16 bg-yellow-100 rounded-full mb-4">
            <BanknotesIcon className="h-8 w-8 text-yellow-600" />
          </div>
          <h3 className="text-lg font-medium text-gray-900 mb-2">
            Paiement à la livraison
          </h3>
          <p className="text-sm text-gray-600">
            Payez en espèces à la réception de votre commande
          </p>
        </div>

        {!isConfirmed ? (
          <div className="space-y-4">
            {/* Informations sur le paiement */}
            <div className="bg-gray-50 p-4 rounded-lg space-y-2">
              <div className="flex justify-between text-sm">
                <span>Montant de la commande:</span>
                <span>{amount.toFixed(2)} €</span>
              </div>
              <div className="flex justify-between text-sm">
                <span>Frais de paiement à la livraison:</span>
                <span>+{processingFee.toFixed(2)} €</span>
              </div>
              <div className="flex justify-between font-medium text-gray-900 border-t pt-2">
                <span>Total à payer:</span>
                <span>{totalAmount.toFixed(2)} €</span>
              </div>
            </div>

            {/* Instructions */}
            <div className="bg-blue-50 p-4 rounded-lg">
              <h4 className="font-medium text-blue-900 mb-2">Instructions importantes:</h4>
              <ul className="text-sm text-blue-800 space-y-1">
                <li>• Préparez l'argent exact ou en petite monnaie</li>
                <li>• Vérifiez votre commande avant de payer</li>
                <li>• Le livreur ne peut pas rendre la monnaie</li>
                <li>• Vous recevrez un reçu après le paiement</li>
              </ul>
            </div>

            {/* Informations de livraison */}
            <div className="space-y-3">
              <div className="flex items-center space-x-3 text-sm text-gray-600">
                <TruckIcon className="h-5 w-5" />
                <span>Livraison estimée: 2-5 jours ouvrés</span>
              </div>
              <div className="flex items-center space-x-3 text-sm text-gray-600">
                <ClockIcon className="h-5 w-5" />
                <span>Heures de livraison: 9h00 - 18h00</span>
              </div>
            </div>

            {/* Confirmation */}
            <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-4">
              <div className="flex items-start space-x-3">
                <div className="flex-shrink-0">
                  <svg className="h-5 w-5 text-yellow-400" viewBox="0 0 20 20" fill="currentColor">
                    <path fillRule="evenodd" d="M8.257 3.099c.765-1.36 2.722-1.36 3.486 0l5.58 9.92c.75 1.334-.213 2.98-1.742 2.98H4.42c-1.53 0-2.493-1.646-1.743-2.98l5.58-9.92zM11 13a1 1 0 11-2 0 1 1 0 012 0zm-1-8a1 1 0 00-1 1v3a1 1 0 002 0V6a1 1 0 00-1-1z" clipRule="evenodd" />
                  </svg>
                </div>
                <div className="text-sm text-yellow-800">
                  <p className="font-medium">Attention:</p>
                  <p>En confirmant, vous vous engagez à payer {totalAmount.toFixed(2)} € en espèces à la livraison.</p>
                </div>
              </div>
            </div>

            <button
              onClick={handleConfirm}
              disabled={isConfirming}
              className="w-full btn btn-primary btn-lg disabled:opacity-50 disabled:cursor-not-allowed"
            >
              {isConfirming ? 'Confirmation en cours...' : `Confirmer le paiement à la livraison (${totalAmount.toFixed(2)} €)`}
            </button>
          </div>
        ) : (
          <div className="text-center space-y-4">
            <div className="inline-flex items-center justify-center w-16 h-16 bg-green-100 rounded-full">
              <svg className="h-8 w-8 text-green-600" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
              </svg>
            </div>
            <div>
              <p className="text-lg font-medium text-green-900 mb-2">
                Commande confirmée !
              </p>
              <p className="text-sm text-gray-600">
                Votre commande sera préparée pour le paiement à la livraison.
              </p>
            </div>
          </div>
        )}

        <div className="text-xs text-gray-500 text-center">
          <p>💰 Paiement en espèces à la livraison</p>
          <p>Frais de {processingFee}€ inclus pour le service</p>
        </div>
      </div>
    </div>
  );
};

export default CashOnDeliveryPayment;

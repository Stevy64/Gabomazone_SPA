import React from 'react';
import { PayPalButtons, PayPalScriptProvider } from '@paypal/react-paypal-js';
import { toast } from 'react-hot-toast';

interface PayPalPaymentProps {
  amount: number;
  orderId: string;
  onSuccess: (paymentData: any) => void;
  onError: (error: string) => void;
  className?: string;
}

const PayPalPayment: React.FC<PayPalPaymentProps> = ({
  amount,
  orderId,
  onSuccess,
  onError,
  className,
}) => {
  const handleApprove = async (data: any, actions: any) => {
    try {
      // Capturer le paiement côté serveur
      const response = await fetch('/api/payments/capture-paypal-payment/', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${localStorage.getItem('access_token')}`,
        },
        body: JSON.stringify({
          order_id: orderId,
          paypal_order_id: data.orderID,
        }),
      });

      const result = await response.json();

      if (result.success) {
        toast.success('Paiement PayPal effectué avec succès !');
        onSuccess(data);
      } else {
        throw new Error(result.error || 'Erreur lors de la capture du paiement');
      }
    } catch (error: any) {
      console.error('Erreur PayPal:', error);
      toast.error(error.message || 'Erreur lors du paiement PayPal');
      onError(error.message || 'Erreur lors du paiement PayPal');
    }
  };

  const handleError = (error: any) => {
    console.error('Erreur PayPal:', error);
    toast.error('Erreur lors de l\'initialisation du paiement PayPal');
    onError('Erreur lors de l\'initialisation du paiement PayPal');
  };

  const handleCancel = () => {
    toast('Paiement PayPal annulé', { icon: 'ℹ️' });
  };

  return (
    <div className={className}>
      <div className="space-y-4">
        <div className="text-center">
          <h3 className="text-lg font-medium text-gray-900 mb-2">
            Paiement via PayPal
          </h3>
          <p className="text-sm text-gray-600">
            Montant: <span className="font-semibold">{amount.toFixed(2)} €</span>
          </p>
        </div>

        <div className="flex justify-center">
          <PayPalButtons
            createOrder={async () => {
              try {
                const response = await fetch('/api/payments/create-paypal-order/', {
                  method: 'POST',
                  headers: {
                    'Content-Type': 'application/json',
                    'Authorization': `Bearer ${localStorage.getItem('access_token')}`,
                  },
                  body: JSON.stringify({
                    amount: amount,
                    order_id: orderId,
                    currency: 'EUR',
                  }),
                });

                const { order_id } = await response.json();
                return order_id;
              } catch (error) {
                console.error('Erreur création commande PayPal:', error);
                throw error;
              }
            }}
            onApprove={handleApprove}
            onError={handleError}
            onCancel={handleCancel}
            style={{
              layout: 'vertical',
              color: 'blue',
              shape: 'rect',
              label: 'paypal',
            }}
          />
        </div>

        <div className="text-xs text-gray-500 text-center">
          <p>🅿️ Paiement sécurisé par PayPal</p>
          <p>Vous serez redirigé vers PayPal pour finaliser le paiement</p>
        </div>
      </div>
    </div>
  );
};

export default PayPalPayment;

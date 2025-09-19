import React, { useState } from 'react';
import { toast } from 'react-hot-toast';
import { PhoneIcon, QrCodeIcon } from '@heroicons/react/24/outline';
import { QRCodeSVG } from 'qrcode.react';
import LoadingSpinner from '@/components/UI/LoadingSpinner';

interface AirtelMoneyPaymentProps {
  amount: number;
  orderId: string;
  onSuccess: (paymentData: any) => void;
  onError: (error: string) => void;
  className?: string;
}

const AirtelMoneyPayment: React.FC<AirtelMoneyPaymentProps> = ({
  amount,
  orderId,
  onSuccess,
  onError,
  className,
}) => {
  const [phoneNumber, setPhoneNumber] = useState('');
  const [isProcessing, setIsProcessing] = useState(false);
  const [qrCode, setQrCode] = useState<string | null>(null);
  const [paymentStatus, setPaymentStatus] = useState<'pending' | 'processing' | 'success' | 'error'>('pending');

  const handlePhoneSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    
    if (!phoneNumber || phoneNumber.length < 9) {
      toast.error('Veuillez saisir un numéro de téléphone valide');
      return;
    }

    setIsProcessing(true);
    setPaymentStatus('processing');

    try {
      // Initier le paiement Airtel Money
      const response = await fetch('/api/payments/initiate-airtel-payment/', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${localStorage.getItem('access_token')}`,
        },
        body: JSON.stringify({
          amount: amount,
          order_id: orderId,
          phone_number: phoneNumber,
          currency: 'EUR',
        }),
      });

      const result = await response.json();

      if (result.success) {
        setQrCode(result.qr_code);
        setPaymentStatus('pending');
        toast.success('Code QR généré ! Scannez-le avec votre app Airtel Money');
        
        // Vérifier le statut du paiement périodiquement
        checkPaymentStatus(result.transaction_id);
      } else {
        throw new Error(result.error || 'Erreur lors de l\'initiation du paiement');
      }
    } catch (error: any) {
      console.error('Erreur Airtel Money:', error);
      toast.error(error.message || 'Erreur lors du paiement Airtel Money');
      onError(error.message || 'Erreur lors du paiement Airtel Money');
      setPaymentStatus('error');
    } finally {
      setIsProcessing(false);
    }
  };

  const checkPaymentStatus = async (transactionId: string) => {
    const checkStatus = async () => {
      try {
        const response = await fetch(`/api/payments/check-airtel-status/${transactionId}/`, {
          headers: {
            'Authorization': `Bearer ${localStorage.getItem('access_token')}`,
          },
        });

        const result = await response.json();

        if (result.status === 'completed') {
          setPaymentStatus('success');
          toast.success('Paiement Airtel Money effectué avec succès !');
          onSuccess(result);
        } else if (result.status === 'failed') {
          setPaymentStatus('error');
          toast.error('Paiement Airtel Money échoué');
          onError('Paiement Airtel Money échoué');
        } else if (result.status === 'pending') {
          // Continuer à vérifier
          setTimeout(checkStatus, 3000);
        }
      } catch (error) {
        console.error('Erreur vérification statut:', error);
        setTimeout(checkStatus, 5000);
      }
    };

    // Vérifier immédiatement puis toutes les 3 secondes
    setTimeout(checkStatus, 2000);
  };

  return (
    <div className={className}>
      <div className="space-y-6">
        <div className="text-center">
          <div className="inline-flex items-center justify-center w-16 h-16 bg-blue-100 rounded-full mb-4">
            <PhoneIcon className="h-8 w-8 text-blue-600" />
          </div>
          <h3 className="text-lg font-medium text-gray-900 mb-2">
            Paiement Airtel Money
          </h3>
          <p className="text-sm text-gray-600">
            Montant: <span className="font-semibold">{amount.toFixed(2)} €</span>
          </p>
        </div>

        {paymentStatus === 'pending' && !qrCode && (
          <form onSubmit={handlePhoneSubmit} className="space-y-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Numéro de téléphone Airtel
              </label>
              <input
                type="tel"
                value={phoneNumber}
                onChange={(e) => setPhoneNumber(e.target.value)}
                placeholder="+243 XXX XXX XXX"
                className="input"
                required
              />
            </div>

            <button
              type="submit"
              disabled={isProcessing}
              className="w-full btn btn-primary disabled:opacity-50 disabled:cursor-not-allowed"
            >
              {isProcessing ? (
                <div className="flex items-center justify-center">
                  <LoadingSpinner size="sm" className="mr-2" />
                  Initialisation...
                </div>
              ) : (
                'Générer le code QR'
              )}
            </button>
          </form>
        )}

        {qrCode && paymentStatus === 'pending' && (
          <div className="text-center space-y-4">
            <div className="bg-white p-6 rounded-lg border-2 border-dashed border-gray-300">
              <QRCodeSVG value={qrCode} size={200} />
            </div>
            
            <div className="space-y-2">
              <p className="text-sm font-medium text-gray-900">
                Scannez ce code QR avec votre app Airtel Money
              </p>
              <p className="text-xs text-gray-500">
                Ou saisissez le code de transaction dans l'application
              </p>
            </div>

            <div className="flex items-center justify-center space-x-2 text-sm text-gray-600">
              <LoadingSpinner size="sm" />
              <span>En attente du paiement...</span>
            </div>
          </div>
        )}

        {paymentStatus === 'success' && (
          <div className="text-center space-y-4">
            <div className="inline-flex items-center justify-center w-16 h-16 bg-green-100 rounded-full">
              <svg className="h-8 w-8 text-green-600" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
              </svg>
            </div>
            <p className="text-lg font-medium text-green-900">
              Paiement effectué avec succès !
            </p>
          </div>
        )}

        {paymentStatus === 'error' && (
          <div className="text-center space-y-4">
            <div className="inline-flex items-center justify-center w-16 h-16 bg-red-100 rounded-full">
              <svg className="h-8 w-8 text-red-600" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
              </svg>
            </div>
            <p className="text-lg font-medium text-red-900">
              Paiement échoué
            </p>
            <button
              onClick={() => {
                setQrCode(null);
                setPaymentStatus('pending');
                setPhoneNumber('');
              }}
              className="btn btn-outline"
            >
              Réessayer
            </button>
          </div>
        )}

        <div className="text-xs text-gray-500 text-center">
          <p>📱 Paiement mobile sécurisé</p>
          <p>Votre numéro sera utilisé uniquement pour le paiement</p>
        </div>
      </div>
    </div>
  );
};

export default AirtelMoneyPayment;

import React, { useState } from 'react';
import { usePayment } from './PaymentProvider';
import clsx from 'clsx';

interface PaymentMethodSelectorProps {
  selectedMethod: string | null;
  onMethodSelect: (methodId: string) => void;
  amount: number;
  className?: string;
}

const PaymentMethodSelector: React.FC<PaymentMethodSelectorProps> = ({
  selectedMethod,
  onMethodSelect,
  amount,
  className,
}) => {
  const { availableMethods } = usePayment();
  const [showDetails, setShowDetails] = useState<string | null>(null);

  // Filtrer les méthodes disponibles selon le montant
  const validMethods = availableMethods.filter(method => {
    if (!method.isActive) return false;
    if (method.minAmount && amount < method.minAmount) return false;
    if (method.maxAmount && amount > method.maxAmount) return false;
    return true;
  });

  const calculateProcessingFee = (method: any) => {
    const percentageFee = (amount * method.processingFeePercentage) / 100;
    return percentageFee + method.processingFeeFixed;
  };

  return (
    <div className={clsx('space-y-4', className)}>
      <h3 className="text-lg font-semibold text-gray-900">
        Choisissez votre méthode de paiement
      </h3>
      
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {validMethods.map((method) => {
          const processingFee = calculateProcessingFee(method);
          const totalAmount = amount + processingFee;
          const isSelected = selectedMethod === method.id;
          
          return (
            <div
              key={method.id}
              className={clsx(
                'border-2 rounded-lg p-4 cursor-pointer transition-all duration-200',
                isSelected
                  ? 'border-primary-500 bg-primary-50'
                  : 'border-gray-200 hover:border-gray-300 hover:bg-gray-50'
              )}
              onClick={() => onMethodSelect(method.id)}
            >
              <div className="flex items-start justify-between">
                <div className="flex items-center space-x-3">
                  <div className="text-2xl">{method.icon}</div>
                  <div>
                    <h4 className="font-medium text-gray-900">{method.name}</h4>
                    <p className="text-sm text-gray-600">{method.description}</p>
                  </div>
                </div>
                
                <div className="flex items-center space-x-2">
                  <input
                    type="radio"
                    checked={isSelected}
                    onChange={() => onMethodSelect(method.id)}
                    className="h-4 w-4 text-primary-600 focus:ring-primary-500"
                  />
                  {method.isOnline && (
                    <span className="inline-flex items-center px-2 py-1 rounded-full text-xs font-medium bg-green-100 text-green-800">
                      En ligne
                    </span>
                  )}
                </div>
              </div>
              
              {/* Détails des frais */}
              <div className="mt-3 text-sm text-gray-600">
                <div className="flex justify-between">
                  <span>Montant:</span>
                  <span>{amount.toFixed(2)} €</span>
                </div>
                {processingFee > 0 && (
                  <div className="flex justify-between">
                    <span>Frais de traitement:</span>
                    <span>+{processingFee.toFixed(2)} €</span>
                  </div>
                )}
                <div className="flex justify-between font-medium text-gray-900 border-t pt-1 mt-1">
                  <span>Total:</span>
                  <span>{totalAmount.toFixed(2)} €</span>
                </div>
              </div>
              
              {/* Informations supplémentaires */}
              <div className="mt-2">
                <button
                  type="button"
                  onClick={(e) => {
                    e.stopPropagation();
                    setShowDetails(showDetails === method.id ? null : method.id);
                  }}
                  className="text-xs text-primary-600 hover:text-primary-700"
                >
                  {showDetails === method.id ? 'Masquer' : 'Voir'} les détails
                </button>
                
                {showDetails === method.id && (
                  <div className="mt-2 p-3 bg-gray-50 rounded text-xs text-gray-600">
                    <div className="space-y-1">
                      <div>
                        <strong>Frais:</strong> {method.processingFeePercentage}% + {method.processingFeeFixed}€
                      </div>
                      {method.minAmount && (
                        <div>
                          <strong>Minimum:</strong> {method.minAmount}€
                        </div>
                      )}
                      {method.maxAmount && (
                        <div>
                          <strong>Maximum:</strong> {method.maxAmount}€
                        </div>
                      )}
                    </div>
                  </div>
                )}
              </div>
            </div>
          );
        })}
      </div>
      
      {validMethods.length === 0 && (
        <div className="text-center py-8 text-gray-500">
          <p>Aucune méthode de paiement disponible pour ce montant.</p>
        </div>
      )}
    </div>
  );
};

export default PaymentMethodSelector;

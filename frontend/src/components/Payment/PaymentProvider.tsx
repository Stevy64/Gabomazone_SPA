import React, { createContext, useContext, ReactNode } from 'react';
import { loadStripe } from '@stripe/stripe-js';
import { Elements } from '@stripe/react-stripe-js';
import { PayPalScriptProvider } from '@paypal/react-paypal-js';

// Configuration des passerelles de paiement
const stripePromise = loadStripe(process.env.REACT_APP_STRIPE_PUBLISHABLE_KEY || '');
const paypalClientId = process.env.REACT_APP_PAYPAL_CLIENT_ID || '';

interface PaymentContextType {
  // Méthodes de paiement disponibles
  availableMethods: PaymentMethod[];
  // Configuration des passerelles
  stripeConfig: any;
  paypalConfig: any;
}

interface PaymentMethod {
  id: string;
  name: string;
  type: 'stripe' | 'paypal' | 'airtel_money' | 'cash_on_delivery' | 'bank_transfer';
  isActive: boolean;
  isOnline: boolean;
  processingFeePercentage: number;
  processingFeeFixed: number;
  minAmount?: number;
  maxAmount?: number;
  icon: string;
  description: string;
}

const PaymentContext = createContext<PaymentContextType | undefined>(undefined);

export const usePayment = (): PaymentContextType => {
  const context = useContext(PaymentContext);
  if (!context) {
    throw new Error('usePayment must be used within a PaymentProvider');
  }
  return context;
};

interface PaymentProviderProps {
  children: ReactNode;
}

export const PaymentProvider: React.FC<PaymentProviderProps> = ({ children }) => {
  // Méthodes de paiement disponibles
  const availableMethods: PaymentMethod[] = [
    {
      id: 'stripe',
      name: 'Carte de crédit/débit',
      type: 'stripe',
      isActive: true,
      isOnline: true,
      processingFeePercentage: 2.9,
      processingFeeFixed: 0.30,
      minAmount: 0.50,
      maxAmount: 10000,
      icon: '💳',
      description: 'Paiement sécurisé par carte bancaire',
    },
    {
      id: 'paypal',
      name: 'PayPal',
      type: 'paypal',
      isActive: true,
      isOnline: true,
      processingFeePercentage: 3.4,
      processingFeeFixed: 0.35,
      minAmount: 1,
      maxAmount: 10000,
      icon: '🅿️',
      description: 'Paiement via votre compte PayPal',
    },
    {
      id: 'airtel_money',
      name: 'Airtel Money',
      type: 'airtel_money',
      isActive: true,
      isOnline: true,
      processingFeePercentage: 1.5,
      processingFeeFixed: 0.10,
      minAmount: 0.10,
      maxAmount: 5000,
      icon: '📱',
      description: 'Paiement mobile via Airtel Money',
    },
    {
      id: 'cash_on_delivery',
      name: 'Paiement à la livraison',
      type: 'cash_on_delivery',
      isActive: true,
      isOnline: false,
      processingFeePercentage: 0,
      processingFeeFixed: 2.00,
      minAmount: 5,
      maxAmount: 500,
      icon: '💰',
      description: 'Payez en espèces à la réception',
    },
    {
      id: 'bank_transfer',
      name: 'Virement bancaire',
      type: 'bank_transfer',
      isActive: true,
      isOnline: false,
      processingFeePercentage: 0,
      processingFeeFixed: 0,
      minAmount: 10,
      maxAmount: 50000,
      icon: '🏦',
      description: 'Virement bancaire traditionnel',
    },
  ];

  // Configuration Stripe
  const stripeConfig = {
    appearance: {
      theme: 'stripe' as const,
      variables: {
        colorPrimary: '#0ea5e9',
        colorBackground: '#ffffff',
        colorText: '#111827',
        colorDanger: '#ef4444',
        fontFamily: 'Inter, system-ui, sans-serif',
        spacingUnit: '4px',
        borderRadius: '8px',
      },
    },
    locale: 'fr' as const,
  };

  // Configuration PayPal
  const paypalConfig = {
    'client-id': paypalClientId,
    currency: 'EUR',
    locale: 'fr_FR',
    style: {
      layout: 'vertical' as const,
      color: 'blue' as const,
      shape: 'rect' as const,
      label: 'paypal' as const,
    },
  };

  const value: PaymentContextType = {
    availableMethods,
    stripeConfig,
    paypalConfig,
  };

  return (
    <PaymentContext.Provider value={value}>
      <Elements stripe={stripePromise} options={stripeConfig}>
        <PayPalScriptProvider options={paypalConfig}>
          {children}
        </PayPalScriptProvider>
      </Elements>
    </PaymentContext.Provider>
  );
};

export default PaymentProvider;

import React, { createContext, useContext, useReducer, useEffect, ReactNode } from 'react';
import { Cart, CartItem, Product } from '../types';
import { cartApi } from '../services/api';
import { toast } from 'react-hot-toast';
import { useAuth } from './AuthContext';

// Types pour le contexte du panier
interface CartState {
  cart: Cart | null;
  cartItems: CartItem[];
  totalItems: number;
  totalAmount: number;
  isLoading: boolean;
  error: string | null;
}

interface CartContextType extends CartState {
  addToCart: (productId: number, variantId?: number, quantity?: number) => Promise<void>;
  removeFromCart: (itemId: number) => Promise<void>;
  updateCartItem: (itemId: number, quantity: number) => Promise<void>;
  clearCart: () => Promise<void>;
  getCartSummary: () => Promise<any>;
  refreshCart: () => Promise<void>;
  clearError: () => void;
}

// Actions pour le reducer
type CartAction =
  | { type: 'CART_START' }
  | { type: 'CART_SUCCESS'; payload: Cart }
  | { type: 'CART_FAILURE'; payload: string }
  | { type: 'CART_CLEAR' }
  | { type: 'CART_CLEAR_ERROR' }
  | { type: 'CART_ADD_ITEM'; payload: CartItem }
  | { type: 'CART_REMOVE_ITEM'; payload: number }
  | { type: 'CART_UPDATE_ITEM'; payload: { itemId: number; quantity: number } };

// État initial
const initialState: CartState = {
  cart: null,
  cartItems: [],
  totalItems: 0,
  totalAmount: 0,
  isLoading: false,
  error: null,
};

// Reducer pour gérer l'état du panier
const cartReducer = (state: CartState, action: CartAction): CartState => {
  switch (action.type) {
    case 'CART_START':
      return {
        ...state,
        isLoading: true,
        error: null,
      };
    case 'CART_SUCCESS':
      return {
        ...state,
        cart: action.payload,
        cartItems: action.payload.items || [],
        totalItems: action.payload.total_items || 0,
        totalAmount: action.payload.total_amount || 0,
        isLoading: false,
        error: null,
      };
    case 'CART_FAILURE':
      return {
        ...state,
        isLoading: false,
        error: action.payload,
      };
    case 'CART_CLEAR':
      return {
        ...state,
        cart: null,
        cartItems: [],
        totalItems: 0,
        totalAmount: 0,
        isLoading: false,
        error: null,
      };
    case 'CART_CLEAR_ERROR':
      return {
        ...state,
        error: null,
      };
    case 'CART_ADD_ITEM':
      return {
        ...state,
        cartItems: [...state.cartItems, action.payload],
        totalItems: state.totalItems + action.payload.quantity,
        totalAmount: state.totalAmount + action.payload.total_price,
      };
    case 'CART_REMOVE_ITEM':
      const itemToRemove = state.cartItems.find(item => item.id === action.payload);
      return {
        ...state,
        cartItems: state.cartItems.filter(item => item.id !== action.payload),
        totalItems: itemToRemove ? state.totalItems - itemToRemove.quantity : state.totalItems,
        totalAmount: itemToRemove ? state.totalAmount - itemToRemove.total_price : state.totalAmount,
      };
    case 'CART_UPDATE_ITEM':
      return {
        ...state,
        cartItems: state.cartItems.map(item =>
          item.id === action.payload.itemId
            ? { ...item, quantity: action.payload.quantity, total_price: item.unit_price * action.payload.quantity }
            : item
        ),
        totalItems: state.cartItems.reduce((total, item) => 
          total + (item.id === action.payload.itemId ? action.payload.quantity : item.quantity), 0
        ),
        totalAmount: state.cartItems.reduce((total, item) => 
          total + (item.id === action.payload.itemId ? item.unit_price * action.payload.quantity : item.total_price), 0
        ),
      };
    default:
      return state;
  }
};

// Création du contexte
const CartContext = createContext<CartContextType | undefined>(undefined);

// Hook pour utiliser le contexte du panier
export const useCart = (): CartContextType => {
  const context = useContext(CartContext);
  if (!context) {
    throw new Error('useCart must be used within a CartProvider');
  }
  return context;
};

// Props pour le provider
interface CartProviderProps {
  children: ReactNode;
}

// Provider du panier
export const CartProvider: React.FC<CartProviderProps> = ({ children }) => {
  const [state, dispatch] = useReducer(cartReducer, initialState);
  const { isAuthenticated } = useAuth();

  // Charger le panier au montage du composant
  useEffect(() => {
    if (isAuthenticated) {
      refreshCart();
    } else {
      // Si l'utilisateur n'est pas connecté, essayer de migrer le panier de session
      migrateSessionCart();
    }
  }, [isAuthenticated]);

  // Fonction pour rafraîchir le panier
  const refreshCart = async (): Promise<void> => {
    try {
      dispatch({ type: 'CART_START' });
      const cart = await cartApi.getCart();
      dispatch({ type: 'CART_SUCCESS', payload: cart });
    } catch (error: any) {
      const errorMessage = error.response?.data?.error || 'Erreur lors du chargement du panier';
      dispatch({ type: 'CART_FAILURE', payload: errorMessage });
    }
  };

  // Fonction pour migrer le panier de session
  const migrateSessionCart = async (): Promise<void> => {
    try {
      await cartApi.migrateSessionCart();
      await refreshCart();
    } catch (error) {
      // Ignorer les erreurs de migration
      console.log('Aucun panier de session à migrer');
    }
  };

  // Fonction pour ajouter un produit au panier
  const addToCart = async (productId: number, variantId?: number, quantity: number = 1): Promise<void> => {
    try {
      dispatch({ type: 'CART_START' });
      
      const response = await cartApi.addToCart({
        product: productId,
        variant: variantId,
        quantity,
      });
      
      // Rafraîchir le panier après l'ajout
      await refreshCart();
      
      toast.success('Produit ajouté au panier !');
    } catch (error: any) {
      const errorMessage = error.response?.data?.error || 'Erreur lors de l\'ajout au panier';
      dispatch({ type: 'CART_FAILURE', payload: errorMessage });
      toast.error(errorMessage);
      throw error;
    }
  };

  // Fonction pour supprimer un article du panier
  const removeFromCart = async (itemId: number): Promise<void> => {
    try {
      dispatch({ type: 'CART_START' });
      
      await cartApi.removeFromCart(itemId);
      
      // Mettre à jour l'état local immédiatement
      dispatch({ type: 'CART_REMOVE_ITEM', payload: itemId });
      
      toast.success('Article supprimé du panier');
    } catch (error: any) {
      const errorMessage = error.response?.data?.error || 'Erreur lors de la suppression';
      dispatch({ type: 'CART_FAILURE', payload: errorMessage });
      toast.error(errorMessage);
      throw error;
    }
  };

  // Fonction pour mettre à jour la quantité d'un article
  const updateCartItem = async (itemId: number, quantity: number): Promise<void> => {
    try {
      if (quantity <= 0) {
        await removeFromCart(itemId);
        return;
      }
      
      dispatch({ type: 'CART_START' });
      
      await cartApi.updateCartItem(itemId, quantity);
      
      // Mettre à jour l'état local immédiatement
      dispatch({ type: 'CART_UPDATE_ITEM', payload: { itemId, quantity } });
      
      toast.success('Quantité mise à jour');
    } catch (error: any) {
      const errorMessage = error.response?.data?.error || 'Erreur lors de la mise à jour';
      dispatch({ type: 'CART_FAILURE', payload: errorMessage });
      toast.error(errorMessage);
      throw error;
    }
  };

  // Fonction pour vider le panier
  const clearCart = async (): Promise<void> => {
    try {
      dispatch({ type: 'CART_START' });
      
      await cartApi.clearCart();
      
      dispatch({ type: 'CART_CLEAR' });
      
      toast.success('Panier vidé');
    } catch (error: any) {
      const errorMessage = error.response?.data?.error || 'Erreur lors du vidage du panier';
      dispatch({ type: 'CART_FAILURE', payload: errorMessage });
      toast.error(errorMessage);
      throw error;
    }
  };

  // Fonction pour obtenir le résumé du panier
  const getCartSummary = async (): Promise<any> => {
    try {
      return await cartApi.getCartSummary();
    } catch (error: any) {
      const errorMessage = error.response?.data?.error || 'Erreur lors du chargement du résumé';
      toast.error(errorMessage);
      throw error;
    }
  };

  // Fonction pour effacer les erreurs
  const clearError = (): void => {
    dispatch({ type: 'CART_CLEAR_ERROR' });
  };

  // Valeur du contexte
  const value: CartContextType = {
    ...state,
    addToCart,
    removeFromCart,
    updateCartItem,
    clearCart,
    getCartSummary,
    refreshCart,
    clearError,
  };

  return (
    <CartContext.Provider value={value}>
      {children}
    </CartContext.Provider>
  );
};

// Hook pour vérifier si le panier est vide
export const useIsCartEmpty = (): boolean => {
  const { totalItems } = useCart();
  return totalItems === 0;
};

// Hook pour obtenir le nombre total d'articles
export const useCartItemCount = (): number => {
  const { totalItems } = useCart();
  return totalItems;
};

// Hook pour obtenir le montant total
export const useCartTotal = (): number => {
  const { totalAmount } = useCart();
  return totalAmount;
};


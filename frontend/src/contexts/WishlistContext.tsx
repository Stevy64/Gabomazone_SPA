import React, { createContext, useContext, useReducer, useEffect, ReactNode } from 'react';
import { Wishlist, WishlistItem, Product } from '../types';
import { wishlistApi } from '../services/api';
import { toast } from 'react-hot-toast';
import { useAuth } from './AuthContext';

// Types pour le contexte de la liste de souhaits
interface WishlistState {
  wishlist: Wishlist | null;
  wishlistItems: WishlistItem[];
  totalItems: number;
  isLoading: boolean;
  error: string | null;
}

interface WishlistContextType extends WishlistState {
  addToWishlist: (productId: number) => Promise<void>;
  removeFromWishlist: (productId: number) => Promise<void>;
  isInWishlist: (productId: number) => boolean;
  moveToCart: (productId: number) => Promise<void>;
  getWishlistSummary: () => Promise<any>;
  refreshWishlist: () => Promise<void>;
  clearError: () => void;
}

// Actions pour le reducer
type WishlistAction =
  | { type: 'WISHLIST_START' }
  | { type: 'WISHLIST_SUCCESS'; payload: Wishlist }
  | { type: 'WISHLIST_FAILURE'; payload: string }
  | { type: 'WISHLIST_CLEAR' }
  | { type: 'WISHLIST_CLEAR_ERROR' }
  | { type: 'WISHLIST_ADD_ITEM'; payload: WishlistItem }
  | { type: 'WISHLIST_REMOVE_ITEM'; payload: number };

// État initial
const initialState: WishlistState = {
  wishlist: null,
  wishlistItems: [],
  totalItems: 0,
  isLoading: false,
  error: null,
};

// Reducer pour gérer l'état de la liste de souhaits
const wishlistReducer = (state: WishlistState, action: WishlistAction): WishlistState => {
  switch (action.type) {
    case 'WISHLIST_START':
      return {
        ...state,
        isLoading: true,
        error: null,
      };
    case 'WISHLIST_SUCCESS':
      return {
        ...state,
        wishlist: action.payload,
        wishlistItems: action.payload.items || [],
        totalItems: action.payload.total_items || 0,
        isLoading: false,
        error: null,
      };
    case 'WISHLIST_FAILURE':
      return {
        ...state,
        isLoading: false,
        error: action.payload,
      };
    case 'WISHLIST_CLEAR':
      return {
        ...state,
        wishlist: null,
        wishlistItems: [],
        totalItems: 0,
        isLoading: false,
        error: null,
      };
    case 'WISHLIST_CLEAR_ERROR':
      return {
        ...state,
        error: null,
      };
    case 'WISHLIST_ADD_ITEM':
      return {
        ...state,
        wishlistItems: [...state.wishlistItems, action.payload],
        totalItems: state.totalItems + 1,
      };
    case 'WISHLIST_REMOVE_ITEM':
      return {
        ...state,
        wishlistItems: state.wishlistItems.filter(item => item.product.id !== action.payload),
        totalItems: Math.max(0, state.totalItems - 1),
      };
    default:
      return state;
  }
};

// Création du contexte
const WishlistContext = createContext<WishlistContextType | undefined>(undefined);

// Hook pour utiliser le contexte de la liste de souhaits
export const useWishlist = (): WishlistContextType => {
  const context = useContext(WishlistContext);
  if (!context) {
    throw new Error('useWishlist must be used within a WishlistProvider');
  }
  return context;
};

// Props pour le provider
interface WishlistProviderProps {
  children: ReactNode;
}

// Provider de la liste de souhaits
export const WishlistProvider: React.FC<WishlistProviderProps> = ({ children }) => {
  const [state, dispatch] = useReducer(wishlistReducer, initialState);
  const { isAuthenticated } = useAuth();

  // Charger la liste de souhaits au montage du composant
  useEffect(() => {
    if (isAuthenticated) {
      refreshWishlist();
    } else {
      // Si l'utilisateur n'est pas connecté, essayer de migrer la liste de souhaits de session
      migrateSessionWishlist();
    }
  }, [isAuthenticated]);

  // Fonction pour rafraîchir la liste de souhaits
  const refreshWishlist = async (): Promise<void> => {
    try {
      dispatch({ type: 'WISHLIST_START' });
      const wishlist = await wishlistApi.getWishlist();
      dispatch({ type: 'WISHLIST_SUCCESS', payload: wishlist });
    } catch (error: any) {
      const errorMessage = error.response?.data?.error || 'Erreur lors du chargement de la liste de souhaits';
      dispatch({ type: 'WISHLIST_FAILURE', payload: errorMessage });
    }
  };

  // Fonction pour migrer la liste de souhaits de session
  const migrateSessionWishlist = async (): Promise<void> => {
    try {
      await wishlistApi.migrateSessionWishlist();
      await refreshWishlist();
    } catch (error) {
      // Ignorer les erreurs de migration
      console.log('Aucune liste de souhaits de session à migrer');
    }
  };

  // Fonction pour ajouter un produit à la liste de souhaits
  const addToWishlist = async (productId: number): Promise<void> => {
    try {
      dispatch({ type: 'WISHLIST_START' });
      
      const response = await wishlistApi.addToWishlist(productId);
      
      // Rafraîchir la liste de souhaits après l'ajout
      await refreshWishlist();
      
      toast.success('Produit ajouté à la liste de souhaits !');
    } catch (error: any) {
      const errorMessage = error.response?.data?.error || 'Erreur lors de l\'ajout à la liste de souhaits';
      dispatch({ type: 'WISHLIST_FAILURE', payload: errorMessage });
      toast.error(errorMessage);
      throw error;
    }
  };

  // Fonction pour supprimer un produit de la liste de souhaits
  const removeFromWishlist = async (productId: number): Promise<void> => {
    try {
      dispatch({ type: 'WISHLIST_START' });
      
      await wishlistApi.removeFromWishlist(productId);
      
      // Mettre à jour l'état local immédiatement
      dispatch({ type: 'WISHLIST_REMOVE_ITEM', payload: productId });
      
      toast.success('Produit supprimé de la liste de souhaits');
    } catch (error: any) {
      const errorMessage = error.response?.data?.error || 'Erreur lors de la suppression';
      dispatch({ type: 'WISHLIST_FAILURE', payload: errorMessage });
      toast.error(errorMessage);
      throw error;
    }
  };

  // Fonction pour vérifier si un produit est dans la liste de souhaits
  const isInWishlist = (productId: number): boolean => {
    return state.wishlistItems.some(item => item.product.id === productId);
  };

  // Fonction pour déplacer un produit vers le panier
  const moveToCart = async (productId: number): Promise<void> => {
    try {
      dispatch({ type: 'WISHLIST_START' });
      
      const response = await wishlistApi.moveToCart(productId);
      
      // Rafraîchir la liste de souhaits après le déplacement
      await refreshWishlist();
      
      toast.success('Produit déplacé vers le panier !');
    } catch (error: any) {
      const errorMessage = error.response?.data?.error || 'Erreur lors du déplacement vers le panier';
      dispatch({ type: 'WISHLIST_FAILURE', payload: errorMessage });
      toast.error(errorMessage);
      throw error;
    }
  };

  // Fonction pour obtenir le résumé de la liste de souhaits
  const getWishlistSummary = async (): Promise<any> => {
    try {
      return await wishlistApi.getWishlistSummary();
    } catch (error: any) {
      const errorMessage = error.response?.data?.error || 'Erreur lors du chargement du résumé';
      toast.error(errorMessage);
      throw error;
    }
  };

  // Fonction pour effacer les erreurs
  const clearError = (): void => {
    dispatch({ type: 'WISHLIST_CLEAR_ERROR' });
  };

  // Valeur du contexte
  const value: WishlistContextType = {
    ...state,
    addToWishlist,
    removeFromWishlist,
    isInWishlist,
    moveToCart,
    getWishlistSummary,
    refreshWishlist,
    clearError,
  };

  return (
    <WishlistContext.Provider value={value}>
      {children}
    </WishlistContext.Provider>
  );
};

// Hook pour vérifier si la liste de souhaits est vide
export const useIsWishlistEmpty = (): boolean => {
  const { totalItems } = useWishlist();
  return totalItems === 0;
};

// Hook pour obtenir le nombre total d'articles
export const useWishlistItemCount = (): number => {
  const { totalItems } = useWishlist();
  return totalItems;
};

// Hook pour vérifier si un produit est dans la liste de souhaits
export const useIsProductInWishlist = (productId: number): boolean => {
  const { isInWishlist } = useWishlist();
  return isInWishlist(productId);
};


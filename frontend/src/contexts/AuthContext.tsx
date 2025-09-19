import React, { createContext, useContext, useReducer, useEffect, ReactNode } from 'react';
import { User, LoginForm, RegisterForm } from '../types';
import { authApi } from '../services/api';
import { toast } from 'react-hot-toast';

// Types pour le contexte d'authentification
interface AuthState {
  user: User | null;
  isAuthenticated: boolean;
  isLoading: boolean;
  error: string | null;
}

interface AuthContextType extends AuthState {
  login: (credentials: LoginForm) => Promise<void>;
  register: (data: RegisterForm) => Promise<void>;
  logout: () => Promise<void>;
  updateProfile: (data: Partial<User>) => Promise<void>;
  clearError: () => void;
}

// Actions pour le reducer
type AuthAction =
  | { type: 'AUTH_START' }
  | { type: 'AUTH_SUCCESS'; payload: User }
  | { type: 'AUTH_FAILURE'; payload: string }
  | { type: 'AUTH_LOGOUT' }
  | { type: 'AUTH_CLEAR_ERROR' }
  | { type: 'AUTH_UPDATE_PROFILE'; payload: User };

// État initial
const initialState: AuthState = {
  user: null,
  isAuthenticated: false,
  isLoading: true,
  error: null,
};

// Reducer pour gérer l'état d'authentification
const authReducer = (state: AuthState, action: AuthAction): AuthState => {
  switch (action.type) {
    case 'AUTH_START':
      return {
        ...state,
        isLoading: true,
        error: null,
      };
    case 'AUTH_SUCCESS':
      return {
        ...state,
        user: action.payload,
        isAuthenticated: true,
        isLoading: false,
        error: null,
      };
    case 'AUTH_FAILURE':
      return {
        ...state,
        user: null,
        isAuthenticated: false,
        isLoading: false,
        error: action.payload,
      };
    case 'AUTH_LOGOUT':
      return {
        ...state,
        user: null,
        isAuthenticated: false,
        isLoading: false,
        error: null,
      };
    case 'AUTH_CLEAR_ERROR':
      return {
        ...state,
        error: null,
      };
    case 'AUTH_UPDATE_PROFILE':
      return {
        ...state,
        user: action.payload,
        error: null,
      };
    default:
      return state;
  }
};

// Création du contexte
const AuthContext = createContext<AuthContextType | undefined>(undefined);

// Hook pour utiliser le contexte d'authentification
export const useAuth = (): AuthContextType => {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
};

// Props pour le provider
interface AuthProviderProps {
  children: ReactNode;
}

// Provider d'authentification
export const AuthProvider: React.FC<AuthProviderProps> = ({ children }) => {
  const [state, dispatch] = useReducer(authReducer, initialState);

  // Vérifier l'authentification au chargement de l'application
  useEffect(() => {
    const checkAuth = async () => {
      const token = localStorage.getItem('access_token');
      const userData = localStorage.getItem('user');

      if (token && userData) {
        try {
          // Vérifier si le token est valide en récupérant le profil
          const user = await authApi.getProfile();
          dispatch({ type: 'AUTH_SUCCESS', payload: user });
        } catch (error) {
          // Token invalide, nettoyer le localStorage
          localStorage.removeItem('access_token');
          localStorage.removeItem('refresh_token');
          localStorage.removeItem('user');
          dispatch({ type: 'AUTH_LOGOUT' });
        }
      } else {
        dispatch({ type: 'AUTH_LOGOUT' });
      }
    };

    checkAuth();
  }, []);

  // Fonction de connexion
  const login = async (credentials: LoginForm): Promise<void> => {
    try {
      dispatch({ type: 'AUTH_START' });
      
      const response = await authApi.login(credentials);
      
      if (response.user) {
        dispatch({ type: 'AUTH_SUCCESS', payload: response.user });
        toast.success('Connexion réussie !');
      } else {
        throw new Error('Réponse de connexion invalide');
      }
    } catch (error: any) {
      const errorMessage = error.response?.data?.error || 'Erreur de connexion';
      dispatch({ type: 'AUTH_FAILURE', payload: errorMessage });
      toast.error(errorMessage);
      throw error;
    }
  };

  // Fonction d'inscription
  const register = async (data: RegisterForm): Promise<void> => {
    try {
      dispatch({ type: 'AUTH_START' });
      
      const response = await authApi.register(data);
      
      if (response.user) {
        dispatch({ type: 'AUTH_SUCCESS', payload: response.user });
        toast.success('Inscription réussie ! Bienvenue sur Gabomazone !');
      } else {
        throw new Error('Réponse d\'inscription invalide');
      }
    } catch (error: any) {
      const errorMessage = error.response?.data?.error || 'Erreur d\'inscription';
      dispatch({ type: 'AUTH_FAILURE', payload: errorMessage });
      toast.error(errorMessage);
      throw error;
    }
  };

  // Fonction de déconnexion
  const logout = async (): Promise<void> => {
    try {
      await authApi.logout();
      dispatch({ type: 'AUTH_LOGOUT' });
      toast.success('Déconnexion réussie');
    } catch (error) {
      console.error('Erreur lors de la déconnexion:', error);
      // Déconnecter quand même l'utilisateur localement
      dispatch({ type: 'AUTH_LOGOUT' });
    }
  };

  // Fonction de mise à jour du profil
  const updateProfile = async (data: Partial<User>): Promise<void> => {
    try {
      const updatedUser = await authApi.updateProfile(data);
      dispatch({ type: 'AUTH_UPDATE_PROFILE', payload: updatedUser });
      toast.success('Profil mis à jour avec succès');
    } catch (error: any) {
      const errorMessage = error.response?.data?.error || 'Erreur lors de la mise à jour du profil';
      toast.error(errorMessage);
      throw error;
    }
  };

  // Fonction pour effacer les erreurs
  const clearError = (): void => {
    dispatch({ type: 'AUTH_CLEAR_ERROR' });
  };

  // Valeur du contexte
  const value: AuthContextType = {
    ...state,
    login,
    register,
    logout,
    updateProfile,
    clearError,
  };

  return (
    <AuthContext.Provider value={value}>
      {children}
    </AuthContext.Provider>
  );
};

// Hook pour vérifier si l'utilisateur est authentifié
export const useIsAuthenticated = (): boolean => {
  const { isAuthenticated } = useAuth();
  return isAuthenticated;
};

// Hook pour obtenir l'utilisateur actuel
export const useCurrentUser = (): User | null => {
  const { user } = useAuth();
  return user;
};

// Hook pour vérifier le type d'utilisateur
export const useUserType = (): string | null => {
  const { user } = useAuth();
  return user?.user_type || null;
};

// Hook pour vérifier si l'utilisateur est un vendeur
export const useIsSeller = (): boolean => {
  const { user } = useAuth();
  return user?.user_type === 'seller';
};

// Hook pour vérifier si l'utilisateur est un admin
export const useIsAdmin = (): boolean => {
  const { user } = useAuth();
  return user?.user_type === 'admin';
};

// Hook pour vérifier si l'utilisateur est un client
export const useIsCustomer = (): boolean => {
  const { user } = useAuth();
  return user?.user_type === 'customer';
};


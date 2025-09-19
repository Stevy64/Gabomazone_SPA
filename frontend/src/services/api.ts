import axios, { AxiosInstance, AxiosRequestConfig, AxiosResponse } from 'axios';
import { toast } from 'react-hot-toast';

// Configuration de base de l'API
const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000/api';

// Création de l'instance axios
const api: AxiosInstance = axios.create({
  baseURL: API_BASE_URL,
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Intercepteur pour les requêtes
api.interceptors.request.use(
  (config) => {
    // Ajouter le token d'authentification si disponible
    const token = localStorage.getItem('access_token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    
    // Ajouter la clé de session pour les utilisateurs non connectés
    const sessionKey = localStorage.getItem('session_key');
    if (sessionKey) {
      config.headers['X-Session-Key'] = sessionKey;
    }
    
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Intercepteur pour les réponses
api.interceptors.response.use(
  (response: AxiosResponse) => {
    return response;
  },
  async (error) => {
    const originalRequest = error.config;
    
    // Gérer les erreurs 401 (non autorisé)
    if (error.response?.status === 401 && !originalRequest._retry) {
      originalRequest._retry = true;
      
      // Essayer de rafraîchir le token
      const refreshToken = localStorage.getItem('refresh_token');
      if (refreshToken) {
        try {
          const response = await axios.post(`${API_BASE_URL}/auth/token/refresh/`, {
            refresh: refreshToken,
          });
          
          const { access } = response.data;
          localStorage.setItem('access_token', access);
          
          // Retry la requête originale
          originalRequest.headers.Authorization = `Bearer ${access}`;
          return api(originalRequest);
        } catch (refreshError) {
          // Le refresh token est invalide, déconnecter l'utilisateur
          localStorage.removeItem('access_token');
          localStorage.removeItem('refresh_token');
          localStorage.removeItem('user');
          window.location.href = '/login';
          return Promise.reject(refreshError);
        }
      } else {
        // Pas de refresh token, rediriger vers la page de connexion
        window.location.href = '/login';
      }
    }
    
    // Gérer les erreurs 403 (accès refusé)
    if (error.response?.status === 403) {
      toast.error('Accès refusé. Vous n\'avez pas les permissions nécessaires.');
    }
    
    // Gérer les erreurs 404 (non trouvé)
    if (error.response?.status === 404) {
      toast.error('Ressource non trouvée.');
    }
    
    // Gérer les erreurs 500 (erreur serveur)
    if (error.response?.status >= 500) {
      toast.error('Erreur serveur. Veuillez réessayer plus tard.');
    }
    
    // Gérer les erreurs de réseau
    if (!error.response) {
      toast.error('Erreur de connexion. Vérifiez votre connexion internet.');
    }
    
    return Promise.reject(error);
  }
);

// Types pour les réponses API
export interface ApiResponse<T = any> {
  data: T;
  message?: string;
  status: number;
}

export interface PaginatedResponse<T = any> {
  count: number;
  next?: string;
  previous?: string;
  results: T[];
}

export interface ErrorResponse {
  error: string;
  details?: Record<string, string[]>;
  status: number;
}

// Fonctions utilitaires pour les requêtes
export const apiRequest = {
  // GET
  get: async <T = any>(url: string, config?: AxiosRequestConfig): Promise<T> => {
    const response = await api.get<T>(url, config);
    return response.data;
  },
  
  // POST
  post: async <T = any>(url: string, data?: any, config?: AxiosRequestConfig): Promise<T> => {
    const response = await api.post<T>(url, data, config);
    return response.data;
  },
  
  // PUT
  put: async <T = any>(url: string, data?: any, config?: AxiosRequestConfig): Promise<T> => {
    const response = await api.put<T>(url, data, config);
    return response.data;
  },
  
  // PATCH
  patch: async <T = any>(url: string, data?: any, config?: AxiosRequestConfig): Promise<T> => {
    const response = await api.patch<T>(url, data, config);
    return response.data;
  },
  
  // DELETE
  delete: async <T = any>(url: string, config?: AxiosRequestConfig): Promise<T> => {
    const response = await api.delete<T>(url, config);
    return response.data;
  },
};

// Fonctions spécifiques pour l'authentification
export const authApi = {
  // Connexion
  login: async (credentials: { username: string; password: string }) => {
    const response = await apiRequest.post('/auth/login/', credentials);
    
    // Sauvegarder les tokens
    if (response.access && response.refresh) {
      localStorage.setItem('access_token', response.access);
      localStorage.setItem('refresh_token', response.refresh);
    }
    
    // Sauvegarder les informations utilisateur
    if (response.user) {
      localStorage.setItem('user', JSON.stringify(response.user));
    }
    
    return response;
  },
  
  // Inscription
  register: async (userData: any) => {
    const response = await apiRequest.post('/auth/register/', userData);
    
    // Sauvegarder les tokens si l'inscription est réussie
    if (response.access && response.refresh) {
      localStorage.setItem('access_token', response.access);
      localStorage.setItem('refresh_token', response.refresh);
    }
    
    // Sauvegarder les informations utilisateur
    if (response.user) {
      localStorage.setItem('user', JSON.stringify(response.user));
    }
    
    return response;
  },
  
  // Déconnexion
  logout: async () => {
    const refreshToken = localStorage.getItem('refresh_token');
    if (refreshToken) {
      try {
        await apiRequest.post('/auth/logout/', { refresh: refreshToken });
      } catch (error) {
        console.error('Erreur lors de la déconnexion:', error);
      }
    }
    
    // Supprimer les tokens et les données utilisateur
    localStorage.removeItem('access_token');
    localStorage.removeItem('refresh_token');
    localStorage.removeItem('user');
    localStorage.removeItem('session_key');
  },
  
  // Rafraîchir le token
  refreshToken: async () => {
    const refreshToken = localStorage.getItem('refresh_token');
    if (!refreshToken) {
      throw new Error('No refresh token available');
    }
    
    const response = await apiRequest.post('/auth/token/refresh/', {
      refresh: refreshToken,
    });
    
    if (response.access) {
      localStorage.setItem('access_token', response.access);
    }
    
    return response;
  },
  
  // Obtenir le profil utilisateur
  getProfile: async () => {
    return apiRequest.get('/auth/profile/');
  },
  
  // Mettre à jour le profil
  updateProfile: async (data: any) => {
    return apiRequest.put('/auth/profile/', data);
  },
  
  // Changer le mot de passe
  changePassword: async (data: { old_password: string; new_password: string; new_password_confirm: string }) => {
    return apiRequest.post('/auth/change-password/', data);
  },
};

// Fonctions pour les produits
export const productsApi = {
  // Liste des produits
  getProducts: async (params?: any) => {
    return apiRequest.get('/products/', { params });
  },
  
  // Détail d'un produit
  getProduct: async (slug: string) => {
    return apiRequest.get(`/products/${slug}/`);
  },
  
  // Recherche de produits
  searchProducts: async (query: any) => {
    return apiRequest.get('/products/search/', { params: query });
  },
  
  // Produits vedettes
  getFeaturedProducts: async () => {
    return apiRequest.get('/products/featured/');
  },
  
  // Produits similaires
  getRelatedProducts: async (productId: number) => {
    return apiRequest.get(`/products/${productId}/related/`);
  },
  
  // Statistiques d'un produit
  getProductStats: async (productId: number) => {
    return apiRequest.get(`/products/${productId}/stats/`);
  },
  
  // Catégories
  getCategories: async () => {
    return apiRequest.get('/products/categories/');
  },
  
  // Marques
  getBrands: async () => {
    return apiRequest.get('/products/brands/');
  },
  
  // Avis sur un produit
  getProductReviews: async (productId: number) => {
    return apiRequest.get(`/products/${productId}/reviews/`);
  },
  
  // Créer un avis
  createProductReview: async (productId: number, data: any) => {
    return apiRequest.post(`/products/${productId}/reviews/`, data);
  },
};

// Fonctions pour le panier
export const cartApi = {
  // Obtenir le panier
  getCart: async () => {
    return apiRequest.get('/cart/');
  },
  
  // Ajouter au panier
  addToCart: async (data: { product: number; variant?: number; quantity: number }) => {
    return apiRequest.post('/cart/add/', data);
  },
  
  // Mettre à jour un article du panier
  updateCartItem: async (itemId: number, quantity: number) => {
    return apiRequest.post(`/cart/items/${itemId}/update/`, { quantity });
  },
  
  // Supprimer un article du panier
  removeFromCart: async (itemId: number) => {
    return apiRequest.delete(`/cart/items/${itemId}/remove/`);
  },
  
  // Vider le panier
  clearCart: async () => {
    return apiRequest.delete('/cart/clear/');
  },
  
  // Résumé du panier
  getCartSummary: async () => {
    return apiRequest.get('/cart/summary/');
  },
  
  // Panier de session (utilisateurs non connectés)
  getSessionCart: async () => {
    return apiRequest.get('/cart/session/');
  },
  
  addToSessionCart: async (data: { product: number; variant?: number; quantity: number }) => {
    return apiRequest.post('/cart/session/add/', data);
  },
  
  migrateSessionCart: async () => {
    return apiRequest.post('/cart/migrate/');
  },
};

// Fonctions pour la liste de souhaits
export const wishlistApi = {
  // Obtenir la liste de souhaits
  getWishlist: async () => {
    return apiRequest.get('/wishlist/');
  },
  
  // Ajouter à la liste de souhaits
  addToWishlist: async (productId: number) => {
    return apiRequest.post('/wishlist/add/', { product: productId });
  },
  
  // Supprimer de la liste de souhaits
  removeFromWishlist: async (productId: number) => {
    return apiRequest.delete(`/wishlist/remove/${productId}/`);
  },
  
  // Vérifier si un produit est dans la liste de souhaits
  isInWishlist: async (productId: number) => {
    return apiRequest.get(`/wishlist/check/${productId}/`);
  },
  
  // Déplacer vers le panier
  moveToCart: async (productId: number) => {
    return apiRequest.post(`/wishlist/move-to-cart/${productId}/`);
  },
  
  // Résumé de la liste de souhaits
  getWishlistSummary: async () => {
    return apiRequest.get('/wishlist/summary/');
  },
  
  // Liste de souhaits de session
  getSessionWishlist: async () => {
    return apiRequest.get('/wishlist/session/');
  },
  
  addToSessionWishlist: async (productId: number) => {
    return apiRequest.post('/wishlist/session/add/', { product: productId });
  },
  
  migrateSessionWishlist: async () => {
    return apiRequest.post('/wishlist/migrate/');
  },
};

// Fonctions pour les commandes
export const ordersApi = {
  // Liste des commandes
  getOrders: async (params?: any) => {
    return apiRequest.get('/orders/', { params });
  },
  
  // Détail d'une commande
  getOrder: async (orderId: number) => {
    return apiRequest.get(`/orders/${orderId}/`);
  },
  
  // Créer une commande
  createOrder: async (data: any) => {
    return apiRequest.post('/orders/', data);
  },
  
  // Annuler une commande
  cancelOrder: async (orderId: number) => {
    return apiRequest.post(`/orders/${orderId}/cancel/`);
  },
  
  // Suivi d'une commande
  trackOrder: async (orderNumber: string) => {
    return apiRequest.get(`/orders/tracking/${orderNumber}/`);
  },
  
  // Statistiques des commandes
  getOrderStats: async () => {
    return apiRequest.get('/orders/stats/');
  },
  
  // Commandes récentes
  getRecentOrders: async (limit?: number) => {
    return apiRequest.get('/orders/recent/', { params: { limit } });
  },
  
  // Valider un coupon
  validateCoupon: async (code: string, orderAmount: number) => {
    return apiRequest.post('/orders/coupons/validate/', { code, order_amount: orderAmount });
  },
};

// Fonctions utilitaires
export const utilsApi = {
  // Upload d'image
  uploadImage: async (file: File) => {
    const formData = new FormData();
    formData.append('image', file);
    
    return apiRequest.post('/utils/upload-image/', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
  },
  
  // Obtenir les statistiques générales
  getStats: async () => {
    return apiRequest.get('/stats/');
  },
};

export default api;


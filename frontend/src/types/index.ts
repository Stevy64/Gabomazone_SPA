// Types de base pour l'application Gabomazone

export interface User {
  id: number;
  username: string;
  email: string;
  first_name: string;
  last_name: string;
  phone_number?: string;
  user_type: 'customer' | 'seller' | 'admin';
  profile_picture?: string;
  date_of_birth?: string;
  is_verified: boolean;
  is_active: boolean;
  date_joined: string;
  last_login?: string;
}

export interface CustomerProfile {
  id: number;
  user: number;
  address: string;
  city: string;
  postal_code: string;
  country: string;
  preferred_language: 'fr' | 'en' | 'es';
  newsletter_subscription: boolean;
  created_at: string;
  updated_at: string;
}

export interface SellerProfile {
  id: number;
  user: number;
  business_name: string;
  business_description: string;
  business_address: string;
  business_city: string;
  business_postal_code: string;
  business_country: string;
  tax_id?: string;
  business_phone?: string;
  business_email?: string;
  website?: string;
  is_approved: boolean;
  commission_rate: number;
  created_at: string;
  updated_at: string;
}

export interface Address {
  id: number;
  user: number;
  title: string;
  first_name: string;
  last_name: string;
  address_line_1: string;
  address_line_2?: string;
  city: string;
  postal_code: string;
  country: string;
  phone_number?: string;
  is_default: boolean;
  created_at: string;
  updated_at: string;
}

export interface Category {
  id: number;
  name: string;
  slug: string;
  description: string;
  image?: string;
  parent?: number;
  is_active: boolean;
  children?: Category[];
  products_count: number;
  created_at: string;
  updated_at: string;
}

export interface Brand {
  id: number;
  name: string;
  slug: string;
  description: string;
  logo?: string;
  website?: string;
  is_active: boolean;
  products_count: number;
  created_at: string;
  updated_at: string;
}

export interface ProductImage {
  id: number;
  product: number;
  image: string;
  alt_text: string;
  is_primary: boolean;
  sort_order: number;
  created_at: string;
}

export interface ProductVariant {
  id: number;
  product: number;
  name: string;
  sku: string;
  price: number;
  stock_quantity: number;
  attributes: Record<string, any>;
  is_active: boolean;
  created_at: string;
  updated_at: string;
}

export interface ProductReview {
  id: number;
  product: number;
  user: number;
  user_name: string;
  user_username: string;
  rating: 1 | 2 | 3 | 4 | 5;
  title: string;
  comment: string;
  is_verified_purchase: boolean;
  is_approved: boolean;
  created_at: string;
  updated_at: string;
}

export interface ProductSummary {
  id: number;
  name: string;
  slug: string;
  price: number;
  compare_price?: number;
  primary_image?: string;
  discount_percentage: number;
  is_in_stock: boolean;
  average_rating: number;
  reviews_count: number;
  seller_name: string;
}

export interface Product {
  id: number;
  name: string;
  slug: string;
  description: string;
  short_description: string;
  category: number;
  category_name: string;
  brand?: number;
  brand_name?: string;
  seller: number;
  seller_name: string;
  sku: string;
  price: number;
  compare_price?: number;
  cost_price?: number;
  stock_quantity: number;
  min_stock_level: number;
  weight?: number;
  dimensions?: string;
  status: 'draft' | 'active' | 'inactive' | 'out_of_stock';
  is_featured: boolean;
  is_digital: boolean;
  meta_title?: string;
  meta_description?: string;
  primary_image?: string;
  discount_percentage: number;
  is_in_stock: boolean;
  average_rating: number;
  reviews_count: number;
  images?: ProductImage[];
  variants?: ProductVariant[];
  reviews?: ProductReview[];
  created_at: string;
  updated_at: string;
}

export interface CartItem {
  id: number;
  cart: number;
  user: number;
  product: Product;
  variant?: ProductVariant;
  quantity: number;
  unit_price: number;
  total_price: number;
  created_at: string;
  updated_at: string;
}

export interface Cart {
  id: number;
  user: number;
  total_items: number;
  total_amount: number;
  is_empty: boolean;
  items: CartItem[];
  created_at: string;
  updated_at: string;
}

export interface WishlistItem {
  id: number;
  wishlist: number;
  user: number;
  product: Product;
  created_at: string;
}

export interface Wishlist {
  id: number;
  user: number;
  total_items: number;
  is_empty: boolean;
  items: WishlistItem[];
  created_at: string;
  updated_at: string;
}

export interface OrderItem {
  id: number;
  order: number;
  product: number;
  variant?: number;
  quantity: number;
  unit_price: number;
  total_price: number;
  product_name: string;
  product_sku: string;
  created_at: string;
}

export interface Order {
  id: number;
  order_number: string;
  user: number;
  status: 'pending' | 'confirmed' | 'processing' | 'shipped' | 'delivered' | 'cancelled' | 'refunded';
  payment_status: 'pending' | 'paid' | 'failed' | 'refunded' | 'partially_refunded';
  billing_address: Address;
  shipping_address: Address;
  subtotal: number;
  tax_amount: number;
  shipping_cost: number;
  discount_amount: number;
  total_amount: number;
  payment_method: 'credit_card' | 'debit_card' | 'paypal' | 'bank_transfer' | 'cash_on_delivery' | 'mobile_money';
  payment_reference?: string;
  payment_date?: string;
  tracking_number?: string;
  shipping_company?: string;
  estimated_delivery?: string;
  delivered_at?: string;
  notes?: string;
  customer_notes?: string;
  ip_address?: string;
  user_agent?: string;
  items: OrderItem[];
  status_display: string;
  payment_status_display: string;
  payment_method_display: string;
  can_be_cancelled: boolean;
  can_be_refunded: boolean;
  is_paid: boolean;
  created_at: string;
  updated_at: string;
}

export interface Coupon {
  id: number;
  code: string;
  description: string;
  coupon_type: 'percentage' | 'fixed';
  value: number;
  minimum_amount?: number;
  maximum_discount?: number;
  usage_limit?: number;
  used_count: number;
  is_active: boolean;
  valid_from: string;
  valid_until: string;
  is_valid: boolean;
  created_at: string;
  updated_at: string;
}

// Types pour les formulaires
export interface LoginForm {
  username: string;
  password: string;
}

export interface RegisterForm {
  username: string;
  email: string;
  password: string;
  password_confirm: string;
  first_name: string;
  last_name: string;
  phone_number?: string;
  user_type: 'customer' | 'seller';
}

export interface ProductSearchForm {
  query?: string;
  category?: string;
  brand?: string;
  min_price?: number;
  max_price?: number;
  in_stock?: boolean;
  featured?: boolean;
  rating?: number;
  sort_by?: 'name' | 'price' | 'created_at' | 'rating';
  sort_order?: 'asc' | 'desc';
}

export interface OrderCreateForm {
  billing_address_id: number;
  shipping_address_id: number;
  payment_method: string;
  customer_notes?: string;
  coupon_code?: string;
  items: Array<{
    product: number;
    variant?: number;
    quantity: number;
  }>;
}

// Types pour les réponses API
export interface ApiResponse<T> {
  data: T;
  message?: string;
  status: number;
}

export interface PaginatedResponse<T> {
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

// Types pour les contextes
export interface AuthContextType {
  user: User | null;
  isAuthenticated: boolean;
  isLoading: boolean;
  login: (credentials: LoginForm) => Promise<void>;
  register: (data: RegisterForm) => Promise<void>;
  logout: () => void;
  updateProfile: (data: Partial<User>) => Promise<void>;
}

export interface CartContextType {
  cart: Cart | null;
  cartItems: CartItem[];
  totalItems: number;
  totalAmount: number;
  isLoading: boolean;
  addToCart: (productId: number, variantId?: number, quantity?: number) => Promise<void>;
  removeFromCart: (itemId: number) => Promise<void>;
  updateCartItem: (itemId: number, quantity: number) => Promise<void>;
  clearCart: () => Promise<void>;
  getCartSummary: () => Promise<any>;
}

export interface WishlistContextType {
  wishlist: Wishlist | null;
  wishlistItems: WishlistItem[];
  totalItems: number;
  isLoading: boolean;
  addToWishlist: (productId: number) => Promise<void>;
  removeFromWishlist: (productId: number) => Promise<void>;
  isInWishlist: (productId: number) => boolean;
  moveToCart: (productId: number) => Promise<void>;
}

// Types pour les composants
export interface ProductCardProps {
  product: Product;
  onAddToCart?: (productId: number) => void;
  onAddToWishlist?: (productId: number) => void;
  onRemoveFromWishlist?: (productId: number) => void;
  isInWishlist?: boolean;
  className?: string;
}

export interface SearchFiltersProps {
  filters: ProductSearchForm;
  onFiltersChange: (filters: ProductSearchForm) => void;
  onReset: () => void;
  categories: Category[];
  brands: Brand[];
}

export interface PaginationProps {
  currentPage: number;
  totalPages: number;
  onPageChange: (page: number) => void;
  className?: string;
}

// Types pour les hooks
export interface UseApiOptions {
  enabled?: boolean;
  refetchOnWindowFocus?: boolean;
  retry?: number;
  onSuccess?: (data: any) => void;
  onError?: (error: any) => void;
}

// Types pour les notifications
export interface Notification {
  id: string;
  type: 'success' | 'error' | 'warning' | 'info';
  title: string;
  message: string;
  duration?: number;
  action?: {
    label: string;
    onClick: () => void;
  };
}

// Types pour les statistiques
export interface DashboardStats {
  total_orders: number;
  pending_orders: number;
  completed_orders: number;
  cancelled_orders: number;
  total_revenue: number;
  average_order_value: number;
  last_30_days: {
    orders: number;
    revenue: number;
  };
}

// Types pour les filtres
export interface FilterOption {
  value: string | number;
  label: string;
  count?: number;
}

export interface FilterGroup {
  name: string;
  key: string;
  options: FilterOption[];
  type: 'checkbox' | 'radio' | 'range' | 'select';
}

// Types pour les modales
export interface ModalProps {
  isOpen: boolean;
  onClose: () => void;
  title?: string;
  children: React.ReactNode;
  size?: 'sm' | 'md' | 'lg' | 'xl';
  className?: string;
}

// Types pour les toasts
export interface ToastProps {
  id: string;
  type: 'success' | 'error' | 'warning' | 'info';
  title: string;
  message: string;
  duration?: number;
  onClose: () => void;
}


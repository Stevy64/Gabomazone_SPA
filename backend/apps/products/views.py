from rest_framework import generics, status, permissions, filters
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Q, Avg, Count
from django.shortcuts import get_object_or_404

from .models import (
    Category, Brand, Product, ProductImage, ProductVariant,
    ProductReview, ProductAttribute, ProductAttributeValue
)
from .serializers import (
    CategorySerializer, BrandSerializer, ProductListSerializer,
    ProductDetailSerializer, ProductCreateUpdateSerializer,
    ProductReviewSerializer, ProductSearchSerializer,
    ProductAttributeSerializer, ProductAttributeValueSerializer
)


class CategoryListView(generics.ListAPIView):
    """
    Liste des catégories avec leurs sous-catégories
    """
    queryset = Category.objects.filter(is_active=True, parent__isnull=True)
    serializer_class = CategorySerializer
    permission_classes = [permissions.AllowAny]


class CategoryDetailView(generics.RetrieveAPIView):
    """
    Détail d'une catégorie avec ses produits
    """
    queryset = Category.objects.filter(is_active=True)
    serializer_class = CategorySerializer
    permission_classes = [permissions.AllowAny]
    lookup_field = 'slug'


class BrandListView(generics.ListAPIView):
    """
    Liste des marques
    """
    queryset = Brand.objects.filter(is_active=True)
    serializer_class = BrandSerializer
    permission_classes = [permissions.AllowAny]


class ProductListView(generics.ListAPIView):
    """
    Liste des produits avec filtres et recherche
    """
    serializer_class = ProductListSerializer
    permission_classes = [permissions.AllowAny]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['category', 'brand', 'seller', 'status', 'is_featured']
    search_fields = ['name', 'description', 'short_description', 'sku']
    ordering_fields = ['name', 'price', 'created_at', 'rating']
    ordering = ['-created_at']
    
    def get_queryset(self):
        """
        Filtre les produits selon les paramètres de recherche
        """
        queryset = Product.objects.filter(status='active').select_related(
            'category', 'brand', 'seller'
        ).prefetch_related('images', 'reviews')
        
        # Filtres personnalisés
        category_slug = self.request.query_params.get('category_slug')
        brand_slug = self.request.query_params.get('brand_slug')
        min_price = self.request.query_params.get('min_price')
        max_price = self.request.query_params.get('max_price')
        in_stock = self.request.query_params.get('in_stock')
        featured = self.request.query_params.get('featured')
        rating = self.request.query_params.get('rating')
        
        if category_slug:
            queryset = queryset.filter(category__slug=category_slug)
        
        if brand_slug:
            queryset = queryset.filter(brand__slug=brand_slug)
        
        if min_price:
            queryset = queryset.filter(price__gte=min_price)
        
        if max_price:
            queryset = queryset.filter(price__lte=max_price)
        
        if in_stock == 'true':
            queryset = queryset.filter(stock_quantity__gt=0)
        
        if featured == 'true':
            queryset = queryset.filter(is_featured=True)
        
        if rating:
            # Filtrer par note moyenne
            queryset = queryset.annotate(
                avg_rating=Avg('reviews__rating', filter=Q(reviews__is_approved=True))
            ).filter(avg_rating__gte=rating)
        
        return queryset


class ProductDetailView(generics.RetrieveAPIView):
    """
    Détail d'un produit avec toutes ses informations
    """
    queryset = Product.objects.filter(status='active').select_related(
        'category', 'brand', 'seller'
    ).prefetch_related('images', 'variants', 'reviews__user')
    serializer_class = ProductDetailSerializer
    permission_classes = [permissions.AllowAny]
    lookup_field = 'slug'


class ProductCreateView(generics.CreateAPIView):
    """
    Création d'un nouveau produit (vendeurs uniquement)
    """
    serializer_class = ProductCreateUpdateSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def perform_create(self, serializer):
        # Vérifier que l'utilisateur est un vendeur
        if not hasattr(self.request.user, 'seller_profile'):
            return Response(
                {'error': 'Seuls les vendeurs peuvent créer des produits'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        serializer.save(seller=self.request.user)


class ProductUpdateView(generics.UpdateAPIView):
    """
    Mise à jour d'un produit (propriétaire ou admin uniquement)
    """
    serializer_class = ProductCreateUpdateSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        # Les vendeurs ne peuvent modifier que leurs propres produits
        if self.request.user.user_type == 'seller':
            return Product.objects.filter(seller=self.request.user)
        # Les admins peuvent modifier tous les produits
        elif self.request.user.user_type == 'admin':
            return Product.objects.all()
        else:
            return Product.objects.none()


class ProductDeleteView(generics.DestroyAPIView):
    """
    Suppression d'un produit (propriétaire ou admin uniquement)
    """
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        # Les vendeurs ne peuvent supprimer que leurs propres produits
        if self.request.user.user_type == 'seller':
            return Product.objects.filter(seller=self.request.user)
        # Les admins peuvent supprimer tous les produits
        elif self.request.user.user_type == 'admin':
            return Product.objects.all()
        else:
            return Product.objects.none()


class ProductReviewListCreateView(generics.ListCreateAPIView):
    """
    Liste et création d'avis sur un produit
    """
    serializer_class = ProductReviewSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        product_id = self.kwargs['product_id']
        return ProductReview.objects.filter(
            product_id=product_id,
            is_approved=True
        ).select_related('user')
    
    def perform_create(self, serializer):
        product = get_object_or_404(Product, id=self.kwargs['product_id'])
        serializer.save(product=product, user=self.request.user)


class ProductReviewDetailView(generics.RetrieveUpdateDestroyAPIView):
    """
    Détail, mise à jour et suppression d'un avis
    """
    serializer_class = ProductReviewSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        # Les utilisateurs ne peuvent modifier que leurs propres avis
        return ProductReview.objects.filter(user=self.request.user)


@api_view(['GET'])
@permission_classes([permissions.AllowAny])
@extend_schema(
    responses={200: ProductSerializer(many=True)},
    summary="Recherche de produits",
    description="Recherche avancée de produits avec filtres multiples"
)
def product_search(request):
    """
    Recherche avancée de produits avec filtres multiples
    """
    serializer = ProductSearchSerializer(data=request.query_params)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    data = serializer.validated_data
    queryset = Product.objects.filter(status='active').select_related(
        'category', 'brand', 'seller'
    ).prefetch_related('images', 'reviews')
    
    # Recherche textuelle
    if data.get('query'):
        query = data['query']
        queryset = queryset.filter(
            Q(name__icontains=query) |
            Q(description__icontains=query) |
            Q(short_description__icontains=query) |
            Q(sku__icontains=query)
        )
    
    # Filtres
    if data.get('category'):
        queryset = queryset.filter(category__name__icontains=data['category'])
    
    if data.get('brand'):
        queryset = queryset.filter(brand__name__icontains=data['brand'])
    
    if data.get('min_price'):
        queryset = queryset.filter(price__gte=data['min_price'])
    
    if data.get('max_price'):
        queryset = queryset.filter(price__lte=data['max_price'])
    
    if data.get('in_stock'):
        queryset = queryset.filter(stock_quantity__gt=0)
    
    if data.get('featured'):
        queryset = queryset.filter(is_featured=True)
    
    if data.get('rating'):
        queryset = queryset.annotate(
            avg_rating=Avg('reviews__rating', filter=Q(reviews__is_approved=True))
        ).filter(avg_rating__gte=data['rating'])
    
    # Tri
    sort_by = data.get('sort_by', 'created_at')
    sort_order = data.get('sort_order', 'desc')
    
    if sort_order == 'desc':
        sort_by = f'-{sort_by}'
    
    queryset = queryset.order_by(sort_by)
    
    # Pagination
    page_size = 20
    page = int(request.query_params.get('page', 1))
    start = (page - 1) * page_size
    end = start + page_size
    
    products = queryset[start:end]
    serializer = ProductListSerializer(products, many=True, context={'request': request})
    
    return Response({
        'products': serializer.data,
        'total_count': queryset.count(),
        'page': page,
        'page_size': page_size,
        'has_next': end < queryset.count(),
        'has_previous': page > 1
    })


@api_view(['GET'])
@permission_classes([permissions.AllowAny])
@extend_schema(
    responses={200: ProductSerializer(many=True)},
    summary="Produits vedettes",
    description="Produits vedettes pour la page d'accueil"
)
def featured_products(request):
    """
    Produits vedettes pour la page d'accueil
    """
    products = Product.objects.filter(
        status='active',
        is_featured=True
    ).select_related('category', 'brand', 'seller').prefetch_related('images')[:8]
    
    serializer = ProductListSerializer(products, many=True, context={'request': request})
    return Response(serializer.data)


@api_view(['GET'])
@permission_classes([permissions.AllowAny])
def related_products(request, product_id):
    """
    Produits similaires basés sur la catégorie
    """
    product = get_object_or_404(Product, id=product_id)
    
    related = Product.objects.filter(
        category=product.category,
        status='active'
    ).exclude(id=product_id).select_related(
        'category', 'brand', 'seller'
    ).prefetch_related('images')[:4]
    
    serializer = ProductListSerializer(related, many=True, context={'request': request})
    return Response(serializer.data)


@api_view(['GET'])
@permission_classes([permissions.AllowAny])
def product_stats(request, product_id):
    """
    Statistiques d'un produit (ventes, vues, etc.)
    """
    product = get_object_or_404(Product, id=product_id)
    
    stats = {
        'total_reviews': product.reviews.filter(is_approved=True).count(),
        'average_rating': product.reviews.filter(is_approved=True).aggregate(
            avg_rating=Avg('rating')
        )['avg_rating'] or 0,
        'rating_distribution': product.reviews.filter(is_approved=True).values(
            'rating'
        ).annotate(count=Count('rating')).order_by('rating'),
        'stock_status': 'in_stock' if product.stock_quantity > 0 else 'out_of_stock',
        'discount_percentage': product.discount_percentage,
    }
    
    return Response(stats)


class ProductAttributeListView(generics.ListAPIView):
    """
    Liste des attributs de produits (pour les filtres)
    """
    queryset = ProductAttribute.objects.filter(is_filterable=True)
    serializer_class = ProductAttributeSerializer
    permission_classes = [permissions.AllowAny]


class ProductAttributeValueListView(generics.ListAPIView):
    """
    Liste des valeurs d'un attribut
    """
    serializer_class = ProductAttributeValueSerializer
    permission_classes = [permissions.AllowAny]
    
    def get_queryset(self):
        attribute_id = self.kwargs['attribute_id']
        return ProductAttributeValue.objects.filter(attribute_id=attribute_id)

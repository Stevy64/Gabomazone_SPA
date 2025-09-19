from rest_framework import generics, status, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from django.db import transaction
from django.db.models import Min, Max, Avg, Sum
from drf_spectacular.utils import extend_schema

from .models import Wishlist, WishlistItem, WishlistSession, WishlistSessionItem
from .serializers import (
    WishlistSerializer, WishlistItemSerializer, WishlistItemCreateSerializer,
    WishlistSummarySerializer, WishlistSessionSerializer, WishlistSessionItemSerializer,
    WishlistSessionItemCreateSerializer
)


class WishlistDetailView(generics.RetrieveAPIView):
    """
    Détail de la liste de souhaits de l'utilisateur connecté
    """
    serializer_class = WishlistSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_object(self):
        wishlist, created = Wishlist.objects.get_or_create(user=self.request.user)
        return wishlist


class WishlistItemListCreateView(generics.ListCreateAPIView):
    """
    Liste et ajout d'articles à la liste de souhaits
    """
    permission_classes = [permissions.IsAuthenticated]
    
    def get_serializer_class(self):
        if self.request.method == 'POST':
            return WishlistItemCreateSerializer
        return WishlistItemSerializer
    
    def get_queryset(self):
        wishlist, created = Wishlist.objects.get_or_create(user=self.request.user)
        return WishlistItem.objects.filter(wishlist=wishlist).select_related('product')


class WishlistItemDetailView(generics.RetrieveDestroyAPIView):
    """
    Détail et suppression d'un article de la liste de souhaits
    """
    serializer_class = WishlistItemSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        wishlist, created = Wishlist.objects.get_or_create(user=self.request.user)
        return WishlistItem.objects.filter(wishlist=wishlist)


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
@extend_schema(
    responses={201: WishlistItemSerializer},
    summary="Ajouter à la liste de souhaits",
    description="Ajouter un produit à la liste de souhaits"
)
def add_to_wishlist(request):
    """
    Ajouter un produit à la liste de souhaits
    """
    serializer = WishlistItemCreateSerializer(data=request.data, context={'request': request})
    if serializer.is_valid():
        try:
            with transaction.atomic():
                wishlist_item = serializer.save()
                return Response(
                    WishlistItemSerializer(wishlist_item).data,
                    status=status.HTTP_201_CREATED
                )
        except Exception as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['DELETE'])
@permission_classes([permissions.IsAuthenticated])
@extend_schema(
    responses={200: {'type': 'object', 'properties': {'message': {'type': 'string'}}}},
    summary="Supprimer de la liste de souhaits",
    description="Supprimer un produit de la liste de souhaits"
)
def remove_from_wishlist(request, product_id):
    """
    Supprimer un produit de la liste de souhaits
    """
    try:
        wishlist_item = WishlistItem.objects.get(
            user=request.user,
            product_id=product_id
        )
        wishlist_item.delete()
        return Response({'message': 'Produit supprimé de la liste de souhaits'})
    except WishlistItem.DoesNotExist:
        return Response(
            {'error': 'Produit non trouvé dans la liste de souhaits'},
            status=status.HTTP_404_NOT_FOUND
        )


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def move_to_cart(request, product_id):
    """
    Déplacer un produit de la liste de souhaits vers le panier
    """
    from apps.cart.models import Cart, CartItem
    from apps.products.models import Product
    
    try:
        # Vérifier que le produit est dans la liste de souhaits
        wishlist_item = WishlistItem.objects.get(
            user=request.user,
            product_id=product_id
        )
        
        product = wishlist_item.product
        
        # Vérifier le stock
        if product.stock_quantity < 1:
            return Response(
                {'error': 'Produit en rupture de stock'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        with transaction.atomic():
            # Récupérer ou créer le panier
            cart, created = Cart.objects.get_or_create(user=request.user)
            
            # Vérifier si le produit est déjà dans le panier
            cart_item, cart_item_created = CartItem.objects.get_or_create(
                cart=cart,
                user=request.user,
                product=product,
                defaults={'quantity': 1, 'unit_price': product.price}
            )
            
            if not cart_item_created:
                # Le produit est déjà dans le panier, incrémenter la quantité
                cart_item.quantity += 1
                cart_item.save()
            
            # Supprimer de la liste de souhaits
            wishlist_item.delete()
            
            return Response({
                'message': 'Produit déplacé vers le panier',
                'cart_item': {
                    'id': cart_item.id,
                    'product': product.name,
                    'quantity': cart_item.quantity
                }
            })
    
    except WishlistItem.DoesNotExist:
        return Response(
            {'error': 'Produit non trouvé dans la liste de souhaits'},
            status=status.HTTP_404_NOT_FOUND
        )


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def wishlist_summary(request):
    """
    Résumé de la liste de souhaits avec statistiques
    """
    wishlist, created = Wishlist.objects.get_or_create(user=request.user)
    items = WishlistItem.objects.filter(wishlist=wishlist).select_related('product')
    
    # Statistiques des prix
    prices = [item.product.price for item in items if item.product.price]
    
    summary = {
        'total_items': wishlist.total_items,
        'is_empty': wishlist.is_empty,
        'items': WishlistItemSerializer(items, many=True, context={'request': request}).data,
        'min_price': min(prices) if prices else None,
        'max_price': max(prices) if prices else None,
        'total_value': sum(prices) if prices else None,
        'average_price': sum(prices) / len(prices) if prices else None
    }
    
    return Response(summary)


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def is_in_wishlist(request, product_id):
    """
    Vérifier si un produit est dans la liste de souhaits
    """
    is_in_wishlist = WishlistItem.objects.filter(
        user=request.user,
        product_id=product_id
    ).exists()
    
    return Response({'is_in_wishlist': is_in_wishlist})


# Vues pour les listes de souhaits de session (utilisateurs non connectés)
@api_view(['GET'])
def session_wishlist_detail(request):
    """
    Détail de la liste de souhaits de session
    """
    session_key = request.session.session_key
    if not session_key:
        request.session.create()
        session_key = request.session.session_key
    
    try:
        wishlist_session = WishlistSession.objects.get(session_key=session_key)
        serializer = WishlistSessionSerializer(wishlist_session)
        return Response(serializer.data)
    except WishlistSession.DoesNotExist:
        return Response({'items': [], 'created_at': None, 'updated_at': None})


@api_view(['POST'])
def add_to_session_wishlist(request):
    """
    Ajouter un produit à la liste de souhaits de session
    """
    session_key = request.session.session_key
    if not session_key:
        request.session.create()
        session_key = request.session.session_key
    
    serializer = WishlistSessionItemCreateSerializer(
        data=request.data,
        context={'session_key': session_key}
    )
    
    if serializer.is_valid():
        try:
            with transaction.atomic():
                wishlist_item = serializer.save()
                return Response(
                    WishlistSessionItemSerializer(wishlist_item).data,
                    status=status.HTTP_201_CREATED
                )
        except Exception as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['DELETE'])
def remove_from_session_wishlist(request, product_id):
    """
    Supprimer un produit de la liste de souhaits de session
    """
    session_key = request.session.session_key
    if not session_key:
        return Response(
            {'error': 'Session non trouvée'},
            status=status.HTTP_404_NOT_FOUND
        )
    
    try:
        wishlist_item = WishlistSessionItem.objects.get(
            wishlist_session__session_key=session_key,
            product_id=product_id
        )
        wishlist_item.delete()
        return Response({'message': 'Produit supprimé de la liste de souhaits'})
    except WishlistSessionItem.DoesNotExist:
        return Response(
            {'error': 'Produit non trouvé dans la liste de souhaits'},
            status=status.HTTP_404_NOT_FOUND
        )


@api_view(['POST'])
def migrate_session_wishlist(request):
    """
    Migrer la liste de souhaits de session vers la liste de souhaits utilisateur
    """
    if not request.user.is_authenticated:
        return Response(
            {'error': 'Utilisateur non connecté'},
            status=status.HTTP_401_UNAUTHORIZED
        )
    
    session_key = request.session.session_key
    if not session_key:
        return Response({'message': 'Aucune liste de souhaits de session à migrer'})
    
    try:
        with transaction.atomic():
            # Récupérer la liste de souhaits de session
            wishlist_session = WishlistSession.objects.get(session_key=session_key)
            session_items = WishlistSessionItem.objects.filter(wishlist_session=wishlist_session)
            
            if not session_items.exists():
                return Response({'message': 'Liste de souhaits de session vide'})
            
            # Récupérer ou créer la liste de souhaits utilisateur
            user_wishlist, created = Wishlist.objects.get_or_create(user=request.user)
            
            # Migrer les articles
            migrated_count = 0
            for session_item in session_items:
                # Vérifier si l'article existe déjà dans la liste de souhaits utilisateur
                if not WishlistItem.objects.filter(
                    wishlist=user_wishlist,
                    product=session_item.product
                ).exists():
                    # Créer un nouvel article
                    WishlistItem.objects.create(
                        wishlist=user_wishlist,
                        user=request.user,
                        product=session_item.product
                    )
                    migrated_count += 1
            
            # Supprimer la liste de souhaits de session
            wishlist_session.delete()
            
            return Response({
                'message': f'{migrated_count} articles migrés avec succès',
                'migrated_count': migrated_count
            })
    
    except WishlistSession.DoesNotExist:
        return Response({'message': 'Aucune liste de souhaits de session à migrer'})
    except Exception as e:
        return Response(
            {'error': f'Erreur lors de la migration: {str(e)}'},
            status=status.HTTP_400_BAD_REQUEST
        )

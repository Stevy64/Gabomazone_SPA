from rest_framework import generics, status, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from django.db import transaction
from decimal import Decimal

from .models import Cart, CartItem, CartSession, CartSessionItem
from .serializers import (
    CartSerializer, CartItemSerializer, CartItemCreateSerializer,
    CartItemUpdateSerializer, CartSummarySerializer,
    CartSessionSerializer, CartSessionItemSerializer, CartSessionItemCreateSerializer
)


class CartDetailView(generics.RetrieveAPIView):
    """
    Détail du panier de l'utilisateur connecté
    """
    serializer_class = CartSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_object(self):
        cart, created = Cart.objects.get_or_create(user=self.request.user)
        return cart


class CartItemListCreateView(generics.ListCreateAPIView):
    """
    Liste et ajout d'articles au panier
    """
    permission_classes = [permissions.IsAuthenticated]
    
    def get_serializer_class(self):
        if self.request.method == 'POST':
            return CartItemCreateSerializer
        return CartItemSerializer
    
    def get_queryset(self):
        cart, created = Cart.objects.get_or_create(user=self.request.user)
        return CartItem.objects.filter(cart=cart).select_related('product', 'variant')
    
    def perform_create(self, serializer):
        serializer.save()


class CartItemDetailView(generics.RetrieveUpdateDestroyAPIView):
    """
    Détail, mise à jour et suppression d'un article du panier
    """
    serializer_class = CartItemUpdateSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        cart, created = Cart.objects.get_or_create(user=self.request.user)
        return CartItem.objects.filter(cart=cart)
    
    def get_serializer_class(self):
        if self.request.method == 'GET':
            return CartItemSerializer
        return CartItemUpdateSerializer


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def add_to_cart(request):
    """
    Ajouter un produit au panier
    """
    serializer = CartItemCreateSerializer(data=request.data, context={'request': request})
    if serializer.is_valid():
        try:
            with transaction.atomic():
                cart_item = serializer.save()
                return Response(
                    CartItemSerializer(cart_item).data,
                    status=status.HTTP_201_CREATED
                )
        except Exception as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def update_cart_item(request, item_id):
    """
    Mettre à jour la quantité d'un article du panier
    """
    try:
        cart_item = CartItem.objects.get(id=item_id, user=request.user)
    except CartItem.DoesNotExist:
        return Response(
            {'error': 'Article non trouvé'},
            status=status.HTTP_404_NOT_FOUND
        )
    
    serializer = CartItemUpdateSerializer(cart_item, data=request.data)
    if serializer.is_valid():
        quantity = serializer.validated_data['quantity']
        
        # Vérifier le stock
        if cart_item.variant:
            if cart_item.variant.stock_quantity < quantity:
                return Response(
                    {'error': f'Stock insuffisant. Stock disponible: {cart_item.variant.stock_quantity}'},
                    status=status.HTTP_400_BAD_REQUEST
                )
        else:
            if cart_item.product.stock_quantity < quantity:
                return Response(
                    {'error': f'Stock insuffisant. Stock disponible: {cart_item.product.stock_quantity}'},
                    status=status.HTTP_400_BAD_REQUEST
                )
        
        serializer.save()
        return Response(CartItemSerializer(cart_item).data)
    
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['DELETE'])
@permission_classes([permissions.IsAuthenticated])
def remove_from_cart(request, item_id):
    """
    Supprimer un article du panier
    """
    try:
        cart_item = CartItem.objects.get(id=item_id, user=request.user)
        cart_item.delete()
        return Response({'message': 'Article supprimé du panier'})
    except CartItem.DoesNotExist:
        return Response(
            {'error': 'Article non trouvé'},
            status=status.HTTP_404_NOT_FOUND
        )


@api_view(['DELETE'])
@permission_classes([permissions.IsAuthenticated])
def clear_cart(request):
    """
    Vider le panier
    """
    cart, created = Cart.objects.get_or_create(user=request.user)
    cart.items.all().delete()
    return Response({'message': 'Panier vidé'})


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def cart_summary(request):
    """
    Résumé du panier avec calculs de prix
    """
    cart, created = Cart.objects.get_or_create(user=request.user)
    items = CartItem.objects.filter(cart=cart).select_related('product', 'variant')
    
    # Calculs
    subtotal = sum(item.total_price for item in items)
    tax_rate = Decimal('0.20')  # 20% de TVA - à configurer
    tax_amount = subtotal * tax_rate
    shipping_cost = Decimal('0.00')  # Gratuit pour l'instant
    total = subtotal + tax_amount + shipping_cost
    
    summary = {
        'total_items': cart.total_items,
        'total_amount': cart.total_amount,
        'items_count': items.count(),
        'is_empty': cart.is_empty,
        'items': CartItemSerializer(items, many=True, context={'request': request}).data,
        'subtotal': subtotal,
        'tax_amount': tax_amount,
        'shipping_cost': shipping_cost,
        'total': total
    }
    
    return Response(summary)


# Vues pour les paniers de session (utilisateurs non connectés)
@api_view(['GET'])
def session_cart_detail(request):
    """
    Détail du panier de session
    """
    session_key = request.session.session_key
    if not session_key:
        request.session.create()
        session_key = request.session.session_key
    
    try:
        cart_session = CartSession.objects.get(session_key=session_key)
        serializer = CartSessionSerializer(cart_session)
        return Response(serializer.data)
    except CartSession.DoesNotExist:
        return Response({'items': [], 'created_at': None, 'updated_at': None})


@api_view(['POST'])
def add_to_session_cart(request):
    """
    Ajouter un produit au panier de session
    """
    session_key = request.session.session_key
    if not session_key:
        request.session.create()
        session_key = request.session.session_key
    
    serializer = CartSessionItemCreateSerializer(
        data=request.data,
        context={'session_key': session_key}
    )
    
    if serializer.is_valid():
        try:
            with transaction.atomic():
                cart_item = serializer.save()
                return Response(
                    CartSessionItemSerializer(cart_item).data,
                    status=status.HTTP_201_CREATED
                )
        except Exception as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
def migrate_session_cart(request):
    """
    Migrer le panier de session vers le panier utilisateur
    """
    if not request.user.is_authenticated:
        return Response(
            {'error': 'Utilisateur non connecté'},
            status=status.HTTP_401_UNAUTHORIZED
        )
    
    session_key = request.session.session_key
    if not session_key:
        return Response({'message': 'Aucun panier de session à migrer'})
    
    try:
        with transaction.atomic():
            # Récupérer le panier de session
            cart_session = CartSession.objects.get(session_key=session_key)
            session_items = CartSessionItem.objects.filter(cart_session=cart_session)
            
            if not session_items.exists():
                return Response({'message': 'Panier de session vide'})
            
            # Récupérer ou créer le panier utilisateur
            user_cart, created = Cart.objects.get_or_create(user=request.user)
            
            # Migrer les articles
            migrated_count = 0
            for session_item in session_items:
                # Vérifier si l'article existe déjà dans le panier utilisateur
                existing_item = CartItem.objects.filter(
                    cart=user_cart,
                    product=session_item.product,
                    variant=session_item.variant
                ).first()
                
                if existing_item:
                    # Mettre à jour la quantité
                    existing_item.quantity += session_item.quantity
                    existing_item.save()
                else:
                    # Créer un nouvel article
                    CartItem.objects.create(
                        cart=user_cart,
                        user=request.user,
                        product=session_item.product,
                        variant=session_item.variant,
                        quantity=session_item.quantity
                    )
                
                migrated_count += 1
            
            # Supprimer le panier de session
            cart_session.delete()
            
            return Response({
                'message': f'{migrated_count} articles migrés avec succès',
                'migrated_count': migrated_count
            })
    
    except CartSession.DoesNotExist:
        return Response({'message': 'Aucun panier de session à migrer'})
    except Exception as e:
        return Response(
            {'error': f'Erreur lors de la migration: {str(e)}'},
            status=status.HTTP_400_BAD_REQUEST
        )


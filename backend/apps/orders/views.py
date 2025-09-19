from rest_framework import generics, status, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from django.db.models import Q, Sum, Count, Avg
from django.utils import timezone
from datetime import timedelta

from .models import Order, OrderItem, OrderStatusHistory, Coupon, OrderCoupon
from .serializers import (
    OrderListSerializer, OrderDetailSerializer, OrderCreateSerializer,
    OrderUpdateSerializer, CouponSerializer, CouponValidationSerializer,
    OrderStatsSerializer
)


class OrderListCreateView(generics.ListCreateAPIView):
    """
    Liste et création des commandes
    """
    permission_classes = [permissions.IsAuthenticated]
    
    def get_serializer_class(self):
        if self.request.method == 'POST':
            return OrderCreateSerializer
        return OrderListSerializer
    
    def get_queryset(self):
        user = self.request.user
        
        # Les clients voient leurs propres commandes
        if user.user_type == 'customer':
            return Order.objects.filter(user=user).select_related(
                'billing_address', 'shipping_address'
            ).prefetch_related('items__product')
        
        # Les vendeurs voient les commandes de leurs produits
        elif user.user_type == 'seller':
            return Order.objects.filter(
                items__product__seller=user
            ).distinct().select_related(
                'billing_address', 'shipping_address'
            ).prefetch_related('items__product')
        
        # Les admins voient toutes les commandes
        elif user.user_type == 'admin':
            return Order.objects.all().select_related(
                'billing_address', 'shipping_address', 'user'
            ).prefetch_related('items__product')
        
        return Order.objects.none()
    
    def perform_create(self, serializer):
        serializer.save()


class OrderDetailView(generics.RetrieveUpdateAPIView):
    """
    Détail et mise à jour d'une commande
    """
    permission_classes = [permissions.IsAuthenticated]
    
    def get_serializer_class(self):
        if self.request.method in ['PUT', 'PATCH']:
            return OrderUpdateSerializer
        return OrderDetailSerializer
    
    def get_queryset(self):
        user = self.request.user
        
        # Les clients voient leurs propres commandes
        if user.user_type == 'customer':
            return Order.objects.filter(user=user)
        
        # Les vendeurs voient les commandes de leurs produits
        elif user.user_type == 'seller':
            return Order.objects.filter(items__product__seller=user).distinct()
        
        # Les admins voient toutes les commandes
        elif user.user_type == 'admin':
            return Order.objects.all()
        
        return Order.objects.none()


class OrderCancelView(generics.UpdateAPIView):
    """
    Annulation d'une commande
    """
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        # Seuls les clients peuvent annuler leurs commandes
        if self.request.user.user_type == 'customer':
            return Order.objects.filter(user=self.request.user)
        return Order.objects.none()
    
    def update(self, request, *args, **kwargs):
        order = self.get_object()
        
        if not order.can_be_cancelled:
            return Response(
                {'error': 'Cette commande ne peut pas être annulée'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Restaurer le stock
        for item in order.items.all():
            product = item.product
            product.stock_quantity += item.quantity
            product.save()
        
        # Changer le statut
        old_status = order.status
        order.status = 'cancelled'
        order.save()
        
        # Enregistrer l'historique
        OrderStatusHistory.objects.create(
            order=order,
            old_status=old_status,
            new_status='cancelled',
            changed_by=request.user,
            reason='Commande annulée par le client'
        )
        
        return Response({'message': 'Commande annulée avec succès'})


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def validate_coupon(request):
    """
    Validation d'un code de coupon
    """
    serializer = CouponValidationSerializer(
        data=request.data,
        context={'request': request}
    )
    
    if serializer.is_valid():
        code = serializer.validated_data['code']
        order_amount = serializer.validated_data['order_amount']
        
        try:
            coupon = Coupon.objects.get(code=code)
            
            # Calculer la remise
            if coupon.coupon_type == 'percentage':
                discount_amount = order_amount * (coupon.value / 100)
                if coupon.maximum_discount:
                    discount_amount = min(discount_amount, coupon.maximum_discount)
            else:  # fixed
                discount_amount = coupon.value
            
            return Response({
                'valid': True,
                'coupon': CouponSerializer(coupon).data,
                'discount_amount': discount_amount
            })
        except Coupon.DoesNotExist:
            return Response({'valid': False, 'error': 'Code de coupon invalide'})
    
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def order_stats(request):
    """
    Statistiques des commandes selon le type d'utilisateur
    """
    user = request.user
    now = timezone.now()
    
    # Filtre de base selon le type d'utilisateur
    if user.user_type == 'customer':
        orders = Order.objects.filter(user=user)
    elif user.user_type == 'seller':
        orders = Order.objects.filter(items__product__seller=user).distinct()
    elif user.user_type == 'admin':
        orders = Order.objects.all()
    else:
        orders = Order.objects.none()
    
    # Statistiques générales
    total_orders = orders.count()
    pending_orders = orders.filter(status='pending').count()
    completed_orders = orders.filter(status='delivered').count()
    cancelled_orders = orders.filter(status='cancelled').count()
    
    # Revenus
    total_revenue = orders.filter(
        payment_status='paid'
    ).aggregate(total=Sum('total_amount'))['total'] or 0
    
    average_order_value = 0
    if total_orders > 0:
        average_order_value = total_revenue / total_orders
    
    # Statistiques par période
    last_30_days = now - timedelta(days=30)
    orders_last_30_days = orders.filter(created_at__gte=last_30_days)
    revenue_last_30_days = orders_last_30_days.filter(
        payment_status='paid'
    ).aggregate(total=Sum('total_amount'))['total'] or 0
    
    stats = {
        'total_orders': total_orders,
        'pending_orders': pending_orders,
        'completed_orders': completed_orders,
        'cancelled_orders': cancelled_orders,
        'total_revenue': total_revenue,
        'average_order_value': average_order_value,
        'last_30_days': {
            'orders': orders_last_30_days.count(),
            'revenue': revenue_last_30_days
        }
    }
    
    return Response(stats)


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def recent_orders(request):
    """
    Commandes récentes
    """
    user = request.user
    limit = int(request.query_params.get('limit', 5))
    
    if user.user_type == 'customer':
        orders = Order.objects.filter(user=user)
    elif user.user_type == 'seller':
        orders = Order.objects.filter(items__product__seller=user).distinct()
    elif user.user_type == 'admin':
        orders = Order.objects.all()
    else:
        orders = Order.objects.none()
    
    recent_orders = orders.order_by('-created_at')[:limit]
    serializer = OrderListSerializer(recent_orders, many=True)
    
    return Response(serializer.data)


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def order_tracking(request, order_number):
    """
    Suivi d'une commande
    """
    try:
        if request.user.user_type == 'customer':
            order = Order.objects.get(order_number=order_number, user=request.user)
        elif request.user.user_type in ['seller', 'admin']:
            order = Order.objects.get(order_number=order_number)
        else:
            return Response({'error': 'Accès non autorisé'}, status=status.HTTP_403_FORBIDDEN)
        
        serializer = OrderDetailSerializer(order)
        return Response(serializer.data)
    
    except Order.DoesNotExist:
        return Response({'error': 'Commande non trouvée'}, status=status.HTTP_404_NOT_FOUND)


class CouponListView(generics.ListAPIView):
    """
    Liste des coupons actifs
    """
    queryset = Coupon.objects.filter(is_active=True)
    serializer_class = CouponSerializer
    permission_classes = [permissions.AllowAny]
    
    def get_queryset(self):
        now = timezone.now()
        return Coupon.objects.filter(
            is_active=True,
            valid_from__lte=now,
            valid_until__gte=now
        )


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def update_order_status(request, order_id):
    """
    Mise à jour du statut d'une commande (vendeurs et admins)
    """
    if request.user.user_type not in ['seller', 'admin']:
        return Response(
            {'error': 'Accès non autorisé'},
            status=status.HTTP_403_FORBIDDEN
        )
    
    try:
        order = Order.objects.get(id=order_id)
        
        # Vérifier que le vendeur peut modifier cette commande
        if request.user.user_type == 'seller':
            if not order.items.filter(product__seller=request.user).exists():
                return Response(
                    {'error': 'Vous ne pouvez pas modifier cette commande'},
                    status=status.HTTP_403_FORBIDDEN
                )
        
        new_status = request.data.get('status')
        reason = request.data.get('reason', '')
        
        if not new_status:
            return Response(
                {'error': 'Statut requis'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        old_status = order.status
        order.status = new_status
        order.save()
        
        # Enregistrer l'historique
        OrderStatusHistory.objects.create(
            order=order,
            old_status=old_status,
            new_status=new_status,
            changed_by=request.user,
            reason=reason
        )
        
        return Response({'message': 'Statut mis à jour avec succès'})
    
    except Order.DoesNotExist:
        return Response({'error': 'Commande non trouvée'}, status=status.HTTP_404_NOT_FOUND)


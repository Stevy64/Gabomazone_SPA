from rest_framework import serializers
from decimal import Decimal
from .models import Order, OrderItem, OrderStatusHistory, Coupon, OrderCoupon
from apps.accounts.serializers import AddressSerializer
from apps.products.serializers import ProductListSerializer


class OrderItemSerializer(serializers.ModelSerializer):
    """
    Sérialiseur pour les articles de commande
    """
    product = ProductListSerializer(read_only=True)
    product_name = serializers.CharField(read_only=True)
    product_sku = serializers.CharField(read_only=True)
    
    class Meta:
        model = OrderItem
        fields = '__all__'
        read_only_fields = ('total_price', 'product_name', 'product_sku')


class OrderStatusHistorySerializer(serializers.ModelSerializer):
    """
    Sérialiseur pour l'historique des statuts
    """
    changed_by_name = serializers.CharField(source='changed_by.get_full_name', read_only=True)
    
    class Meta:
        model = OrderStatusHistory
        fields = '__all__'
        read_only_fields = ('created_at',)


class OrderListSerializer(serializers.ModelSerializer):
    """
    Sérialiseur pour la liste des commandes (version allégée)
    """
    items_count = serializers.SerializerMethodField()
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    payment_status_display = serializers.CharField(source='get_payment_status_display', read_only=True)
    
    class Meta:
        model = Order
        fields = [
            'id', 'order_number', 'status', 'status_display', 'payment_status',
            'payment_status_display', 'total_amount', 'items_count',
            'created_at', 'estimated_delivery'
        ]
    
    def get_items_count(self, obj):
        return obj.items.count()


class OrderDetailSerializer(serializers.ModelSerializer):
    """
    Sérialiseur pour les détails d'une commande
    """
    items = OrderItemSerializer(many=True, read_only=True)
    billing_address = AddressSerializer(read_only=True)
    shipping_address = AddressSerializer(read_only=True)
    status_history = OrderStatusHistorySerializer(many=True, read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    payment_status_display = serializers.CharField(source='get_payment_status_display', read_only=True)
    payment_method_display = serializers.CharField(source='get_payment_method_display', read_only=True)
    can_be_cancelled = serializers.ReadOnlyField()
    can_be_refunded = serializers.ReadOnlyField()
    is_paid = serializers.ReadOnlyField()
    
    class Meta:
        model = Order
        fields = '__all__'


class OrderCreateSerializer(serializers.ModelSerializer):
    """
    Sérialiseur pour la création d'une commande
    """
    items = OrderItemSerializer(many=True, write_only=True)
    billing_address_id = serializers.IntegerField(write_only=True)
    shipping_address_id = serializers.IntegerField(write_only=True)
    coupon_code = serializers.CharField(required=False, allow_blank=True)
    
    class Meta:
        model = Order
        fields = [
            'billing_address_id', 'shipping_address_id', 'payment_method',
            'customer_notes', 'coupon_code', 'items'
        ]
    
    def validate(self, attrs):
        # Vérifier que les adresses appartiennent à l'utilisateur
        user = self.context['request'].user
        billing_address_id = attrs.get('billing_address_id')
        shipping_address_id = attrs.get('shipping_address_id')
        
        if not user.addresses.filter(id=billing_address_id).exists():
            raise serializers.ValidationError("Adresse de facturation invalide")
        
        if not user.addresses.filter(id=shipping_address_id).exists():
            raise serializers.ValidationError("Adresse de livraison invalide")
        
        # Vérifier que le panier n'est pas vide
        items = attrs.get('items', [])
        if not items:
            raise serializers.ValidationError("Le panier ne peut pas être vide")
        
        return attrs
    
    def create(self, validated_data):
        from apps.accounts.models import Address
        from apps.cart.models import CartItem
        
        user = self.context['request'].user
        items_data = validated_data.pop('items')
        billing_address_id = validated_data.pop('billing_address_id')
        shipping_address_id = validated_data.pop('shipping_address_id')
        coupon_code = validated_data.pop('coupon_code', '')
        
        # Récupérer les adresses
        billing_address = Address.objects.get(id=billing_address_id)
        shipping_address = Address.objects.get(id=shipping_address_id)
        
        # Créer la commande
        order = Order.objects.create(
            user=user,
            billing_address=billing_address,
            shipping_address=shipping_address,
            **validated_data
        )
        
        # Calculer les montants
        subtotal = Decimal('0.00')
        
        for item_data in items_data:
            product = item_data['product']
            quantity = item_data['quantity']
            unit_price = product.price
            
            # Vérifier le stock
            if product.stock_quantity < quantity:
                raise serializers.ValidationError(
                    f"Stock insuffisant pour {product.name}. Stock disponible: {product.stock_quantity}"
                )
            
            # Créer l'article de commande
            OrderItem.objects.create(
                order=order,
                product=product,
                variant=item_data.get('variant'),
                quantity=quantity,
                unit_price=unit_price
            )
            
            subtotal += unit_price * quantity
            
            # Réduire le stock
            product.stock_quantity -= quantity
            product.save()
        
        # Appliquer le coupon si fourni
        discount_amount = Decimal('0.00')
        if coupon_code:
            try:
                coupon = Coupon.objects.get(code=coupon_code)
                if coupon.can_be_used_by(user, subtotal):
                    if coupon.coupon_type == 'percentage':
                        discount_amount = subtotal * (coupon.value / 100)
                        if coupon.maximum_discount:
                            discount_amount = min(discount_amount, coupon.maximum_discount)
                    else:  # fixed
                        discount_amount = coupon.value
                    
                    # Créer l'association coupon-commande
                    OrderCoupon.objects.create(
                        order=order,
                        coupon=coupon,
                        discount_amount=discount_amount
                    )
                    
                    # Incrémenter le compteur d'utilisation
                    coupon.used_count += 1
                    coupon.save()
            except Coupon.DoesNotExist:
                pass  # Coupon invalide, on continue sans remise
        
        # Calculer les montants finaux
        tax_rate = Decimal('0.20')  # 20% de TVA - à configurer
        tax_amount = subtotal * tax_rate
        shipping_cost = Decimal('0.00')  # Gratuit pour l'instant
        total_amount = subtotal + tax_amount + shipping_cost - discount_amount
        
        # Mettre à jour la commande
        order.subtotal = subtotal
        order.tax_amount = tax_amount
        order.shipping_cost = shipping_cost
        order.discount_amount = discount_amount
        order.total_amount = total_amount
        order.save()
        
        # Créer l'historique de statut
        OrderStatusHistory.objects.create(
            order=order,
            old_status='',
            new_status='pending',
            changed_by=user,
            reason='Commande créée'
        )
        
        # Vider le panier
        CartItem.objects.filter(user=user).delete()
        
        return order


class OrderUpdateSerializer(serializers.ModelSerializer):
    """
    Sérialiseur pour la mise à jour d'une commande (admin/vendeur)
    """
    class Meta:
        model = Order
        fields = [
            'status', 'payment_status', 'tracking_number', 'shipping_company',
            'estimated_delivery', 'notes'
        ]
    
    def update(self, instance, validated_data):
        old_status = instance.status
        new_status = validated_data.get('status', old_status)
        
        # Enregistrer le changement de statut
        if old_status != new_status:
            OrderStatusHistory.objects.create(
                order=instance,
                old_status=old_status,
                new_status=new_status,
                changed_by=self.context['request'].user,
                reason=validated_data.get('notes', 'Statut modifié')
            )
        
        return super().update(instance, validated_data)


class CouponSerializer(serializers.ModelSerializer):
    """
    Sérialiseur pour les coupons
    """
    is_valid = serializers.ReadOnlyField()
    
    class Meta:
        model = Coupon
        fields = '__all__'


class CouponValidationSerializer(serializers.Serializer):
    """
    Sérialiseur pour la validation d'un coupon
    """
    code = serializers.CharField(max_length=50)
    order_amount = serializers.DecimalField(max_digits=10, decimal_places=2)
    
    def validate_code(self, value):
        try:
            coupon = Coupon.objects.get(code=value)
            if not coupon.is_valid:
                raise serializers.ValidationError("Ce coupon n'est plus valide")
            return value
        except Coupon.DoesNotExist:
            raise serializers.ValidationError("Code de coupon invalide")
    
    def validate(self, attrs):
        code = attrs['code']
        order_amount = attrs['order_amount']
        
        try:
            coupon = Coupon.objects.get(code=code)
            if not coupon.can_be_used_by(self.context['request'].user, order_amount):
                raise serializers.ValidationError("Ce coupon ne peut pas être utilisé pour cette commande")
        except Coupon.DoesNotExist:
            raise serializers.ValidationError("Code de coupon invalide")
        
        return attrs


class OrderStatsSerializer(serializers.Serializer):
    """
    Sérialiseur pour les statistiques de commandes
    """
    total_orders = serializers.IntegerField()
    pending_orders = serializers.IntegerField()
    completed_orders = serializers.IntegerField()
    cancelled_orders = serializers.IntegerField()
    total_revenue = serializers.DecimalField(max_digits=10, decimal_places=2)
    average_order_value = serializers.DecimalField(max_digits=10, decimal_places=2)


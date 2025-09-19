from rest_framework import serializers
from .models import Cart, CartItem, CartSession, CartSessionItem
from apps.products.serializers import ProductListSerializer


class CartItemSerializer(serializers.ModelSerializer):
    """
    Sérialiseur pour les articles du panier
    """
    product = ProductListSerializer(read_only=True)
    total_price = serializers.ReadOnlyField()
    
    class Meta:
        model = CartItem
        fields = '__all__'
        read_only_fields = ('cart', 'user', 'unit_price', 'total_price')


class CartSerializer(serializers.ModelSerializer):
    """
    Sérialiseur pour le panier
    """
    items = CartItemSerializer(many=True, read_only=True)
    total_items = serializers.ReadOnlyField()
    total_amount = serializers.ReadOnlyField()
    is_empty = serializers.ReadOnlyField()
    
    class Meta:
        model = Cart
        fields = '__all__'


class CartItemCreateSerializer(serializers.ModelSerializer):
    """
    Sérialiseur pour l'ajout d'articles au panier
    """
    class Meta:
        model = CartItem
        fields = ['product', 'variant', 'quantity']
    
    def validate(self, attrs):
        product = attrs['product']
        variant = attrs.get('variant')
        quantity = attrs['quantity']
        
        # Vérifier le stock
        if variant:
            if variant.stock_quantity < quantity:
                raise serializers.ValidationError(
                    f"Stock insuffisant pour cette variante. Stock disponible: {variant.stock_quantity}"
                )
        else:
            if product.stock_quantity < quantity:
                raise serializers.ValidationError(
                    f"Stock insuffisant pour {product.name}. Stock disponible: {product.stock_quantity}"
                )
        
        # Vérifier que la variante appartient au produit
        if variant and variant.product != product:
            raise serializers.ValidationError("Cette variante n'appartient pas à ce produit")
        
        return attrs
    
    def create(self, validated_data):
        user = self.context['request'].user
        product = validated_data['product']
        variant = validated_data.get('variant')
        quantity = validated_data['quantity']
        
        # Récupérer ou créer le panier
        cart, created = Cart.objects.get_or_create(user=user)
        
        # Vérifier si l'article existe déjà
        existing_item = CartItem.objects.filter(
            cart=cart,
            product=product,
            variant=variant
        ).first()
        
        if existing_item:
            # Mettre à jour la quantité
            existing_item.quantity += quantity
            existing_item.save()
            return existing_item
        else:
            # Créer un nouvel article
            return CartItem.objects.create(
                cart=cart,
                user=user,
                **validated_data
            )


class CartItemUpdateSerializer(serializers.ModelSerializer):
    """
    Sérialiseur pour la mise à jour des articles du panier
    """
    class Meta:
        model = CartItem
        fields = ['quantity']
    
    def validate_quantity(self, value):
        if value <= 0:
            raise serializers.ValidationError("La quantité doit être supérieure à 0")
        return value


class CartSessionItemSerializer(serializers.ModelSerializer):
    """
    Sérialiseur pour les articles du panier de session
    """
    product = ProductListSerializer(read_only=True)
    total_price = serializers.ReadOnlyField()
    
    class Meta:
        model = CartSessionItem
        fields = '__all__'
        read_only_fields = ('cart_session', 'unit_price', 'total_price')


class CartSessionSerializer(serializers.ModelSerializer):
    """
    Sérialiseur pour le panier de session
    """
    items = CartSessionItemSerializer(many=True, read_only=True)
    
    class Meta:
        model = CartSession
        fields = '__all__'


class CartSessionItemCreateSerializer(serializers.ModelSerializer):
    """
    Sérialiseur pour l'ajout d'articles au panier de session
    """
    class Meta:
        model = CartSessionItem
        fields = ['product', 'variant', 'quantity']
    
    def validate(self, attrs):
        product = attrs['product']
        variant = attrs.get('variant')
        quantity = attrs['quantity']
        
        # Vérifier le stock
        if variant:
            if variant.stock_quantity < quantity:
                raise serializers.ValidationError(
                    f"Stock insuffisant pour cette variante. Stock disponible: {variant.stock_quantity}"
                )
        else:
            if product.stock_quantity < quantity:
                raise serializers.ValidationError(
                    f"Stock insuffisant pour {product.name}. Stock disponible: {product.stock_quantity}"
                )
        
        # Vérifier que la variante appartient au produit
        if variant and variant.product != product:
            raise serializers.ValidationError("Cette variante n'appartient pas à ce produit")
        
        return attrs
    
    def create(self, validated_data):
        session_key = self.context['session_key']
        product = validated_data['product']
        variant = validated_data.get('variant')
        quantity = validated_data['quantity']
        
        # Récupérer ou créer le panier de session
        cart_session, created = CartSession.objects.get_or_create(session_key=session_key)
        
        # Vérifier si l'article existe déjà
        existing_item = CartSessionItem.objects.filter(
            cart_session=cart_session,
            product=product,
            variant=variant
        ).first()
        
        if existing_item:
            # Mettre à jour la quantité
            existing_item.quantity += quantity
            existing_item.save()
            return existing_item
        else:
            # Créer un nouvel article
            return CartSessionItem.objects.create(
                cart_session=cart_session,
                **validated_data
            )


class CartSummarySerializer(serializers.Serializer):
    """
    Sérialiseur pour le résumé du panier
    """
    total_items = serializers.IntegerField()
    total_amount = serializers.DecimalField(max_digits=10, decimal_places=2)
    items_count = serializers.IntegerField()
    is_empty = serializers.BooleanField()
    
    # Détails des articles
    items = CartItemSerializer(many=True)
    
    # Calculs de prix
    subtotal = serializers.DecimalField(max_digits=10, decimal_places=2)
    tax_amount = serializers.DecimalField(max_digits=10, decimal_places=2)
    shipping_cost = serializers.DecimalField(max_digits=10, decimal_places=2)
    total = serializers.DecimalField(max_digits=10, decimal_places=2)


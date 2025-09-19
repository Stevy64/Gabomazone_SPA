from rest_framework import serializers
from .models import Wishlist, WishlistItem, WishlistSession, WishlistSessionItem
from apps.products.serializers import ProductListSerializer


class WishlistItemSerializer(serializers.ModelSerializer):
    """
    Sérialiseur pour les articles de la liste de souhaits
    """
    product = ProductListSerializer(read_only=True)
    
    class Meta:
        model = WishlistItem
        fields = '__all__'
        read_only_fields = ('wishlist', 'user')


class WishlistSerializer(serializers.ModelSerializer):
    """
    Sérialiseur pour la liste de souhaits
    """
    items = WishlistItemSerializer(many=True, read_only=True)
    total_items = serializers.SerializerMethodField()
    is_empty = serializers.SerializerMethodField()
    
    class Meta:
        model = Wishlist
        fields = '__all__'
    
    def get_total_items(self, obj) -> int:
        return obj.items.count()
    
    def get_is_empty(self, obj) -> bool:
        return obj.items.count() == 0


class WishlistItemCreateSerializer(serializers.ModelSerializer):
    """
    Sérialiseur pour l'ajout d'articles à la liste de souhaits
    """
    class Meta:
        model = WishlistItem
        fields = ['product']
    
    def create(self, validated_data):
        user = self.context['request'].user
        product = validated_data['product']
        
        # Récupérer ou créer la liste de souhaits
        wishlist, created = Wishlist.objects.get_or_create(user=user)
        
        # Vérifier si l'article existe déjà
        if WishlistItem.objects.filter(wishlist=wishlist, product=product).exists():
            raise serializers.ValidationError("Ce produit est déjà dans votre liste de souhaits")
        
        return WishlistItem.objects.create(
            wishlist=wishlist,
            user=user,
            **validated_data
        )


class WishlistSessionItemSerializer(serializers.ModelSerializer):
    """
    Sérialiseur pour les articles de la liste de souhaits de session
    """
    product = ProductListSerializer(read_only=True)
    
    class Meta:
        model = WishlistSessionItem
        fields = '__all__'
        read_only_fields = ('wishlist_session',)


class WishlistSessionSerializer(serializers.ModelSerializer):
    """
    Sérialiseur pour la liste de souhaits de session
    """
    items = WishlistSessionItemSerializer(many=True, read_only=True)
    
    class Meta:
        model = WishlistSession
        fields = '__all__'


class WishlistSessionItemCreateSerializer(serializers.ModelSerializer):
    """
    Sérialiseur pour l'ajout d'articles à la liste de souhaits de session
    """
    class Meta:
        model = WishlistSessionItem
        fields = ['product']
    
    def create(self, validated_data):
        session_key = self.context['session_key']
        product = validated_data['product']
        
        # Récupérer ou créer la liste de souhaits de session
        wishlist_session, created = WishlistSession.objects.get_or_create(session_key=session_key)
        
        # Vérifier si l'article existe déjà
        if WishlistSessionItem.objects.filter(wishlist_session=wishlist_session, product=product).exists():
            raise serializers.ValidationError("Ce produit est déjà dans votre liste de souhaits")
        
        return WishlistSessionItem.objects.create(
            wishlist_session=wishlist_session,
            **validated_data
        )


class WishlistSummarySerializer(serializers.Serializer):
    """
    Sérialiseur pour le résumé de la liste de souhaits
    """
    total_items = serializers.IntegerField()
    is_empty = serializers.BooleanField()
    items = WishlistItemSerializer(many=True)
    
    # Statistiques des prix
    min_price = serializers.DecimalField(max_digits=10, decimal_places=2, allow_null=True)
    max_price = serializers.DecimalField(max_digits=10, decimal_places=2, allow_null=True)
    total_value = serializers.DecimalField(max_digits=10, decimal_places=2, allow_null=True)
    average_price = serializers.DecimalField(max_digits=10, decimal_places=2, allow_null=True)

from django.contrib import admin
from .models import Cart, CartItem, CartSession, CartSessionItem


@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    list_display = ('user', 'total_items', 'total_amount', 'created_at', 'updated_at')
    list_filter = ('created_at', 'updated_at')
    search_fields = ('user__username', 'user__email')
    readonly_fields = ('created_at', 'updated_at', 'total_items', 'total_amount', 'is_empty')
    
    def total_items(self, obj):
        return obj.total_items
    total_items.short_description = 'Articles totaux'
    
    def total_amount(self, obj):
        return f"{obj.total_amount:.2f} €"
    total_amount.short_description = 'Montant total'


class CartItemInline(admin.TabularInline):
    model = CartItem
    extra = 0
    readonly_fields = ('total_price',)


@admin.register(CartItem)
class CartItemAdmin(admin.ModelAdmin):
    list_display = ('user', 'product', 'variant', 'quantity', 'unit_price', 'total_price', 'created_at')
    list_filter = ('created_at', 'updated_at')
    search_fields = ('user__username', 'product__name', 'product__sku')
    readonly_fields = ('total_price', 'created_at', 'updated_at')
    
    def total_price(self, obj):
        return f"{obj.total_price:.2f} €"
    total_price.short_description = 'Prix total'


@admin.register(CartSession)
class CartSessionAdmin(admin.ModelAdmin):
    list_display = ('session_key', 'items_count', 'created_at', 'updated_at')
    list_filter = ('created_at', 'updated_at')
    search_fields = ('session_key',)
    readonly_fields = ('created_at', 'updated_at')
    
    def items_count(self, obj):
        return obj.items.count()
    items_count.short_description = 'Nombre d\'articles'


@admin.register(CartSessionItem)
class CartSessionItemAdmin(admin.ModelAdmin):
    list_display = ('cart_session', 'product', 'variant', 'quantity', 'unit_price', 'total_price', 'created_at')
    list_filter = ('created_at', 'updated_at')
    search_fields = ('cart_session__session_key', 'product__name', 'product__sku')
    readonly_fields = ('total_price', 'created_at', 'updated_at')
    
    def total_price(self, obj):
        return f"{obj.total_price:.2f} €"
    total_price.short_description = 'Prix total'


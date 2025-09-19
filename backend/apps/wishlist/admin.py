from django.contrib import admin
from .models import Wishlist, WishlistItem, WishlistSession, WishlistSessionItem


@admin.register(Wishlist)
class WishlistAdmin(admin.ModelAdmin):
    list_display = ('user', 'total_items', 'created_at', 'updated_at')
    list_filter = ('created_at', 'updated_at')
    search_fields = ('user__username', 'user__email')
    readonly_fields = ('created_at', 'updated_at', 'total_items', 'is_empty')
    
    def total_items(self, obj):
        return obj.total_items
    total_items.short_description = 'Articles totaux'


class WishlistItemInline(admin.TabularInline):
    model = WishlistItem
    extra = 0


@admin.register(WishlistItem)
class WishlistItemAdmin(admin.ModelAdmin):
    list_display = ('user', 'product', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('user__username', 'product__name', 'product__sku')
    readonly_fields = ('created_at',)


@admin.register(WishlistSession)
class WishlistSessionAdmin(admin.ModelAdmin):
    list_display = ('session_key', 'items_count', 'created_at', 'updated_at')
    list_filter = ('created_at', 'updated_at')
    search_fields = ('session_key',)
    readonly_fields = ('created_at', 'updated_at')
    
    def items_count(self, obj):
        return obj.items.count()
    items_count.short_description = 'Nombre d\'articles'


@admin.register(WishlistSessionItem)
class WishlistSessionItemAdmin(admin.ModelAdmin):
    list_display = ('wishlist_session', 'product', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('wishlist_session__session_key', 'product__name', 'product__sku')
    readonly_fields = ('created_at',)


from django.contrib import admin
from django.utils.html import format_html
from .models import Order, OrderItem, OrderStatusHistory, Coupon, OrderCoupon


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    readonly_fields = ('product_name', 'product_sku', 'total_price')
    extra = 0


class OrderStatusHistoryInline(admin.TabularInline):
    model = OrderStatusHistory
    readonly_fields = ('created_at',)
    extra = 0


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = (
        'order_number', 'user', 'status', 'payment_status', 'total_amount',
        'created_at', 'is_paid', 'can_be_cancelled'
    )
    list_filter = ('status', 'payment_status', 'created_at', 'user__user_type')
    search_fields = ('order_number', 'user__username', 'user__email')
    readonly_fields = (
        'order_number', 'created_at', 'updated_at', 'is_paid',
        'can_be_cancelled', 'can_be_refunded'
    )
    inlines = [OrderItemInline, OrderStatusHistoryInline]
    
    fieldsets = (
        ('Informations générales', {
            'fields': ('order_number', 'user', 'status', 'payment_status')
        }),
        ('Adresses', {
            'fields': ('billing_address', 'shipping_address')
        }),
        ('Montants', {
            'fields': ('subtotal', 'tax_amount', 'shipping_cost', 'discount_amount', 'total_amount')
        }),
        ('Paiement', {
            'fields': ('payment_method', 'payment_reference', 'payment_date')
        }),
        ('Livraison', {
            'fields': ('tracking_number', 'shipping_company', 'estimated_delivery', 'delivered_at')
        }),
        ('Notes', {
            'fields': ('notes', 'customer_notes'),
            'classes': ('collapse',)
        }),
        ('Métadonnées', {
            'fields': ('ip_address', 'user_agent', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def is_paid(self, obj):
        return obj.is_paid
    is_paid.boolean = True
    is_paid.short_description = 'Payée'
    
    def can_be_cancelled(self, obj):
        return obj.can_be_cancelled
    can_be_cancelled.boolean = True
    can_be_cancelled.short_description = 'Annulable'


@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = ('order', 'product_name', 'quantity', 'unit_price', 'total_price')
    list_filter = ('created_at',)
    search_fields = ('order__order_number', 'product_name', 'product_sku')
    readonly_fields = ('product_name', 'product_sku', 'total_price')


@admin.register(OrderStatusHistory)
class OrderStatusHistoryAdmin(admin.ModelAdmin):
    list_display = ('order', 'old_status', 'new_status', 'changed_by', 'created_at')
    list_filter = ('old_status', 'new_status', 'created_at')
    search_fields = ('order__order_number', 'changed_by__username')
    readonly_fields = ('created_at',)


@admin.register(Coupon)
class CouponAdmin(admin.ModelAdmin):
    list_display = (
        'code', 'description', 'coupon_type', 'value', 'is_active',
        'usage_limit', 'used_count', 'valid_until', 'is_valid'
    )
    list_filter = ('coupon_type', 'is_active', 'valid_from', 'valid_until')
    search_fields = ('code', 'description')
    readonly_fields = ('used_count', 'is_valid')
    
    fieldsets = (
        ('Informations générales', {
            'fields': ('code', 'description', 'coupon_type', 'value')
        }),
        ('Conditions', {
            'fields': ('minimum_amount', 'maximum_discount', 'usage_limit')
        }),
        ('Période de validité', {
            'fields': ('valid_from', 'valid_until')
        }),
        ('Statut', {
            'fields': ('is_active', 'used_count', 'is_valid')
        }),
    )
    
    def is_valid(self, obj):
        return obj.is_valid
    is_valid.boolean = True
    is_valid.short_description = 'Valide'


@admin.register(OrderCoupon)
class OrderCouponAdmin(admin.ModelAdmin):
    list_display = ('order', 'coupon', 'discount_amount', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('order__order_number', 'coupon__code')
    readonly_fields = ('created_at',)


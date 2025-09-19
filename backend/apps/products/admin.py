from django.contrib import admin
from django.utils.html import format_html
from .models import (
    Category, Brand, Product, ProductImage, ProductVariant,
    ProductReview, ProductAttribute, ProductAttributeValue
)


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'parent', 'is_active', 'products_count', 'created_at')
    list_filter = ('is_active', 'parent', 'created_at')
    search_fields = ('name', 'description')
    prepopulated_fields = {'slug': ('name',)}
    ordering = ('name',)
    
    def products_count(self, obj):
        return obj.products.filter(status='active').count()
    products_count.short_description = 'Produits actifs'


@admin.register(Brand)
class BrandAdmin(admin.ModelAdmin):
    list_display = ('name', 'is_active', 'products_count', 'website', 'created_at')
    list_filter = ('is_active', 'created_at')
    search_fields = ('name', 'description')
    prepopulated_fields = {'slug': ('name',)}
    ordering = ('name',)
    
    def products_count(self, obj):
        return obj.products.filter(status='active').count()
    products_count.short_description = 'Produits actifs'


class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 1
    fields = ('image', 'alt_text', 'is_primary', 'sort_order')


class ProductVariantInline(admin.TabularInline):
    model = ProductVariant
    extra = 1
    fields = ('name', 'sku', 'price', 'stock_quantity', 'is_active')


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = (
        'name', 'seller', 'category', 'brand', 'price', 'stock_quantity',
        'status', 'is_featured', 'is_in_stock', 'created_at'
    )
    list_filter = ('status', 'is_featured', 'category', 'brand', 'seller', 'created_at')
    search_fields = ('name', 'description', 'sku', 'seller__username')
    prepopulated_fields = {'slug': ('name',)}
    readonly_fields = ('created_at', 'updated_at', 'discount_percentage')
    inlines = [ProductImageInline, ProductVariantInline]
    
    fieldsets = (
        ('Informations générales', {
            'fields': ('name', 'slug', 'description', 'short_description', 'sku')
        }),
        ('Classification', {
            'fields': ('seller', 'category', 'brand')
        }),
        ('Prix et stock', {
            'fields': ('price', 'compare_price', 'cost_price', 'stock_quantity', 'min_stock_level')
        }),
        ('Caractéristiques physiques', {
            'fields': ('weight', 'dimensions', 'is_digital'),
            'classes': ('collapse',)
        }),
        ('Statut et visibilité', {
            'fields': ('status', 'is_featured')
        }),
        ('SEO', {
            'fields': ('meta_title', 'meta_description'),
            'classes': ('collapse',)
        }),
        ('Dates', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def is_in_stock(self, obj):
        return obj.is_in_stock
    is_in_stock.boolean = True
    is_in_stock.short_description = 'En stock'


@admin.register(ProductImage)
class ProductImageAdmin(admin.ModelAdmin):
    list_display = ('product', 'image_preview', 'alt_text', 'is_primary', 'sort_order')
    list_filter = ('is_primary', 'created_at')
    search_fields = ('product__name', 'alt_text')
    ordering = ('product', 'sort_order')
    
    def image_preview(self, obj):
        if obj.image:
            return format_html(
                '<img src="{}" width="50" height="50" style="object-fit: cover;" />',
                obj.image.url
            )
        return "Pas d'image"
    image_preview.short_description = 'Aperçu'


@admin.register(ProductVariant)
class ProductVariantAdmin(admin.ModelAdmin):
    list_display = ('product', 'name', 'sku', 'price', 'stock_quantity', 'is_active')
    list_filter = ('is_active', 'created_at')
    search_fields = ('product__name', 'name', 'sku')
    ordering = ('product', 'name')


@admin.register(ProductReview)
class ProductReviewAdmin(admin.ModelAdmin):
    list_display = ('product', 'user', 'rating', 'title', 'is_approved', 'is_verified_purchase', 'created_at')
    list_filter = ('rating', 'is_approved', 'is_verified_purchase', 'created_at')
    search_fields = ('product__name', 'user__username', 'title', 'comment')
    readonly_fields = ('created_at', 'updated_at')
    ordering = ('-created_at',)
    
    fieldsets = (
        ('Avis', {
            'fields': ('product', 'user', 'rating', 'title', 'comment')
        }),
        ('Statut', {
            'fields': ('is_approved', 'is_verified_purchase')
        }),
        ('Dates', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(ProductAttribute)
class ProductAttributeAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug', 'is_required', 'is_filterable', 'sort_order', 'values_count')
    list_filter = ('is_required', 'is_filterable', 'created_at')
    search_fields = ('name', 'description')
    prepopulated_fields = {'slug': ('name',)}
    ordering = ('sort_order', 'name')
    
    def values_count(self, obj):
        return obj.values.count()
    values_count.short_description = 'Valeurs'


@admin.register(ProductAttributeValue)
class ProductAttributeValueAdmin(admin.ModelAdmin):
    list_display = ('attribute', 'value', 'color_code', 'sort_order')
    list_filter = ('attribute', 'created_at')
    search_fields = ('attribute__name', 'value')
    ordering = ('attribute', 'sort_order')


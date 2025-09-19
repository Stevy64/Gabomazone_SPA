from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User, CustomerProfile, SellerProfile, Address


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ('username', 'email', 'first_name', 'last_name', 'user_type', 'is_verified', 'is_active', 'date_joined')
    list_filter = ('user_type', 'is_verified', 'is_active', 'is_staff', 'is_superuser', 'date_joined')
    search_fields = ('username', 'email', 'first_name', 'last_name')
    ordering = ('-date_joined',)
    
    fieldsets = (
        (None, {'fields': ('username', 'password')}),
        ('Informations personnelles', {'fields': ('first_name', 'last_name', 'email', 'phone_number', 'profile_picture', 'date_of_birth')}),
        ('Permissions', {'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
        ('Profil', {'fields': ('user_type', 'is_verified')}),
        ('Dates importantes', {'fields': ('last_login', 'date_joined')}),
    )
    
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('username', 'email', 'password1', 'password2', 'user_type'),
        }),
    )


@admin.register(CustomerProfile)
class CustomerProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'city', 'country', 'newsletter_subscription', 'created_at')
    list_filter = ('country', 'newsletter_subscription', 'created_at')
    search_fields = ('user__username', 'user__email', 'city', 'country')
    readonly_fields = ('created_at', 'updated_at')


@admin.register(SellerProfile)
class SellerProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'business_name', 'business_city', 'is_approved', 'commission_rate', 'created_at')
    list_filter = ('is_approved', 'business_country', 'created_at')
    search_fields = ('user__username', 'business_name', 'business_city', 'business_email')
    readonly_fields = ('created_at', 'updated_at')
    
    fieldsets = (
        ('Informations vendeur', {
            'fields': ('user', 'business_name', 'business_description')
        }),
        ('Adresse entreprise', {
            'fields': ('business_address', 'business_city', 'business_postal_code', 'business_country')
        }),
        ('Contact', {
            'fields': ('business_phone', 'business_email', 'website')
        }),
        ('Administration', {
            'fields': ('tax_id', 'is_approved', 'commission_rate')
        }),
        ('Dates', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(Address)
class AddressAdmin(admin.ModelAdmin):
    list_display = ('user', 'title', 'first_name', 'last_name', 'city', 'is_default', 'created_at')
    list_filter = ('is_default', 'country', 'created_at')
    search_fields = ('user__username', 'first_name', 'last_name', 'city', 'title')
    readonly_fields = ('created_at', 'updated_at')


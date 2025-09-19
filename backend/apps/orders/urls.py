from django.urls import path
from . import views

urlpatterns = [
    # Commandes
    path('', views.OrderListCreateView.as_view(), name='order_list_create'),
    path('<int:pk>/', views.OrderDetailView.as_view(), name='order_detail'),
    path('<int:pk>/cancel/', views.OrderCancelView.as_view(), name='order_cancel'),
    path('tracking/<str:order_number>/', views.order_tracking, name='order_tracking'),
    path('stats/', views.order_stats, name='order_stats'),
    path('recent/', views.recent_orders, name='recent_orders'),
    path('<int:order_id>/status/', views.update_order_status, name='update_order_status'),
    
    # Coupons
    path('coupons/', views.CouponListView.as_view(), name='coupon_list'),
    path('coupons/validate/', views.validate_coupon, name='validate_coupon'),
]


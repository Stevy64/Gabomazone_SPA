from django.urls import path
from . import views

urlpatterns = [
    # Panier utilisateur connecté
    path('', views.CartDetailView.as_view(), name='cart_detail'),
    path('items/', views.CartItemListCreateView.as_view(), name='cart_item_list_create'),
    path('items/<int:pk>/', views.CartItemDetailView.as_view(), name='cart_item_detail'),
    path('add/', views.add_to_cart, name='add_to_cart'),
    path('items/<int:item_id>/update/', views.update_cart_item, name='update_cart_item'),
    path('items/<int:item_id>/remove/', views.remove_from_cart, name='remove_from_cart'),
    path('clear/', views.clear_cart, name='clear_cart'),
    path('summary/', views.cart_summary, name='cart_summary'),
    
    # Panier de session (utilisateurs non connectés)
    path('session/', views.session_cart_detail, name='session_cart_detail'),
    path('session/add/', views.add_to_session_cart, name='add_to_session_cart'),
    path('migrate/', views.migrate_session_cart, name='migrate_session_cart'),
]


from django.urls import path
from . import views

urlpatterns = [
    # Liste de souhaits utilisateur connecté
    path('', views.WishlistDetailView.as_view(), name='wishlist_detail'),
    path('items/', views.WishlistItemListCreateView.as_view(), name='wishlist_item_list_create'),
    path('items/<int:pk>/', views.WishlistItemDetailView.as_view(), name='wishlist_item_detail'),
    path('add/', views.add_to_wishlist, name='add_to_wishlist'),
    path('remove/<int:product_id>/', views.remove_from_wishlist, name='remove_from_wishlist'),
    path('move-to-cart/<int:product_id>/', views.move_to_cart, name='move_to_cart'),
    path('summary/', views.wishlist_summary, name='wishlist_summary'),
    path('check/<int:product_id>/', views.is_in_wishlist, name='is_in_wishlist'),
    
    # Liste de souhaits de session (utilisateurs non connectés)
    path('session/', views.session_wishlist_detail, name='session_wishlist_detail'),
    path('session/add/', views.add_to_session_wishlist, name='add_to_session_wishlist'),
    path('session/remove/<int:product_id>/', views.remove_from_session_wishlist, name='remove_from_session_wishlist'),
    path('migrate/', views.migrate_session_wishlist, name='migrate_session_wishlist'),
]


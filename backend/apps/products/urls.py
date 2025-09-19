from django.urls import path
from . import views

urlpatterns = [
    # Catégories
    path('categories/', views.CategoryListView.as_view(), name='category_list'),
    path('categories/<slug:slug>/', views.CategoryDetailView.as_view(), name='category_detail'),
    
    # Marques
    path('brands/', views.BrandListView.as_view(), name='brand_list'),
    
    # Produits
    path('', views.ProductListView.as_view(), name='product_list'),
    path('search/', views.product_search, name='product_search'),
    path('featured/', views.featured_products, name='featured_products'),
    path('<slug:slug>/', views.ProductDetailView.as_view(), name='product_detail'),
    path('<int:product_id>/related/', views.related_products, name='related_products'),
    path('<int:product_id>/stats/', views.product_stats, name='product_stats'),
    
    # Gestion des produits (vendeurs et admins)
    path('create/', views.ProductCreateView.as_view(), name='product_create'),
    path('<int:pk>/update/', views.ProductUpdateView.as_view(), name='product_update'),
    path('<int:pk>/delete/', views.ProductDeleteView.as_view(), name='product_delete'),
    
    # Avis sur les produits
    path('<int:product_id>/reviews/', views.ProductReviewListCreateView.as_view(), name='product_reviews'),
    path('reviews/<int:pk>/', views.ProductReviewDetailView.as_view(), name='product_review_detail'),
    
    # Attributs de produits
    path('attributes/', views.ProductAttributeListView.as_view(), name='product_attributes'),
    path('attributes/<int:attribute_id>/values/', views.ProductAttributeValueListView.as_view(), name='attribute_values'),
]


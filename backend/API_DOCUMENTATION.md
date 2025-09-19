# Documentation API Gabomazone

## Vue d'ensemble

L'API Gabomazone est une API REST complète pour une plateforme e-commerce multivendeur. Elle permet la gestion des utilisateurs, produits, commandes, panier et liste de souhaits.

## Base URL
```
http://localhost:8000/api/
```

## Authentification

L'API utilise JWT (JSON Web Tokens) pour l'authentification. Incluez le token dans l'en-tête Authorization :

```
Authorization: Bearer <votre_token>
```

## Endpoints Principaux

### 1. Authentification (`/api/auth/`)

#### POST `/api/auth/register/`
Inscription d'un nouvel utilisateur

**Body:**
```json
{
    "username": "john_doe",
    "email": "john@example.com",
    "password": "motdepasse123",
    "password_confirm": "motdepasse123",
    "first_name": "John",
    "last_name": "Doe",
    "phone_number": "+1234567890",
    "user_type": "customer"
}
```

**Types d'utilisateurs:**
- `customer`: Client
- `seller`: Vendeur
- `admin`: Super Admin

#### POST `/api/auth/login/`
Connexion utilisateur

**Body:**
```json
{
    "username": "john_doe",
    "password": "motdepasse123"
}
```

#### POST `/api/auth/logout/`
Déconnexion (blacklist du token)

#### GET `/api/auth/profile/`
Récupération du profil utilisateur

#### PUT `/api/auth/profile/`
Mise à jour du profil utilisateur

### 2. Produits (`/api/products/`)

#### GET `/api/products/`
Liste des produits avec filtres

**Paramètres de requête:**
- `search`: Recherche textuelle
- `category_slug`: Filtrer par catégorie
- `brand_slug`: Filtrer par marque
- `min_price`: Prix minimum
- `max_price`: Prix maximum
- `in_stock`: Produits en stock (true/false)
- `featured`: Produits vedettes (true/false)
- `rating`: Note minimum
- `ordering`: Tri (name, price, created_at, rating)

**Exemple:**
```
GET /api/products/?search=smartphone&min_price=100&max_price=500&in_stock=true
```

#### GET `/api/products/{slug}/`
Détail d'un produit

#### GET `/api/products/featured/`
Produits vedettes pour la page d'accueil

#### GET `/api/products/search/`
Recherche avancée de produits

**Paramètres:**
```json
{
    "query": "smartphone",
    "category": "Electronics",
    "brand": "Samsung",
    "min_price": 100,
    "max_price": 500,
    "in_stock": true,
    "featured": true,
    "rating": 4,
    "sort_by": "price",
    "sort_order": "asc"
}
```

#### POST `/api/products/create/`
Création d'un produit (vendeurs uniquement)

#### PUT `/api/products/{id}/update/`
Mise à jour d'un produit

#### DELETE `/api/products/{id}/delete/`
Suppression d'un produit

### 3. Commandes (`/api/orders/`)

#### GET `/api/orders/`
Liste des commandes de l'utilisateur

#### POST `/api/orders/`
Création d'une commande

**Body:**
```json
{
    "billing_address_id": 1,
    "shipping_address_id": 2,
    "payment_method": "credit_card",
    "customer_notes": "Livraison rapide souhaitée",
    "coupon_code": "WELCOME10",
    "items": [
        {
            "product": 1,
            "variant": 2,
            "quantity": 2
        }
    ]
}
```

#### GET `/api/orders/{id}/`
Détail d'une commande

#### POST `/api/orders/{id}/cancel/`
Annulation d'une commande

#### GET `/api/orders/tracking/{order_number}/`
Suivi d'une commande

#### GET `/api/orders/stats/`
Statistiques des commandes

### 4. Panier (`/api/cart/`)

#### GET `/api/cart/`
Détail du panier

#### POST `/api/cart/add/`
Ajouter un produit au panier

**Body:**
```json
{
    "product": 1,
    "variant": 2,
    "quantity": 2
}
```

#### PUT `/api/cart/items/{id}/update/`
Mettre à jour la quantité d'un article

#### DELETE `/api/cart/items/{id}/remove/`
Supprimer un article du panier

#### DELETE `/api/cart/clear/`
Vider le panier

#### GET `/api/cart/summary/`
Résumé du panier avec calculs

### 5. Liste de souhaits (`/api/wishlist/`)

#### GET `/api/wishlist/`
Détail de la liste de souhaits

#### POST `/api/wishlist/add/`
Ajouter un produit à la liste de souhaits

#### DELETE `/api/wishlist/remove/{product_id}/`
Supprimer un produit de la liste de souhaits

#### POST `/api/wishlist/move-to-cart/{product_id}/`
Déplacer un produit vers le panier

#### GET `/api/wishlist/summary/`
Résumé de la liste de souhaits

## Codes de statut HTTP

- `200 OK`: Requête réussie
- `201 Created`: Ressource créée avec succès
- `400 Bad Request`: Données invalides
- `401 Unauthorized`: Non authentifié
- `403 Forbidden`: Accès refusé
- `404 Not Found`: Ressource non trouvée
- `500 Internal Server Error`: Erreur serveur

## Gestion des erreurs

Les erreurs sont retournées au format JSON :

```json
{
    "error": "Message d'erreur",
    "details": {
        "field_name": ["Erreur spécifique au champ"]
    }
}
```

## Pagination

Les listes sont paginées avec 20 éléments par page par défaut :

```json
{
    "count": 100,
    "next": "http://api.example.com/products/?page=2",
    "previous": null,
    "results": [...]
}
```

## Filtres et recherche

### Filtres de produits
- `category`: ID de catégorie
- `brand`: ID de marque
- `seller`: ID du vendeur
- `status`: Statut du produit
- `is_featured`: Produit vedette
- `min_price`: Prix minimum
- `max_price`: Prix maximum

### Recherche textuelle
- Recherche dans : nom, description, SKU
- Utilise la recherche insensible à la casse

## Sécurité

- Authentification JWT obligatoire pour les actions sensibles
- Validation des données côté serveur
- Protection CSRF
- CORS configuré pour le frontend

## Limites de taux

- 1000 requêtes par heure par utilisateur
- 100 requêtes par minute pour les actions de création/modification

## Support

Pour toute question ou problème, contactez l'équipe de développement.

## Changelog

### Version 1.0.0
- Authentification JWT
- Gestion des utilisateurs (clients, vendeurs, admins)
- CRUD des produits
- Système de commandes complet
- Panier et liste de souhaits
- API de recherche avancée
- Système de coupons
- Documentation complète

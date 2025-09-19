from django.db import models
from apps.accounts.models import User
from apps.products.models import Product


class Wishlist(models.Model):
    """
    Liste de souhaits d'un utilisateur
    """
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='wishlist',
        verbose_name="Utilisateur"
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Liste de souhaits"
        verbose_name_plural = "Listes de souhaits"
    
    def __str__(self):
        return f"Liste de souhaits de {self.user.username}"
    
    @property
    def total_items(self):
        """Nombre total d'articles dans la liste de souhaits"""
        return self.items.count()
    
    @property
    def is_empty(self):
        """Vérifie si la liste de souhaits est vide"""
        return self.items.count() == 0


class WishlistItem(models.Model):
    """
    Article dans la liste de souhaits
    """
    wishlist = models.ForeignKey(
        Wishlist,
        on_delete=models.CASCADE,
        related_name='items',
        verbose_name="Liste de souhaits"
    )
    
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='wishlist_items',
        verbose_name="Utilisateur"
    )
    
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        verbose_name="Produit"
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Article de liste de souhaits"
        verbose_name_plural = "Articles de liste de souhaits"
        unique_together = ['wishlist', 'product']
    
    def __str__(self):
        return f"{self.product.name} dans la liste de {self.user.username}"


class WishlistSession(models.Model):
    """
    Liste de souhaits pour les utilisateurs non connectés (sessions)
    """
    session_key = models.CharField(max_length=40, unique=True, verbose_name="Clé de session")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Liste de souhaits de session"
        verbose_name_plural = "Listes de souhaits de session"
    
    def __str__(self):
        return f"Liste de souhaits session {self.session_key}"


class WishlistSessionItem(models.Model):
    """
    Article dans la liste de souhaits de session
    """
    wishlist_session = models.ForeignKey(
        WishlistSession,
        on_delete=models.CASCADE,
        related_name='items',
        verbose_name="Liste de souhaits de session"
    )
    
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        verbose_name="Produit"
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Article de liste de souhaits de session"
        verbose_name_plural = "Articles de liste de souhaits de session"
        unique_together = ['wishlist_session', 'product']
    
    def __str__(self):
        return f"{self.product.name} dans la liste de session {self.wishlist_session.session_key}"


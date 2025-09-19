from django.db import models
from django.core.validators import MinValueValidator
from apps.accounts.models import User
from apps.products.models import Product, ProductVariant


class Cart(models.Model):
    """
    Panier d'achat d'un utilisateur
    """
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='cart',
        verbose_name="Utilisateur"
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Panier"
        verbose_name_plural = "Paniers"
    
    def __str__(self):
        return f"Panier de {self.user.username}"
    
    @property
    def total_items(self):
        """Nombre total d'articles dans le panier"""
        return self.items.aggregate(total=models.Sum('quantity'))['total'] or 0
    
    @property
    def total_amount(self):
        """Montant total du panier"""
        total = 0
        for item in self.items.all():
            total += item.total_price
        return total
    
    @property
    def is_empty(self):
        """Vérifie si le panier est vide"""
        return self.items.count() == 0


class CartItem(models.Model):
    """
    Article dans le panier
    """
    cart = models.ForeignKey(
        Cart,
        on_delete=models.CASCADE,
        related_name='items',
        verbose_name="Panier"
    )
    
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='cart_items',
        verbose_name="Utilisateur"
    )
    
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        verbose_name="Produit"
    )
    
    variant = models.ForeignKey(
        ProductVariant,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        verbose_name="Variante"
    )
    
    quantity = models.PositiveIntegerField(
        validators=[MinValueValidator(1)],
        verbose_name="Quantité"
    )
    
    unit_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0)],
        verbose_name="Prix unitaire"
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Article de panier"
        verbose_name_plural = "Articles de panier"
        unique_together = ['cart', 'product', 'variant']
    
    def __str__(self):
        variant_text = f" - {self.variant.name}" if self.variant else ""
        return f"{self.product.name}{variant_text} x {self.quantity}"
    
    @property
    def total_price(self):
        """Prix total de cet article"""
        return self.unit_price * self.quantity
    
    def save(self, *args, **kwargs):
        # Utiliser le prix de la variante si disponible, sinon le prix du produit
        if self.variant:
            self.unit_price = self.variant.price
        else:
            self.unit_price = self.product.price
        
        super().save(*args, **kwargs)


class CartSession(models.Model):
    """
    Panier pour les utilisateurs non connectés (sessions)
    """
    session_key = models.CharField(max_length=40, unique=True, verbose_name="Clé de session")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Panier de session"
        verbose_name_plural = "Paniers de session"
    
    def __str__(self):
        return f"Panier session {self.session_key}"


class CartSessionItem(models.Model):
    """
    Article dans le panier de session
    """
    cart_session = models.ForeignKey(
        CartSession,
        on_delete=models.CASCADE,
        related_name='items',
        verbose_name="Panier de session"
    )
    
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        verbose_name="Produit"
    )
    
    variant = models.ForeignKey(
        ProductVariant,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        verbose_name="Variante"
    )
    
    quantity = models.PositiveIntegerField(
        validators=[MinValueValidator(1)],
        verbose_name="Quantité"
    )
    
    unit_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0)],
        verbose_name="Prix unitaire"
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Article de panier de session"
        verbose_name_plural = "Articles de panier de session"
        unique_together = ['cart_session', 'product', 'variant']
    
    def __str__(self):
        variant_text = f" - {self.variant.name}" if self.variant else ""
        return f"{self.product.name}{variant_text} x {self.quantity}"
    
    @property
    def total_price(self):
        """Prix total de cet article"""
        return self.unit_price * self.quantity
    
    def save(self, *args, **kwargs):
        # Utiliser le prix de la variante si disponible, sinon le prix du produit
        if self.variant:
            self.unit_price = self.variant.price
        else:
            self.unit_price = self.product.price
        
        super().save(*args, **kwargs)


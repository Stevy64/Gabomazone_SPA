from django.db import models
from django.core.validators import MinValueValidator
from decimal import Decimal
from apps.accounts.models import User, Address
from apps.products.models import Product, ProductVariant


class Order(models.Model):
    """
    Modèle de commande principale
    """
    STATUS_CHOICES = [
        ('pending', 'En attente'),
        ('confirmed', 'Confirmée'),
        ('processing', 'En cours de traitement'),
        ('shipped', 'Expédiée'),
        ('delivered', 'Livrée'),
        ('cancelled', 'Annulée'),
        ('refunded', 'Remboursée'),
    ]
    
    PAYMENT_STATUS_CHOICES = [
        ('pending', 'En attente'),
        ('paid', 'Payée'),
        ('failed', 'Échouée'),
        ('refunded', 'Remboursée'),
        ('partially_refunded', 'Partiellement remboursée'),
    ]
    
    PAYMENT_METHOD_CHOICES = [
        ('credit_card', 'Carte de crédit'),
        ('debit_card', 'Carte de débit'),
        ('paypal', 'PayPal'),
        ('bank_transfer', 'Virement bancaire'),
        ('cash_on_delivery', 'Paiement à la livraison'),
        ('mobile_money', 'Mobile Money'),
    ]
    
    # Informations de base
    order_number = models.CharField(max_length=20, unique=True, verbose_name="Numéro de commande")
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='orders',
        verbose_name="Client"
    )
    
    # Statuts
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending',
        verbose_name="Statut"
    )
    payment_status = models.CharField(
        max_length=20,
        choices=PAYMENT_STATUS_CHOICES,
        default='pending',
        verbose_name="Statut de paiement"
    )
    
    # Adresses
    billing_address = models.ForeignKey(
        Address,
        on_delete=models.PROTECT,
        related_name='billing_orders',
        verbose_name="Adresse de facturation"
    )
    shipping_address = models.ForeignKey(
        Address,
        on_delete=models.PROTECT,
        related_name='shipping_orders',
        verbose_name="Adresse de livraison"
    )
    
    # Montants
    subtotal = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.00'))],
        verbose_name="Sous-total"
    )
    tax_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=Decimal('0.00'),
        validators=[MinValueValidator(Decimal('0.00'))],
        verbose_name="Montant des taxes"
    )
    shipping_cost = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=Decimal('0.00'),
        validators=[MinValueValidator(Decimal('0.00'))],
        verbose_name="Coût de livraison"
    )
    discount_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=Decimal('0.00'),
        validators=[MinValueValidator(Decimal('0.00'))],
        verbose_name="Montant de la remise"
    )
    total_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.00'))],
        verbose_name="Montant total"
    )
    
    # Paiement
    payment_method = models.CharField(
        max_length=20,
        choices=PAYMENT_METHOD_CHOICES,
        verbose_name="Méthode de paiement"
    )
    payment_reference = models.CharField(
        max_length=100,
        blank=True,
        verbose_name="Référence de paiement"
    )
    payment_date = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name="Date de paiement"
    )
    
    # Livraison
    tracking_number = models.CharField(
        max_length=100,
        blank=True,
        verbose_name="Numéro de suivi"
    )
    shipping_company = models.CharField(
        max_length=100,
        blank=True,
        verbose_name="Compagnie de livraison"
    )
    estimated_delivery = models.DateField(
        null=True,
        blank=True,
        verbose_name="Livraison estimée"
    )
    delivered_at = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name="Livrée le"
    )
    
    # Notes et commentaires
    notes = models.TextField(
        blank=True,
        verbose_name="Notes internes"
    )
    customer_notes = models.TextField(
        blank=True,
        verbose_name="Notes du client"
    )
    
    # Métadonnées
    ip_address = models.GenericIPAddressField(
        null=True,
        blank=True,
        verbose_name="Adresse IP"
    )
    user_agent = models.TextField(
        blank=True,
        verbose_name="User Agent"
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Commande"
        verbose_name_plural = "Commandes"
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Commande {self.order_number}"
    
    def save(self, *args, **kwargs):
        if not self.order_number:
            self.order_number = self.generate_order_number()
        super().save(*args, **kwargs)
    
    def generate_order_number(self):
        """
        Génère un numéro de commande unique
        """
        import uuid
        return f"GABO-{uuid.uuid4().hex[:8].upper()}"
    
    @property
    def is_paid(self):
        return self.payment_status == 'paid'
    
    @property
    def can_be_cancelled(self):
        return self.status in ['pending', 'confirmed', 'processing']
    
    @property
    def can_be_refunded(self):
        return self.status in ['delivered'] and self.payment_status == 'paid'


class OrderItem(models.Model):
    """
    Articles d'une commande
    """
    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name='items',
        verbose_name="Commande"
    )
    
    product = models.ForeignKey(
        Product,
        on_delete=models.PROTECT,
        verbose_name="Produit"
    )
    
    variant = models.ForeignKey(
        ProductVariant,
        on_delete=models.PROTECT,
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
        validators=[MinValueValidator(Decimal('0.00'))],
        verbose_name="Prix unitaire"
    )
    
    total_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.00'))],
        verbose_name="Prix total"
    )
    
    # Informations au moment de la commande
    product_name = models.CharField(max_length=200, verbose_name="Nom du produit")
    product_sku = models.CharField(max_length=100, verbose_name="SKU du produit")
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Article de commande"
        verbose_name_plural = "Articles de commande"
        unique_together = ['order', 'product', 'variant']
    
    def __str__(self):
        return f"{self.product_name} x {self.quantity}"
    
    def save(self, *args, **kwargs):
        # Sauvegarder les informations du produit au moment de la commande
        self.product_name = self.product.name
        self.product_sku = self.product.sku
        self.total_price = self.unit_price * self.quantity
        super().save(*args, **kwargs)


class OrderStatusHistory(models.Model):
    """
    Historique des changements de statut des commandes
    """
    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name='status_history',
        verbose_name="Commande"
    )
    
    old_status = models.CharField(
        max_length=20,
        choices=Order.STATUS_CHOICES,
        verbose_name="Ancien statut"
    )
    
    new_status = models.CharField(
        max_length=20,
        choices=Order.STATUS_CHOICES,
        verbose_name="Nouveau statut"
    )
    
    changed_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name="Modifié par"
    )
    
    reason = models.TextField(
        blank=True,
        verbose_name="Raison du changement"
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Historique de statut"
        verbose_name_plural = "Historiques de statut"
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.order.order_number}: {self.old_status} → {self.new_status}"


class Coupon(models.Model):
    """
    Système de coupons de réduction
    """
    TYPE_CHOICES = [
        ('percentage', 'Pourcentage'),
        ('fixed', 'Montant fixe'),
    ]
    
    code = models.CharField(max_length=50, unique=True, verbose_name="Code")
    description = models.TextField(verbose_name="Description")
    
    coupon_type = models.CharField(
        max_length=20,
        choices=TYPE_CHOICES,
        verbose_name="Type de coupon"
    )
    
    value = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.00'))],
        verbose_name="Valeur"
    )
    
    minimum_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[MinValueValidator(Decimal('0.00'))],
        verbose_name="Montant minimum"
    )
    
    maximum_discount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[MinValueValidator(Decimal('0.00'))],
        verbose_name="Remise maximum"
    )
    
    usage_limit = models.PositiveIntegerField(
        null=True,
        blank=True,
        verbose_name="Limite d'utilisation"
    )
    
    used_count = models.PositiveIntegerField(
        default=0,
        verbose_name="Nombre d'utilisations"
    )
    
    is_active = models.BooleanField(default=True, verbose_name="Actif")
    
    valid_from = models.DateTimeField(verbose_name="Valide à partir de")
    valid_until = models.DateTimeField(verbose_name="Valide jusqu'au")
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Coupon"
        verbose_name_plural = "Coupons"
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Coupon {self.code}"
    
    @property
    def is_valid(self):
        from django.utils import timezone
        now = timezone.now()
        return (
            self.is_active and
            self.valid_from <= now <= self.valid_until and
            (self.usage_limit is None or self.used_count < self.usage_limit)
        )
    
    def can_be_used_by(self, user, order_amount):
        """
        Vérifie si le coupon peut être utilisé par un utilisateur
        """
        if not self.is_valid:
            return False
        
        if self.minimum_amount and order_amount < self.minimum_amount:
            return False
        
        return True


class OrderCoupon(models.Model):
    """
    Coupons appliqués aux commandes
    """
    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name='applied_coupons',
        verbose_name="Commande"
    )
    
    coupon = models.ForeignKey(
        Coupon,
        on_delete=models.PROTECT,
        verbose_name="Coupon"
    )
    
    discount_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.00'))],
        verbose_name="Montant de la remise"
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Coupon de commande"
        verbose_name_plural = "Coupons de commande"
        unique_together = ['order', 'coupon']
    
    def __str__(self):
        return f"{self.order.order_number} - {self.coupon.code}"


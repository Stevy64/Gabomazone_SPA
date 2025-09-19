from django.db import models
from django.core.validators import MinValueValidator
from decimal import Decimal
from apps.accounts.models import User
from apps.orders.models import Order


class PaymentMethod(models.Model):
    """
    Méthodes de paiement disponibles
    """
    PAYMENT_TYPES = [
        ('stripe', 'Stripe'),
        ('paypal', 'PayPal'),
        ('airtel_money', 'Airtel Money'),
        ('cash_on_delivery', 'Paiement à la livraison'),
        ('bank_transfer', 'Virement bancaire'),
        ('mobile_money', 'Mobile Money'),
    ]
    
    name = models.CharField(max_length=100, verbose_name="Nom")
    type = models.CharField(max_length=20, choices=PAYMENT_TYPES, verbose_name="Type")
    is_active = models.BooleanField(default=True, verbose_name="Actif")
    is_online = models.BooleanField(default=True, verbose_name="Paiement en ligne")
    processing_fee_percentage = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=Decimal('0.00'),
        validators=[MinValueValidator(Decimal('0.00'))],
        verbose_name="Frais de traitement (%)"
    )
    processing_fee_fixed = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=Decimal('0.00'),
        validators=[MinValueValidator(Decimal('0.00'))],
        verbose_name="Frais fixes (€)"
    )
    min_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[MinValueValidator(Decimal('0.00'))],
        verbose_name="Montant minimum"
    )
    max_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[MinValueValidator(Decimal('0.00'))],
        verbose_name="Montant maximum"
    )
    icon = models.CharField(max_length=100, blank=True, verbose_name="Icône")
    description = models.TextField(blank=True, verbose_name="Description")
    instructions = models.TextField(blank=True, verbose_name="Instructions")
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Méthode de paiement"
        verbose_name_plural = "Méthodes de paiement"
        ordering = ['name']
    
    def __str__(self):
        return self.name


class Payment(models.Model):
    """
    Paiements des commandes
    """
    STATUS_CHOICES = [
        ('pending', 'En attente'),
        ('processing', 'En cours de traitement'),
        ('completed', 'Terminé'),
        ('failed', 'Échoué'),
        ('cancelled', 'Annulé'),
        ('refunded', 'Remboursé'),
        ('partially_refunded', 'Partiellement remboursé'),
    ]
    
    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name='payments',
        verbose_name="Commande"
    )
    
    payment_method = models.ForeignKey(
        PaymentMethod,
        on_delete=models.PROTECT,
        verbose_name="Méthode de paiement"
    )
    
    amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.01'))],
        verbose_name="Montant"
    )
    
    processing_fee = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=Decimal('0.00'),
        validators=[MinValueValidator(Decimal('0.00'))],
        verbose_name="Frais de traitement"
    )
    
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending',
        verbose_name="Statut"
    )
    
    # Informations de transaction
    transaction_id = models.CharField(
        max_length=200,
        blank=True,
        verbose_name="ID de transaction"
    )
    
    gateway_reference = models.CharField(
        max_length=200,
        blank=True,
        verbose_name="Référence de la passerelle"
    )
    
    gateway_response = models.JSONField(
        default=dict,
        verbose_name="Réponse de la passerelle"
    )
    
    # Informations de remboursement
    refund_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=Decimal('0.00'),
        validators=[MinValueValidator(Decimal('0.00'))],
        verbose_name="Montant remboursé"
    )
    
    refund_reason = models.TextField(
        blank=True,
        verbose_name="Raison du remboursement"
    )
    
    refunded_at = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name="Remboursé le"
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
    
    notes = models.TextField(
        blank=True,
        verbose_name="Notes internes"
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Paiement"
        verbose_name_plural = "Paiements"
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Paiement {self.transaction_id or self.id} - {self.order.order_number}"
    
    @property
    def is_successful(self):
        return self.status == 'completed'
    
    @property
    def is_pending(self):
        return self.status in ['pending', 'processing']
    
    @property
    def is_failed(self):
        return self.status in ['failed', 'cancelled']
    
    @property
    def can_be_refunded(self):
        return self.status == 'completed' and self.refund_amount < self.amount


class PaymentWebhook(models.Model):
    """
    Webhooks des passerelles de paiement
    """
    payment_method = models.ForeignKey(
        PaymentMethod,
        on_delete=models.CASCADE,
        verbose_name="Méthode de paiement"
    )
    
    event_type = models.CharField(max_length=100, verbose_name="Type d'événement")
    event_id = models.CharField(max_length=200, unique=True, verbose_name="ID de l'événement")
    
    payload = models.JSONField(verbose_name="Données reçues")
    
    processed = models.BooleanField(default=False, verbose_name="Traité")
    processing_error = models.TextField(blank=True, verbose_name="Erreur de traitement")
    
    created_at = models.DateTimeField(auto_now_add=True)
    processed_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        verbose_name = "Webhook de paiement"
        verbose_name_plural = "Webhooks de paiement"
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Webhook {self.event_type} - {self.event_id}"


class PaymentRefund(models.Model):
    """
    Remboursements de paiements
    """
    payment = models.ForeignKey(
        Payment,
        on_delete=models.CASCADE,
        related_name='refunds',
        verbose_name="Paiement"
    )
    
    amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.01'))],
        verbose_name="Montant"
    )
    
    reason = models.TextField(verbose_name="Raison")
    
    status = models.CharField(
        max_length=20,
        choices=[
            ('pending', 'En attente'),
            ('processing', 'En cours'),
            ('completed', 'Terminé'),
            ('failed', 'Échoué'),
        ],
        default='pending',
        verbose_name="Statut"
    )
    
    refund_id = models.CharField(
        max_length=200,
        blank=True,
        verbose_name="ID de remboursement"
    )
    
    gateway_response = models.JSONField(
        default=dict,
        verbose_name="Réponse de la passerelle"
    )
    
    processed_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name="Traité par"
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Remboursement"
        verbose_name_plural = "Remboursements"
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Remboursement {self.refund_id or self.id} - {self.amount}€"

from django.contrib.auth.models import AbstractUser
from django.db import models
from django.core.validators import RegexValidator


class User(AbstractUser):
    """
    Modèle utilisateur personnalisé avec différents types de profils
    """
    USER_TYPE_CHOICES = [
        ('customer', 'Client'),
        ('seller', 'Vendeur'),
        ('admin', 'Super Admin'),
    ]
    
    user_type = models.CharField(
        max_length=20,
        choices=USER_TYPE_CHOICES,
        default='customer',
        verbose_name="Type d'utilisateur"
    )
    
    phone_regex = RegexValidator(
        regex=r'^\+?1?\d{9,15}$',
        message="Le numéro de téléphone doit être au format: '+999999999'. Jusqu'à 15 chiffres autorisés."
    )
    phone_number = models.CharField(
        validators=[phone_regex],
        max_length=17,
        blank=True,
        verbose_name="Numéro de téléphone"
    )
    
    profile_picture = models.ImageField(
        upload_to='profiles/',
        blank=True,
        null=True,
        verbose_name="Photo de profil"
    )
    
    date_of_birth = models.DateField(
        blank=True,
        null=True,
        verbose_name="Date de naissance"
    )
    
    is_verified = models.BooleanField(
        default=False,
        verbose_name="Compte vérifié"
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Utilisateur"
        verbose_name_plural = "Utilisateurs"
    
    def __str__(self):
        return f"{self.username} ({self.get_user_type_display()})"


class CustomerProfile(models.Model):
    """
    Profil spécifique aux clients
    """
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='customer_profile'
    )
    
    address = models.TextField(
        blank=True,
        verbose_name="Adresse"
    )
    
    city = models.CharField(
        max_length=100,
        blank=True,
        verbose_name="Ville"
    )
    
    postal_code = models.CharField(
        max_length=20,
        blank=True,
        verbose_name="Code postal"
    )
    
    country = models.CharField(
        max_length=100,
        blank=True,
        verbose_name="Pays"
    )
    
    preferred_language = models.CharField(
        max_length=10,
        default='fr',
        choices=[
            ('fr', 'Français'),
            ('en', 'English'),
            ('es', 'Español'),
        ],
        verbose_name="Langue préférée"
    )
    
    newsletter_subscription = models.BooleanField(
        default=True,
        verbose_name="Abonnement newsletter"
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Profil Client"
        verbose_name_plural = "Profils Clients"
    
    def __str__(self):
        return f"Profil de {self.user.username}"


class SellerProfile(models.Model):
    """
    Profil spécifique aux vendeurs
    """
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='seller_profile'
    )
    
    business_name = models.CharField(
        max_length=200,
        verbose_name="Nom de l'entreprise"
    )
    
    business_description = models.TextField(
        blank=True,
        verbose_name="Description de l'entreprise"
    )
    
    business_address = models.TextField(
        verbose_name="Adresse de l'entreprise"
    )
    
    business_city = models.CharField(
        max_length=100,
        verbose_name="Ville"
    )
    
    business_postal_code = models.CharField(
        max_length=20,
        verbose_name="Code postal"
    )
    
    business_country = models.CharField(
        max_length=100,
        verbose_name="Pays"
    )
    
    tax_id = models.CharField(
        max_length=50,
        blank=True,
        verbose_name="Numéro de TVA"
    )
    
    business_phone = models.CharField(
        max_length=17,
        blank=True,
        verbose_name="Téléphone de l'entreprise"
    )
    
    business_email = models.EmailField(
        blank=True,
        verbose_name="Email de l'entreprise"
    )
    
    website = models.URLField(
        blank=True,
        verbose_name="Site web"
    )
    
    is_approved = models.BooleanField(
        default=False,
        verbose_name="Vendeur approuvé"
    )
    
    commission_rate = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=5.00,
        verbose_name="Taux de commission (%)"
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Profil Vendeur"
        verbose_name_plural = "Profils Vendeurs"
    
    def __str__(self):
        return f"Vendeur: {self.business_name}"


class Address(models.Model):
    """
    Adresses des utilisateurs
    """
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='addresses'
    )
    
    title = models.CharField(
        max_length=100,
        verbose_name="Titre de l'adresse"
    )
    
    first_name = models.CharField(
        max_length=100,
        verbose_name="Prénom"
    )
    
    last_name = models.CharField(
        max_length=100,
        verbose_name="Nom"
    )
    
    address_line_1 = models.CharField(
        max_length=200,
        verbose_name="Adresse ligne 1"
    )
    
    address_line_2 = models.CharField(
        max_length=200,
        blank=True,
        verbose_name="Adresse ligne 2"
    )
    
    city = models.CharField(
        max_length=100,
        verbose_name="Ville"
    )
    
    postal_code = models.CharField(
        max_length=20,
        verbose_name="Code postal"
    )
    
    country = models.CharField(
        max_length=100,
        verbose_name="Pays"
    )
    
    phone_number = models.CharField(
        max_length=17,
        blank=True,
        verbose_name="Numéro de téléphone"
    )
    
    is_default = models.BooleanField(
        default=False,
        verbose_name="Adresse par défaut"
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Adresse"
        verbose_name_plural = "Adresses"
        ordering = ['-is_default', '-created_at']
    
    def __str__(self):
        return f"{self.title} - {self.first_name} {self.last_name}"
    
    def save(self, *args, **kwargs):
        # S'assurer qu'une seule adresse par défaut par utilisateur
        if self.is_default:
            Address.objects.filter(user=self.user, is_default=True).update(is_default=False)
        super().save(*args, **kwargs)


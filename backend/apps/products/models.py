from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from apps.accounts.models import User


class Category(models.Model):
    """
    Catégorie de produits
    """
    name = models.CharField(max_length=100, verbose_name="Nom de la catégorie")
    slug = models.SlugField(unique=True, verbose_name="Slug")
    description = models.TextField(blank=True, verbose_name="Description")
    image = models.ImageField(upload_to='categories/', blank=True, null=True, verbose_name="Image")
    parent = models.ForeignKey(
        'self',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='children',
        verbose_name="Catégorie parente"
    )
    is_active = models.BooleanField(default=True, verbose_name="Active")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Catégorie"
        verbose_name_plural = "Catégories"
        ordering = ['name']
    
    def __str__(self):
        return self.name


class Brand(models.Model):
    """
    Marque de produits
    """
    name = models.CharField(max_length=100, verbose_name="Nom de la marque")
    slug = models.SlugField(unique=True, verbose_name="Slug")
    description = models.TextField(blank=True, verbose_name="Description")
    logo = models.ImageField(upload_to='brands/', blank=True, null=True, verbose_name="Logo")
    website = models.URLField(blank=True, verbose_name="Site web")
    is_active = models.BooleanField(default=True, verbose_name="Active")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Marque"
        verbose_name_plural = "Marques"
        ordering = ['name']
    
    def __str__(self):
        return self.name


class Product(models.Model):
    """
    Modèle de produit
    """
    STATUS_CHOICES = [
        ('draft', 'Brouillon'),
        ('active', 'Actif'),
        ('inactive', 'Inactif'),
        ('out_of_stock', 'Rupture de stock'),
    ]
    
    seller = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='products',
        verbose_name="Vendeur"
    )
    
    name = models.CharField(max_length=200, verbose_name="Nom du produit")
    slug = models.SlugField(unique=True, verbose_name="Slug")
    description = models.TextField(verbose_name="Description")
    short_description = models.TextField(max_length=500, blank=True, verbose_name="Description courte")
    
    category = models.ForeignKey(
        Category,
        on_delete=models.CASCADE,
        related_name='products',
        verbose_name="Catégorie"
    )
    
    brand = models.ForeignKey(
        Brand,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='products',
        verbose_name="Marque"
    )
    
    sku = models.CharField(max_length=100, unique=True, verbose_name="SKU")
    
    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0)],
        verbose_name="Prix"
    )
    
    compare_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[MinValueValidator(0)],
        verbose_name="Prix de comparaison"
    )
    
    cost_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[MinValueValidator(0)],
        verbose_name="Prix de revient"
    )
    
    stock_quantity = models.PositiveIntegerField(default=0, verbose_name="Quantité en stock")
    min_stock_level = models.PositiveIntegerField(default=0, verbose_name="Niveau de stock minimum")
    
    weight = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[MinValueValidator(0)],
        verbose_name="Poids (kg)"
    )
    
    dimensions = models.CharField(
        max_length=100,
        blank=True,
        verbose_name="Dimensions (L x l x H)"
    )
    
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='draft',
        verbose_name="Statut"
    )
    
    is_featured = models.BooleanField(default=False, verbose_name="Produit vedette")
    is_digital = models.BooleanField(default=False, verbose_name="Produit numérique")
    
    meta_title = models.CharField(max_length=200, blank=True, verbose_name="Meta titre")
    meta_description = models.TextField(blank=True, verbose_name="Meta description")
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Produit"
        verbose_name_plural = "Produits"
        ordering = ['-created_at']
    
    def __str__(self):
        return self.name
    
    @property
    def is_in_stock(self):
        return self.stock_quantity > 0
    
    @property
    def discount_percentage(self):
        if self.compare_price and self.compare_price > self.price:
            return round(((self.compare_price - self.price) / self.compare_price) * 100, 2)
        return 0


class ProductImage(models.Model):
    """
    Images des produits
    """
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name='images',
        verbose_name="Produit"
    )
    
    image = models.ImageField(upload_to='products/', verbose_name="Image")
    alt_text = models.CharField(max_length=200, blank=True, verbose_name="Texte alternatif")
    is_primary = models.BooleanField(default=False, verbose_name="Image principale")
    sort_order = models.PositiveIntegerField(default=0, verbose_name="Ordre de tri")
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Image de produit"
        verbose_name_plural = "Images de produits"
        ordering = ['sort_order', 'created_at']
    
    def __str__(self):
        return f"{self.product.name} - Image {self.id}"
    
    def save(self, *args, **kwargs):
        # S'assurer qu'une seule image principale par produit
        if self.is_primary:
            ProductImage.objects.filter(product=self.product, is_primary=True).update(is_primary=False)
        super().save(*args, **kwargs)


class ProductVariant(models.Model):
    """
    Variantes de produits (couleur, taille, etc.)
    """
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name='variants',
        verbose_name="Produit"
    )
    
    name = models.CharField(max_length=100, verbose_name="Nom de la variante")
    sku = models.CharField(max_length=100, unique=True, verbose_name="SKU")
    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0)],
        verbose_name="Prix"
    )
    stock_quantity = models.PositiveIntegerField(default=0, verbose_name="Quantité en stock")
    
    # Attributs de la variante (couleur, taille, etc.)
    attributes = models.JSONField(default=dict, verbose_name="Attributs")
    
    is_active = models.BooleanField(default=True, verbose_name="Active")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Variante de produit"
        verbose_name_plural = "Variantes de produits"
        unique_together = ['product', 'name']
    
    def __str__(self):
        return f"{self.product.name} - {self.name}"


class ProductReview(models.Model):
    """
    Avis sur les produits
    """
    RATING_CHOICES = [
        (1, '1 étoile'),
        (2, '2 étoiles'),
        (3, '3 étoiles'),
        (4, '4 étoiles'),
        (5, '5 étoiles'),
    ]
    
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name='reviews',
        verbose_name="Produit"
    )
    
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='product_reviews',
        verbose_name="Utilisateur"
    )
    
    rating = models.PositiveIntegerField(
        choices=RATING_CHOICES,
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        verbose_name="Note"
    )
    
    title = models.CharField(max_length=200, verbose_name="Titre de l'avis")
    comment = models.TextField(verbose_name="Commentaire")
    
    is_verified_purchase = models.BooleanField(default=False, verbose_name="Achat vérifié")
    is_approved = models.BooleanField(default=True, verbose_name="Approuvé")
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Avis de produit"
        verbose_name_plural = "Avis de produits"
        unique_together = ['product', 'user']
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.product.name} - {self.user.username} ({self.rating} étoiles)"


class ProductAttribute(models.Model):
    """
    Attributs de produits (couleur, taille, matériau, etc.)
    """
    name = models.CharField(max_length=100, verbose_name="Nom de l'attribut")
    slug = models.SlugField(unique=True, verbose_name="Slug")
    description = models.TextField(blank=True, verbose_name="Description")
    is_required = models.BooleanField(default=False, verbose_name="Requis")
    is_filterable = models.BooleanField(default=True, verbose_name="Filtrable")
    sort_order = models.PositiveIntegerField(default=0, verbose_name="Ordre de tri")
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Attribut de produit"
        verbose_name_plural = "Attributs de produits"
        ordering = ['sort_order', 'name']
    
    def __str__(self):
        return self.name


class ProductAttributeValue(models.Model):
    """
    Valeurs des attributs de produits
    """
    attribute = models.ForeignKey(
        ProductAttribute,
        on_delete=models.CASCADE,
        related_name='values',
        verbose_name="Attribut"
    )
    
    value = models.CharField(max_length=200, verbose_name="Valeur")
    color_code = models.CharField(max_length=7, blank=True, verbose_name="Code couleur (hex)")
    sort_order = models.PositiveIntegerField(default=0, verbose_name="Ordre de tri")
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Valeur d'attribut"
        verbose_name_plural = "Valeurs d'attributs"
        unique_together = ['attribute', 'value']
        ordering = ['sort_order', 'value']
    
    def __str__(self):
        return f"{self.attribute.name}: {self.value}"


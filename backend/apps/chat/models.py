from django.db import models
from apps.accounts.models import User


class ChatRoom(models.Model):
    """
    Salles de chat
    """
    ROOM_TYPES = [
        ('support', 'Support client'),
        ('seller', 'Vendeur'),
        ('admin', 'Administration'),
        ('general', 'Général'),
    ]
    
    name = models.CharField(max_length=200, verbose_name="Nom de la salle")
    type = models.CharField(
        max_length=20,
        choices=ROOM_TYPES,
        default='support',
        verbose_name="Type de salle"
    )
    
    description = models.TextField(blank=True, verbose_name="Description")
    
    # Participants
    participants = models.ManyToManyField(
        User,
        related_name='chat_rooms',
        verbose_name="Participants"
    )
    
    # Modérateurs
    moderators = models.ManyToManyField(
        User,
        related_name='moderated_rooms',
        blank=True,
        verbose_name="Modérateurs"
    )
    
    # Configuration
    is_active = models.BooleanField(default=True, verbose_name="Active")
    is_public = models.BooleanField(default=False, verbose_name="Publique")
    max_participants = models.PositiveIntegerField(
        null=True,
        blank=True,
        verbose_name="Nombre maximum de participants"
    )
    
    # Métadonnées
    created_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='created_rooms',
        verbose_name="Créé par"
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Salle de chat"
        verbose_name_plural = "Salles de chat"
        ordering = ['-created_at']
    
    def __str__(self):
        return self.name


class ChatMessage(models.Model):
    """
    Messages de chat
    """
    MESSAGE_TYPES = [
        ('text', 'Texte'),
        ('image', 'Image'),
        ('file', 'Fichier'),
        ('system', 'Système'),
        ('order', 'Commande'),
        ('product', 'Produit'),
    ]
    
    room = models.ForeignKey(
        ChatRoom,
        on_delete=models.CASCADE,
        related_name='messages',
        verbose_name="Salle de chat"
    )
    
    sender = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='sent_messages',
        verbose_name="Expéditeur"
    )
    
    message_type = models.CharField(
        max_length=20,
        choices=MESSAGE_TYPES,
        default='text',
        verbose_name="Type de message"
    )
    
    content = models.TextField(verbose_name="Contenu")
    
    # Pour les messages de type image/file
    attachment = models.FileField(
        upload_to='chat/attachments/',
        null=True,
        blank=True,
        verbose_name="Pièce jointe"
    )
    
    # Pour les messages de type order/product
    related_order = models.ForeignKey(
        'orders.Order',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name="Commande liée"
    )
    
    related_product = models.ForeignKey(
        'products.Product',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name="Produit lié"
    )
    
    # Statut du message
    is_edited = models.BooleanField(default=False, verbose_name="Modifié")
    is_deleted = models.BooleanField(default=False, verbose_name="Supprimé")
    
    # Réactions
    reactions = models.JSONField(
        default=dict,
        verbose_name="Réactions"
    )
    
    # Métadonnées
    ip_address = models.GenericIPAddressField(
        null=True,
        blank=True,
        verbose_name="Adresse IP"
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Message de chat"
        verbose_name_plural = "Messages de chat"
        ordering = ['created_at']
    
    def __str__(self):
        return f"{self.sender.username}: {self.content[:50]}..."


class ChatParticipant(models.Model):
    """
    Participants aux salles de chat avec statut
    """
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        verbose_name="Utilisateur"
    )
    
    room = models.ForeignKey(
        ChatRoom,
        on_delete=models.CASCADE,
        verbose_name="Salle de chat"
    )
    
    # Statut de participation
    is_online = models.BooleanField(default=False, verbose_name="En ligne")
    last_seen = models.DateTimeField(null=True, blank=True, verbose_name="Dernière connexion")
    
    # Notifications
    is_muted = models.BooleanField(default=False, verbose_name="Sourdine")
    notifications_enabled = models.BooleanField(default=True, verbose_name="Notifications activées")
    
    # Rôles
    is_moderator = models.BooleanField(default=False, verbose_name="Modérateur")
    is_admin = models.BooleanField(default=False, verbose_name="Administrateur")
    
    joined_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Participant au chat"
        verbose_name_plural = "Participants au chat"
        unique_together = ['user', 'room']
    
    def __str__(self):
        return f"{self.user.username} dans {self.room.name}"


class ChatNotification(models.Model):
    """
    Notifications de chat
    """
    NOTIFICATION_TYPES = [
        ('message', 'Nouveau message'),
        ('mention', 'Mention'),
        ('room_invite', 'Invitation à une salle'),
        ('moderator_action', 'Action de modération'),
    ]
    
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='chat_notifications',
        verbose_name="Utilisateur"
    )
    
    room = models.ForeignKey(
        ChatRoom,
        on_delete=models.CASCADE,
        verbose_name="Salle de chat"
    )
    
    message = models.ForeignKey(
        ChatMessage,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        verbose_name="Message"
    )
    
    notification_type = models.CharField(
        max_length=20,
        choices=NOTIFICATION_TYPES,
        verbose_name="Type de notification"
    )
    
    title = models.CharField(max_length=200, verbose_name="Titre")
    content = models.TextField(verbose_name="Contenu")
    
    is_read = models.BooleanField(default=False, verbose_name="Lu")
    is_sent = models.BooleanField(default=False, verbose_name="Envoyé")
    
    created_at = models.DateTimeField(auto_now_add=True)
    read_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        verbose_name = "Notification de chat"
        verbose_name_plural = "Notifications de chat"
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Notification pour {self.user.username}: {self.title}"

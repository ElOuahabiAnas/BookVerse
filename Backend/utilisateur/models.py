# utilisateur/models.py
from django.contrib.auth.base_user import BaseUserManager
from django.contrib.auth.models import AbstractUser, PermissionsMixin
from django.db import models

class CustomUserAccountManager(BaseUserManager):
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError("Users must have an email address")
        user = self.model(email=self.normalize_email(email), **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self,email, password, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('is_active', True)
        return self.create_user(email, password, **extra_fields)

class Utilisateur(AbstractUser, PermissionsMixin):
    from django.core.validators import EmailValidator

    email = models.EmailField(
        unique=True,
        validators=[EmailValidator(message="Veuillez entrer une adresse email valide.")],
    )
    first_name = models.CharField(max_length=50, blank=True)
    last_name = models.CharField(max_length=50, blank=True)
    description = models.TextField(null=True, blank=True)
    image = models.CharField(max_length=255, null=True, blank=True)
    from django.core.validators import RegexValidator
    telephone = models.CharField(
        max_length=11,
        null=True,
        blank=True,
        validators=[
            RegexValidator(
                regex=r'^\d{10,11}$',
                message="Le numéro de téléphone doit contenir 10 ou 11 chiffres.",
            )
        ],
    )
    adresse = models.CharField(max_length=255, null=True, blank=True)
    isLinkedToBank = models.BooleanField(default=False)

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username', 'first_name', 'last_name']

    class Meta:
        db_table = "Utilisateur"  # Rename the database table

    @staticmethod
    def get_attributes():
        return [field.name for field in Utilisateur._meta.fields]
    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'first_name': self.first_name,
            'last_name': self.last_name,
            'is_active': self.is_active,
            'is_staff': self.is_staff,
            'is_superuser': self.is_superuser,
            'last_login': self.last_login.strftime('%Y-%m-%d %H:%M:%S') if self.last_login else None,  # Added field from AbstractUser
            'date_joined': self.date_joined.strftime('%Y-%m-%d %H:%M:%S'),
            'description': self.description,
            'image': self.image,
            'telephone': self.telephone,
            'adresse': self.adresse,
            'islinkedToBank': self.isLinkedToBank
        }

    @classmethod
    def serialize_to_json(cls, query):
        return [user.to_dict() for user in query]

class Demande(models.Model):
    utilisateur = models.ForeignKey('utilisateur.Utilisateur', on_delete=models.CASCADE, related_name='demandes')
    livre = models.ForeignKey('livre.Livre', on_delete=models.CASCADE, related_name='demandes')
    date_demande = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'demande'
    @staticmethod
    def get_attributes():
        return [field.name for field in Demande._meta.fields]

    def to_dict(self):
        return {
            'id': self.id,
            'utilisateur_id': self.utilisateur.id,
            'livre_id': self.livre.id,
            'date_demande': self.date_demande.strftime('%Y-%m-%d %H:%M:%S'),
        }

    @classmethod
    def serialize_to_json(cls, query):
        return [demande.to_dict() for demande in query]
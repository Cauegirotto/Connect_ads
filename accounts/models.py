"""
accounts/models.py — Usuário customizado da plataforma ConnectAds.
"""

from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db import models

from core.models import TimeStampedModel


class UserManager(BaseUserManager):
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError("O e-mail é obrigatório.")
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("role", User.Role.ADMIN)
        return self.create_user(email, password, **extra_fields)


class User(AbstractBaseUser, PermissionsMixin, TimeStampedModel):
    """
    Usuário central da plataforma.
    Cada usuário tem um role: empresa, divulgador ou admin.
    """

    class Role(models.TextChoices):
        COMPANY = "company", "Empresa"
        PROMOTER = "promoter", "Divulgador"
        ADMIN = "admin", "Administrador"

    email = models.EmailField(unique=True, verbose_name="E-mail")
    full_name = models.CharField(max_length=150, verbose_name="Nome completo")
    role = models.CharField(
        max_length=20,
        choices=Role.choices,
        verbose_name="Papel",
    )

    is_active = models.BooleanField(default=True, verbose_name="Ativo")
    is_staff = models.BooleanField(default=False, verbose_name="Staff")
    is_verified = models.BooleanField(default=False, verbose_name="Verificado")

    avatar = models.ImageField(
        upload_to="avatars/",
        null=True,
        blank=True,
        verbose_name="Avatar",
    )

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["full_name", "role"]

    objects = UserManager()

    class Meta:
        verbose_name = "Usuário"
        verbose_name_plural = "Usuários"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.full_name} <{self.email}>"

    @property
    def is_company(self):
        return self.role == self.Role.COMPANY

    @property
    def is_promoter(self):
        return self.role == self.Role.PROMOTER

    @property
    def is_admin_user(self):
        return self.role == self.Role.ADMIN

    def get_profile(self):
        """Retorna o perfil associado ao papel do usuário."""
        if self.is_company:
            return getattr(self, "company_profile", None)
        if self.is_promoter:
            return getattr(self, "promoter_profile", None)
        return None

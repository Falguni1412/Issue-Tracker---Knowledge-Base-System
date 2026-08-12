from django.contrib.auth.models import AbstractUser
from django.db import models


class Role(models.TextChoices):
    ADMIN = 'admin', 'Admin'
    DEVELOPER = 'developer', 'Developer'
    SUPPORT = 'support', 'Support Engineer'
    VIEWER = 'viewer', 'Viewer'


class User(AbstractUser):
    """
    Extended user model with role-based access control, avatar, and team info.
    """
    email = models.EmailField(unique=True)
    role = models.CharField(max_length=20, choices=Role.choices, default=Role.SUPPORT)
    avatar = models.ImageField(upload_to='avatars/', null=True, blank=True)
    bio = models.TextField(blank=True)
    department = models.CharField(max_length=100, blank=True)
    phone = models.CharField(max_length=20, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username', 'first_name', 'last_name']

    class Meta:
        db_table = 'users'
        ordering = ['first_name', 'last_name']
        indexes = [
            models.Index(fields=['email']),
            models.Index(fields=['role']),
            models.Index(fields=['is_active']),
        ]

    def __str__(self):
        return f"{self.get_full_name()} ({self.email})"

    @property
    def full_name(self):
        return self.get_full_name() or self.username

    @property
    def avatar_url(self):
        if self.avatar:
            return self.avatar.url
        initials = (self.first_name[:1] + self.last_name[:1]).upper() or self.email[:2].upper()
        return f"https://ui-avatars.com/api/?name={initials}&background=6366f1&color=fff&size=128"

    def has_role(self, *roles):
        return self.role in roles

    def is_admin(self):
        return self.role == Role.ADMIN

    def is_developer(self):
        return self.role == Role.DEVELOPER

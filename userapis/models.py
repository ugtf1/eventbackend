from django.contrib.auth.models import AbstractUser
from django.db import models

class User(AbstractUser):
    ROLE_USER = "user"
    ROLE_ADMIN = "admin"

    ROLE_CHOICES = [
        (ROLE_USER, "User"),
        (ROLE_ADMIN, "Admin"),
    ]

    role = models.CharField(
        max_length=10,
        choices=ROLE_CHOICES,
        default=ROLE_USER,
        help_text="Application role; defaults to 'user'.",
    )

    @property
    def is_user(self) -> bool:
        return self.role == self.ROLE_USER

    @property
    def is_admin(self) -> bool:
        return self.role == self.ROLE_ADMIN

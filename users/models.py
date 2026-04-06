from django.db import models
from django.contrib.auth.models import AbstractUser


class User(AbstractUser):
    """
    Extended user model with an explicit role field.
    AbstractUser already provides: username, email, password,
    first_name, last_name, is_active, is_staff, date_joined, etc.
    """

    class Role(models.TextChoices):
        VIEWER = "viewer", "Viewer"
        ANALYST = "analyst", "Analyst"
        ADMIN = "admin", "Admin"

    role = models.CharField(
        max_length=10,
        choices=Role.choices,
        default=Role.VIEWER,
        help_text="Determines the user's access level across the application.",
    )

    class Meta:
        verbose_name = "User"
        verbose_name_plural = "Users"
        ordering = ["-date_joined"]

    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"

    @property
    def is_admin_role(self):
        return self.role == self.Role.ADMIN

    @property
    def is_analyst_role(self):
        return self.role == self.Role.ANALYST

    @property
    def is_viewer_role(self):
        return self.role == self.Role.VIEWER

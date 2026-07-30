import uuid
from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """Custom user with role-based access for test engineers, managers, and viewers."""
    class Role(models.TextChoices):
        ENGINEER = "engineer", "Test Engineer"
        MANAGER = "manager", "Manager"
        VIEWER = "viewer", "Read-only Viewer"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    role = models.CharField(max_length=16, choices=Role.choices, default=Role.ENGINEER)

    def __str__(self):
        return f"{self.username} ({self.role})"

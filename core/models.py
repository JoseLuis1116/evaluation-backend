from django.contrib.auth.models import AbstractUser
from django.db import models

class User(AbstractUser):
    ROLE_CHOICES = (
        ('estudiante', 'Estudiante'),
        ('profesor',   'Profesor'),
        ('admin',      'Administrador'),
    )
    role = models.CharField(
        max_length=10,
        choices=ROLE_CHOICES,
        default='estudiante'
    )

    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"

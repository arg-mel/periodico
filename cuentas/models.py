from django.db import models

from django.contrib.auth.models import AbstractUser


# create your models here.
class UsuarioPersonalizado(AbstractUser):
    # Agrega campos adicionales si es necesario
    edad = models.PositiveBigIntegerField(null=True, blank=True)


# Create your models here.

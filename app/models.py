from django.db import models
from django.contrib.auth.models import AbstractBaseUser
from django.contrib.auth.models import PermissionsMixin
from django.utils.translation import gettext_lazy as _
from django.utils import timezone

from .managers import CustomUserManager

class CustomUser(AbstractBaseUser, PermissionsMixin):
    email = models.EmailField(_('email address'), unique=True)
    name = models.CharField(max_length=255, default="")
    is_staff = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    date_joined = models.DateTimeField(default=timezone.now)

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = []

    objects = CustomUserManager()

    def __str__(self):
        return self.email
    
class HL7Message(models.Model):
    raw_message = models.TextField()
    message_type = models.CharField(max_length=50, blank=True, null=True)
    sending_application = models.CharField(max_length=100, blank=True, null=True)
    sending_facility = models.CharField(max_length=100, blank=True, null=True)
    message_control_id = models.CharField(max_length=100, blank=True, null=True)
    processed = models.BooleanField(default=False)
    error_message = models.TextField(blank=True, null=True)
    received_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.message_type} - {self.message_control_id}"
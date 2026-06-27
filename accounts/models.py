from django.db import models
from django.contrib.auth.models import AbstractUser

class CustomUser(AbstractUser):
    """
    Custom user model representing registered customers.
    Extends Django's AbstractUser to include avatars, phone numbers, and default shipping addresses.
    """
    profile_picture = models.ImageField(
        upload_to='profile_pics/', 
        blank=True, 
        null=True,
        help_text="Upload a profile picture for your account dashboard."
    )
    phone_number = models.CharField(
        max_length=15, 
        blank=True, 
        null=True,
        help_text="Contact number for order delivery notifications."
    )
    address = models.TextField(
        blank=True, 
        null=True,
        help_text="Default billing/shipping address text."
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.username

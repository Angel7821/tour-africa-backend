from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    email = models.EmailField(unique=True)
    phone_number = models.CharField(max_length=20, blank=True, null=True)
    country = models.CharField(max_length=50, blank=True, null=True)
    is_verified = models.BooleanField(default=False)
    is_active = models.BooleanField(default=False)  # important
    date_joined =models.DateTimeField(auto_now_add=True)
    email_verified_at = models.DateTimeField(null=True, blank=True)
    verification_used = models.BooleanField(default=False)
    # Optional: track login time
    last_login = models.DateTimeField(auto_now=True)
    USER_TYPES = (
        ("user", "User"),
        ("operator", "Operator"),
    )

    user_type = models.CharField(
        max_length=20,
        default='user',
        choices=USER_TYPES
    )
    USERNAME_FIELD = "email"        
    REQUIRED_FIELDS = ["username"]  
    def __str__(self):
        return self.username

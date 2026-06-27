from django.db import models

from accounts.models import User

# Create your models here.
class Operator(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='operator_profile')

    company_name = models.CharField(max_length=255)
    license_number = models.CharField(max_length=255)
    contact_person = models.CharField(max_length=255)
    business_address = models.TextField()
    description = models.TextField()
    phone_number = models.CharField(max_length=20)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return self.company_name

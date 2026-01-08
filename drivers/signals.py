from django.db.models.signals import post_save
from django.dispatch import receiver
from accounts.models import User
from .models import Driver, DriverDocument

@receiver(post_save, sender=User)
def create_driver(sender, instance, created, **kwargs):
    if created:
        driver = Driver.objects.create(user=instance)
        DriverDocument.objects.create(driver=driver)

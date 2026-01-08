from django.db import models
from django.conf import settings

class PaymentMethod(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE
    )
    card_last4 = models.CharField(max_length=4)
    card_type = models.CharField(max_length=20)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.card_type} ****{self.card_last4}"


class Payment(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE
    )
    ride = models.OneToOneField('rides.Ride', on_delete=models.CASCADE)
    amount = models.DecimalField(max_digits=8, decimal_places=2)
    status = models.CharField(
        max_length=20,
        choices=[('PAID', 'PAID'), ('FAILED', 'FAILED')]
    )
    created_at = models.DateTimeField(auto_now_add=True)

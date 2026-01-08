from django.db import models
from accounts.models import User

class Driver(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    is_verified = models.BooleanField(default=False)
    is_approved = models.BooleanField(default=False)
    is_online = models.BooleanField(default=False)
    is_blocked = models.BooleanField(default=False)  # ✅ ADD THIS



    license_number = models.CharField(max_length=50, blank=True)
    vehicle_number = models.CharField(max_length=50, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.user.phone


class DriverDocument(models.Model):
    driver = models.OneToOneField(Driver, on_delete=models.CASCADE)

    license_file = models.FileField(upload_to="drivers/license/", null=True, blank=True)
    rc_file = models.FileField(upload_to="drivers/rc/", null=True, blank=True)
    id_proof = models.FileField(upload_to="drivers/id/", null=True, blank=True)

    status = models.CharField(
        max_length=20,
        choices=[('PENDING', 'PENDING'), ('APPROVED', 'APPROVED'), ('REJECTED', 'REJECTED')],
        default='PENDING'
    )


class DriverWallet(models.Model):
    driver = models.OneToOneField(Driver, on_delete=models.CASCADE)
    balance = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)

    def __str__(self):
        return f"{self.driver.user.phone} - {self.balance}"


class DriverWalletTransaction(models.Model):
    wallet = models.ForeignKey(DriverWallet, on_delete=models.CASCADE)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    transaction_type = models.CharField(
        max_length=10,
        choices=[('CREDIT', 'CREDIT'), ('DEBIT', 'DEBIT')]
    )
    description = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)


class DriverPayoutRequest(models.Model):
    STATUS_CHOICES = (
        ('PENDING', 'PENDING'),
        ('APPROVED', 'APPROVED'),
        ('REJECTED', 'REJECTED'),
    )

    driver = models.ForeignKey(
        "Driver",
        on_delete=models.CASCADE,
        related_name="payout_requests"
    )
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='PENDING'
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Payout {self.id} - {self.driver_id} - {self.status}"

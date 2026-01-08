from django.db import models
from django.conf import settings
from rides.models import Ride

class Message(models.Model):
    ride = models.ForeignKey(Ride, on_delete=models.CASCADE)
    sender = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Ride {self.ride.id} - {self.sender_id}"

from rest_framework import serializers
from .models import EmergencyContact, SOSAlert

class EmergencyContactSerializer(serializers.ModelSerializer):
    class Meta:
        model = EmergencyContact
        fields = ["id", "name", "phone"]

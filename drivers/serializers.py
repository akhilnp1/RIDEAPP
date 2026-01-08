from rest_framework import serializers
from .models import Driver, DriverDocument

class DriverProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = Driver
        fields = ['license_number', 'vehicle_number', 'is_verified', 'is_approved']

class DriverDocumentSerializer(serializers.ModelSerializer):
    class Meta:
        model = DriverDocument
        fields = ['license_file', 'rc_file', 'id_proof', 'status']

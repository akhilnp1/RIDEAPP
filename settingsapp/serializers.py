from rest_framework import serializers
from .models import FareSetting, PromoCode

class FareSettingSerializer(serializers.ModelSerializer):
    class Meta:
        model = FareSetting
        fields = ["base_fare", "per_km_rate"]

class PromoCodeSerializer(serializers.ModelSerializer):
    class Meta:
        model = PromoCode
        fields = ["id", "code", "discount_amount", "is_active", "created_at"]

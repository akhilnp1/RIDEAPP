from rest_framework import serializers
from .models import PaymentMethod

class AddCardSerializer(serializers.Serializer):
    card_number = serializers.CharField()
    card_type = serializers.CharField()


class PaymentSerializer(serializers.Serializer):
    ride_id = serializers.IntegerField()

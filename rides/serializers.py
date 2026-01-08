from rest_framework import serializers
from .models import Ride

class RideEstimateSerializer(serializers.Serializer):
    distance_km = serializers.FloatField()

class RideCreateSerializer(serializers.Serializer):
    pickup_lat = serializers.FloatField()
    pickup_lng = serializers.FloatField()
    drop_lat = serializers.FloatField()
    drop_lng = serializers.FloatField()
    estimated_fare = serializers.FloatField(read_only=True)


class RideCancelSerializer(serializers.Serializer):
    ride_id = serializers.IntegerField()



class UserRideHistorySerializer(serializers.ModelSerializer):
    driver_id = serializers.IntegerField(source="driver.id", allow_null=True)

    class Meta:
        model = Ride
        fields = [
            "id",
            "pickup_lat",
            "pickup_lng",
            "drop_lat",
            "drop_lng",
            "status",
            "estimated_fare",
            "final_fare",
            "created_at",
            "driver_id",
        ]


class DriverRideHistorySerializer(serializers.ModelSerializer):
    user_id = serializers.IntegerField(source="user.id")

    class Meta:
        model = Ride
        fields = [
            "id",
            "pickup_lat",
            "pickup_lng",
            "drop_lat",
            "drop_lng",
            "status",
            "final_fare",
            "created_at",
            "user_id",
        ]

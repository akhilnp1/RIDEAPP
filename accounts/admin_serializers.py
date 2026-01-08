from rest_framework import serializers
from accounts.models import User
from drivers.models import Driver
from rides.models import Ride
from payments.models import Payment
from drivers.models import DriverPayoutRequest




class AdminUserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["id", "phone", "is_active", "created_at"]


class AdminDriverSerializer(serializers.ModelSerializer):
    user_phone = serializers.CharField(source="user.phone")

    class Meta:
        model = Driver
        fields = ["id", "user_phone", "is_approved", "is_blocked"]


class AdminRideSerializer(serializers.ModelSerializer):
    user_id = serializers.IntegerField(source="user.id")
    driver_id = serializers.IntegerField(source="driver.id", allow_null=True)

    class Meta:
        model = Ride
        fields = [
            "id",
            "user_id",
            "driver_id",
            "pickup_lat",
            "pickup_lng",
            "drop_lat",
            "drop_lng",
            "estimated_fare",
            "final_fare",
            "status",
            "created_at",
        ]



class AdminTransactionSerializer(serializers.ModelSerializer):
    user_id = serializers.IntegerField(source="user.id")

    class Meta:
        model = Payment
        fields = [
            "id",
            "user_id",
            "amount",
            "status",
            "created_at",
        ]
class AdminPayoutRequestSerializer(serializers.ModelSerializer):
    driver_id = serializers.IntegerField(source="driver.id")

    class Meta:
        model = DriverPayoutRequest
        fields = [
            "id",
            "driver_id",
            "amount",
            "status",
            "created_at",
        ]

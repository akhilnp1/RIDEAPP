from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework import status

from accounts.models import User
from drivers.models import Driver
from accounts.permissions import IsAdmin
from accounts.admin_serializers import (
    AdminUserSerializer,
    AdminDriverSerializer,
)

from rest_framework.permissions import IsAuthenticated
from rides.models import Ride
from accounts.admin_serializers import AdminRideSerializer

from payments.models import Payment
from drivers.models import DriverPayoutRequest, DriverWallet
from accounts.admin_serializers import (
    AdminTransactionSerializer,
    AdminPayoutRequestSerializer,
)




@api_view(['GET'])
@permission_classes([IsAdmin])
def admin_users(request):
    users = User.objects.all().order_by('-id')
    serializer = AdminUserSerializer(users, many=True)
    return Response(serializer.data)

@api_view(['GET'])
@permission_classes([IsAdmin])
def admin_drivers(request):
    drivers = Driver.objects.select_related("user").all()
    serializer = AdminDriverSerializer(drivers, many=True)
    return Response(serializer.data)


@api_view(['PUT'])
@permission_classes([IsAdmin])
def approve_driver(request):
    driver_id = request.data.get("driver_id")
    approved = request.data.get("approved")

    try:
        driver = Driver.objects.get(id=driver_id)
    except Driver.DoesNotExist:
        return Response({"error": "Driver not found"}, status=404)

    driver.is_approved = bool(approved)
    driver.save()

    return Response({"message": "Driver approval updated"})


@api_view(['PUT'])
@permission_classes([IsAdmin])
def block_driver(request):
    driver_id = request.data.get("driver_id")
    blocked = request.data.get("blocked")

    try:
        driver = Driver.objects.get(id=driver_id)
    except Driver.DoesNotExist:
        return Response({"error": "Driver not found"}, status=404)

    driver.is_blocked = bool(blocked)
    driver.save()

    return Response({"message": "Driver block status updated"})


@api_view(['PUT'])
@permission_classes([IsAdmin])
def block_user(request):
    user_id = request.data.get("user_id")
    blocked = request.data.get("blocked")

    try:
        user = User.objects.get(id=user_id)
    except User.DoesNotExist:
        return Response({"error": "User not found"}, status=404)

    user.is_active = not bool(blocked)
    user.save()

    return Response({"message": "User block status updated"})



# ______________________________________rider management


@api_view(['GET'])
@permission_classes([IsAdmin])
def admin_rides(request):
    rides = Ride.objects.select_related("user", "driver").order_by("-id")
    serializer = AdminRideSerializer(rides, many=True)
    return Response(serializer.data)


@api_view(['GET'])
@permission_classes([IsAdmin])
def admin_ride_details(request, ride_id):
    try:
        ride = Ride.objects.select_related("user", "driver").get(id=ride_id)
    except Ride.DoesNotExist:
        return Response({"error": "Ride not found"}, status=404)

    serializer = AdminRideSerializer(ride)
    return Response(serializer.data)


@api_view(['PUT'])
@permission_classes([IsAdmin])
def admin_cancel_ride(request):
    ride_id = request.data.get("ride_id")

    if not ride_id:
        return Response({"error": "ride_id required"}, status=400)

    try:
        ride = Ride.objects.get(id=ride_id)
    except Ride.DoesNotExist:
        return Response({"error": "Ride not found"}, status=404)

    if ride.status == "COMPLETED":
        return Response(
            {"error": "Completed ride cannot be cancelled"},
            status=400
        )

    ride.status = "CANCELLED"
    ride.save()

    return Response({"message": "Ride cancelled by admin"})


# __________________________payment and finance

@api_view(['GET'])
@permission_classes([IsAdmin])
def admin_transactions(request):
    transactions = Payment.objects.select_related("user").order_by("-id")
    serializer = AdminTransactionSerializer(transactions, many=True)
    return Response(serializer.data)

@api_view(['GET'])
@permission_classes([IsAdmin])
def admin_driver_payout_requests(request):
    requests = DriverPayoutRequest.objects.select_related("driver").order_by("-id")
    serializer = AdminPayoutRequestSerializer(requests, many=True)
    return Response(serializer.data)


# @api_view(['POST'])
# @permission_classes([IsAdmin])
# def approve_driver_payout(request):
#     payout_id = request.data.get("payout_id")

#     if not payout_id:
#         return Response({"error": "payout_id required"}, status=400)

#     try:
#         payout = DriverPayoutRequest.objects.select_related("driver").get(id=payout_id)
#     except DriverPayoutRequest.DoesNotExist:
#         return Response({"error": "Payout request not found"}, status=404)

#     if payout.status != "PENDING":
#         return Response({"error": "Payout already processed"}, status=400)

#     wallet = DriverWallet.objects.get(driver=payout.driver)

#     if wallet.balance < payout.amount:
#         return Response({"error": "Insufficient wallet balance"}, status=400)

#     # Deduct money
#     wallet.balance -= payout.amount
#     wallet.save()

#     payout.status = "APPROVED"
#     payout.save()

#     return Response({"message": "Driver payout approved"})


from drivers.models import DriverWallet, DriverWalletTransaction

@api_view(['POST'])
@permission_classes([IsAdmin])
def approve_driver_payout(request):
    payout_id = request.data.get("payout_id")

    if not payout_id:
        return Response({"error": "payout_id required"}, status=400)

    payout = DriverPayoutRequest.objects.select_related("driver").get(id=payout_id)

    if payout.status != "PENDING":
        return Response({"error": "Already processed"}, status=400)

    wallet = DriverWallet.objects.get(driver=payout.driver)

    if wallet.balance < payout.amount:
        return Response({"error": "Insufficient wallet balance"}, status=400)

    # Debit wallet
    wallet.balance -= payout.amount
    wallet.save()

    DriverWalletTransaction.objects.create(
        wallet=wallet,
        amount=payout.amount,
        transaction_type="DEBIT",
        description="Admin payout approved"
    )

    payout.status = "APPROVED"
    payout.save()

    return Response({"message": "Driver payout approved"})

from settingsapp.models import FareSetting, PromoCode
from settingsapp.serializers import FareSettingSerializer, PromoCodeSerializer
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from accounts.permissions import IsAdmin

@api_view(['PUT'])
@permission_classes([IsAdmin])
def update_fare(request):
    base_fare = request.data.get("base_fare")
    per_km_rate = request.data.get("per_km_rate")

    if base_fare is None or per_km_rate is None:
        return Response(
            {"error": "base_fare and per_km_rate required"},
            status=400
        )

    fare = FareSetting.objects.first()

    if not fare:
        fare = FareSetting.objects.create(
            base_fare=base_fare,
            per_km_rate=per_km_rate
        )
    else:
        fare.base_fare = base_fare
        fare.per_km_rate = per_km_rate
        fare.save()

    return Response({
        "message": "Fare updated successfully",
        "base_fare": fare.base_fare,
        "per_km_rate": fare.per_km_rate
    })



@api_view(['PUT'])
@permission_classes([IsAdmin])
def create_promo(request):
    code = request.data.get("code")
    discount_amount = request.data.get("discount_amount")

    if not code or not discount_amount:
        return Response(
            {"error": "code and discount_amount required"},
            status=400
        )

    code = code.upper()

    if PromoCode.objects.filter(code=code).exists():
        return Response(
            {"error": "Promo code already exists"},
            status=400
        )

    promo = PromoCode.objects.create(
        code=code,
        discount_amount=discount_amount
    )

    return Response(
        {
            "message": "Promo created successfully",
            "promo": {
                "id": promo.id,
                "code": promo.code,
                "discount_amount": promo.discount_amount,
                "is_active": promo.is_active
            }
        },
        status=200
    )


@api_view(['GET'])
@permission_classes([IsAdmin])
def list_promos(request):
    promos = PromoCode.objects.all().order_by("-id")
    serializer = PromoCodeSerializer(promos, many=True)
    return Response(serializer.data)

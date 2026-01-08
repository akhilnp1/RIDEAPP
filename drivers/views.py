from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken

from accounts.models import User
from .models import Driver, DriverDocument
from .otp_service import generate_driver_otp, verify_driver_otp
from .serializers import *
from .redis_service import add_driver_location, remove_driver
from drivers.models import Driver
from rides.models import Ride
from django.utils import timezone

from drivers.utils import credit_driver
from django.utils.timezone import now, timedelta
from .models import DriverWallet, DriverWalletTransaction
from drivers.models import DriverWallet, DriverPayoutRequest


from realtime.utils import push_event




@api_view(['POST'])
def driver_signup(request):
    phone = request.data.get('phone')

    user, _ = User.objects.get_or_create(phone=phone)
    generate_driver_otp(phone)

    return Response({"message": "Driver OTP sent"})


@api_view(['POST'])
def driver_verify_otp(request):
    phone = request.data.get('phone')
    otp = request.data.get('otp')

    if not verify_driver_otp(phone, otp):
        return Response({"error": "Invalid OTP"}, status=400)

    user = User.objects.get(phone=phone)
    driver = Driver.objects.get(user=user)
    driver.is_verified = True
    driver.save()

    refresh = RefreshToken.for_user(user)

    return Response({
        "access": str(refresh.access_token),
        "refresh": str(refresh)
    })


@api_view(['POST'])
def driver_login(request):
    phone = request.data.get('phone')

    try:
        user = User.objects.get(phone=phone)
        Driver.objects.get(user=user, is_verified=True)
    except:
        return Response({"error": "Driver not verified"}, status=400)

    refresh = RefreshToken.for_user(user)
    return Response({
        "access": str(refresh.access_token),
        "refresh": str(refresh)
    })

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def driver_profile(request):
    driver = Driver.objects.get(user=request.user)
    serializer = DriverProfileSerializer(driver)
    return Response(serializer.data)




@api_view(['PUT'])
@permission_classes([IsAuthenticated])
def update_driver_profile(request):
    driver = Driver.objects.get(user=request.user)
    serializer = DriverProfileSerializer(driver, data=request.data, partial=True)
    serializer.is_valid(raise_exception=True)
    serializer.save()
    return Response(serializer.data)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def upload_documents(request):
    driver = Driver.objects.get(user=request.user)
    documents = DriverDocument.objects.get(driver=driver)

    serializer = DriverDocumentSerializer(
        documents,
        data=request.data,
        partial=True
    )
    serializer.is_valid(raise_exception=True)
    serializer.save()

    return Response({"message": "Documents uploaded"})


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def document_status(request):
    driver = Driver.objects.get(user=request.user)
    documents = DriverDocument.objects.get(driver=driver)
    serializer = DriverDocumentSerializer(documents)
    return Response(serializer.data)


@api_view(['POST'])
def driver_resend_otp(request):
    phone = request.data.get('phone')

    if not phone:
        return Response({"error": "phone is required"}, status=400)

    generate_driver_otp(phone)
    return Response({"message": "Driver OTP resent"})




@api_view(['POST'])
@permission_classes([IsAuthenticated])
def driver_online(request):
    try:
        driver = Driver.objects.get(user=request.user)
    except Driver.DoesNotExist:
        return Response({"error": "Driver not found"}, status=403)

    if not driver.is_approved:
        return Response({"error": "Driver not approved"}, status=403)

    lat = request.data.get('lat')
    lng = request.data.get('lng')

    if lat is None or lng is None:
        return Response({"error": "lat and lng required"}, status=400)

    driver.is_online = True
    driver.save()

    add_driver_location(driver.id, lat, lng)

    return Response({"message": "Driver is now online"})


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def driver_offline(request):
    try:
        driver = Driver.objects.get(user=request.user)
    except Driver.DoesNotExist:
        return Response({"error": "Driver not found"}, status=403)

    driver.is_online = False
    driver.save()

    remove_driver(driver.id)

    return Response({"message": "Driver is now offline"})


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def driver_update_location(request):
    try:
        driver = Driver.objects.get(user=request.user, is_online=True)
    except Driver.DoesNotExist:
        return Response(
            {"error": "Driver must be online"},
            status=403
        )

    lat = request.data.get('lat')
    lng = request.data.get('lng')
    ride_id = request.data.get('ride_id')

    if lat is None or lng is None or ride_id is None:
        return Response(
            {"error": "lat, lng and ride_id required"},
            status=400
        )

    # 1️⃣ Save location (Redis / DB)
    add_driver_location(driver.id, lat, lng)

    # 2️⃣ 🔥 PUSH REAL-TIME EVENT (THIS IS THE KEY LINE)
    push_event(
        ride_id,
        "driver_location_update",
        {
            "lat": lat,
            "lng": lng
        }
    )

    return Response({"message": "Driver location updated"})



# _____________________________________________________________________________________________________

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def driver_ride_requests(request):
    try:
        driver = Driver.objects.get(user=request.user, is_online=True)
    except Driver.DoesNotExist:
        return Response({"error": "Driver must be online"}, status=403)

    rides = Ride.objects.filter(status='SEARCHING')

    data = []
    for ride in rides:
        data.append({
            "ride_id": ride.id,
            "pickup_lat": ride.pickup_lat,
            "pickup_lng": ride.pickup_lng
        })

    return Response({"rides": data})


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def accept_ride(request):
    ride_id = request.data.get("ride_id")

    try:
        driver = Driver.objects.get(user=request.user, is_online=True)
        ride = Ride.objects.get(id=ride_id, status='SEARCHING')
    except (Driver.DoesNotExist, Ride.DoesNotExist):
        return Response({"error": "Invalid ride or driver"}, status=400)

    ride.driver = driver
    ride.status = 'ACCEPTED'
    ride.save()

    return Response({"message": "Ride accepted"})



@api_view(['POST'])
@permission_classes([IsAuthenticated])
def reject_ride(request):
    ride_id = request.data.get("ride_id")

    try:
        Driver.objects.get(user=request.user)
        Ride.objects.get(id=ride_id, status='SEARCHING')
    except:
        return Response({"error": "Invalid"}, status=400)

    return Response({"message": "Ride rejected"})


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def driver_arrival(request):
    ride_id = request.data.get("ride_id")

    try:
        ride = Ride.objects.get(id=ride_id, status='ACCEPTED')
    except Ride.DoesNotExist:
        return Response({"error": "Invalid ride state"}, status=400)

    ride.status = 'ARRIVED'
    ride.save()

    return Response({"message": "Driver arrived"})


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def start_trip(request):
    ride_id = request.data.get("ride_id")

    try:
        ride = Ride.objects.get(id=ride_id, status='ARRIVED')
    except Ride.DoesNotExist:
        return Response({"error": "Invalid state"}, status=400)

    ride.status = 'ON_TRIP'
    ride.start_time = timezone.now()
    ride.save()

    return Response({"message": "Trip started"})


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def end_trip(request):
    ride_id = request.data.get("ride_id")

    try:
        ride = Ride.objects.get(id=ride_id, status='ON_TRIP')
    except Ride.DoesNotExist:
        return Response({"error": "Invalid state"}, status=400)

    ride.status = 'COMPLETED'
    ride.end_time = timezone.now()
    ride.final_fare = ride.estimated_fare
    ride.save()

    credit_driver(ride.driver, ride.final_fare)


    return Response({"message": "Trip completed"})

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def cancel_trip(request):
    ride_id = request.data.get("ride_id")

    try:
        ride = Ride.objects.get(id=ride_id)
    except Ride.DoesNotExist:
        return Response({"error": "Ride not found"}, status=404)

    if ride.status not in ['ACCEPTED', 'ARRIVED']:
        return Response({"error": "Cannot cancel now"}, status=400)

    ride.status = 'CANCELLED'
    ride.save()

    return Response({"message": "Trip cancelled"})


# ______________________________________________________________________driver payments

from drivers.utils import credit_driver
from django.db import models


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def driver_earnings_daily(request):
    driver = Driver.objects.get(user=request.user)

    today = now().date()
    total = DriverWalletTransaction.objects.filter(
        wallet__driver=driver,
        transaction_type='CREDIT',
        created_at__date=today
    ).aggregate(total=models.Sum('amount'))['total'] or 0

    return Response({"daily_earnings": total})





@api_view(['GET'])
@permission_classes([IsAuthenticated])
def driver_earnings_weekly(request):
    driver = Driver.objects.get(user=request.user)

    start_date = now() - timedelta(days=7)

    total = DriverWalletTransaction.objects.filter(
        wallet__driver=driver,
        transaction_type='CREDIT',
        created_at__gte=start_date
    ).aggregate(total=models.Sum('amount'))['total'] or 0

    return Response({"weekly_earnings": total})


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def driver_wallet_balance(request):
    driver = Driver.objects.get(user=request.user)
    wallet, _ = DriverWallet.objects.get_or_create(driver=driver)

    return Response({"balance": wallet.balance})


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def driver_wallet_history(request):
    driver = Driver.objects.get(user=request.user)
    wallet, _ = DriverWallet.objects.get_or_create(driver=driver)

    transactions = DriverWalletTransaction.objects.filter(wallet=wallet).order_by('-created_at')

    data = []
    for tx in transactions:
        data.append({
            "amount": tx.amount,
            "type": tx.transaction_type,
            "description": tx.description,
            "date": tx.created_at
        })

    return Response({"history": data})


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def driver_payout_request(request):
    try:
        driver = Driver.objects.get(user=request.user)
    except Driver.DoesNotExist:
        return Response({"error": "Driver not found"}, status=404)

    wallet = DriverWallet.objects.get(driver=driver)

    if wallet.balance <= 0:
        return Response({"error": "Insufficient balance"}, status=400)

    payout = DriverPayoutRequest.objects.create(
        driver=driver,
        amount=wallet.balance
    )

    return Response({
        "message": "Payout request submitted",
        "payout_id": payout.id,
        "amount": payout.amount,
        "status": payout.status
    })

